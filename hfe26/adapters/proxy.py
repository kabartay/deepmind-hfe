# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
# Request shapes and stream handling follow `agent/agent.py` of the HFE public dataset
# (deepmind/hfe-public, CC-BY-4.0, Google DeepMind); see NOTICE.
"""Kaggle model proxy client: one sampled answer per call, the way the official agent asks.

The proxy speaks three provider APIs under one base URL, chosen by the model's prefix:

- `google/<slug>`: GenAI `streamGenerateContent` (SSE), temperature 1.0, `thinkingConfig`;
- `anthropic/<slug>`: Messages API (SSE), adaptive thinking with `output_config.effort`;
- anything else: OpenAI Responses API (SSE) with `reasoning.effort`.

Parsing is split from transport so tests feed recorded events without a network.
"""

from __future__ import annotations

import base64
import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from hfe26.adapters.images import encode_image
from hfe26.application.ports import Completion, ModelCallError, RefusalError

#: Seconds before one call is abandoned (the official agent uses 1,200).
CALL_TIMEOUT_S = 1200
#: Attempts per call for transient failures (HTTP 429/5xx, broken streams).
ATTEMPTS = 4
#: First back-off delay; doubles per attempt.
BACKOFF_S = 2.0
#: HTTP statuses retried.
TRANSIENT_STATUS = frozenset({408, 429, 500, 502, 503, 504})
#: GenAI finish reasons that mean a safety block.
GOOGLE_SAFETY = frozenset({"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "IMAGE_SAFETY"})

Events = list[dict[str, Any]]
Transport = Callable[[str, dict[str, Any], dict[str, str]], Events]


class TransientError(ModelCallError):
    """A failure worth retrying."""


def parse_sse(lines: Iterable[bytes | str]) -> Events:
    """Decode server-sent events (or a bare JSON body) into dicts.

    Args:
        lines: Raw response lines.

    Returns:
        The JSON objects of every `data:` line, `[DONE]` and comments skipped.
    """
    events: Events = []
    for raw in lines:
        line = (raw.decode("utf-8", errors="replace") if isinstance(raw, bytes | bytearray) else raw).strip()
        if line.startswith("data:"):
            line = line[5:].strip()
        if line == "[DONE]" or not line.startswith(("{", "[")):
            continue
        obj = json.loads(line)
        events.extend(o for o in (obj if isinstance(obj, list) else [obj]) if isinstance(o, dict))
    return events


def http_transport(url: str, payload: dict[str, Any], headers: dict[str, str]) -> Events:
    """POST a JSON payload and return its events.

    Raises:
        TransientError: Retryable HTTP status or network failure.
        ModelCallError: Any other HTTP error.
    """
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=CALL_TIMEOUT_S) as resp:
            return parse_sse(resp)
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", errors="replace")[:500]
        if "content filtering policy" in text.lower() or "content_policy" in text.lower():
            raise RefusalError(f"HTTP {exc.code}: {text}") from exc
        if exc.code in TRANSIENT_STATUS:
            raise TransientError(f"HTTP {exc.code}: {text}") from exc
        raise ModelCallError(f"HTTP {exc.code}: {text}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        raise TransientError(str(exc)) from exc


def google_request(slug: str, prompt: str, image: tuple[str, bytes] | None, effort: str) -> dict[str, Any]:
    """GenAI payload for one draw."""
    parts: list[dict[str, Any]] = [{"text": prompt}]
    if image:
        parts.append({"inlineData": {"mimeType": image[0], "data": base64.b64encode(image[1]).decode("ascii")}})
    config: dict[str, Any] = {"temperature": 1.0, "maxOutputTokens": 65536 if "gemini-3" in slug else 128000}
    if effort != "none":
        config["thinkingConfig"] = {
            "thinkingLevel": "HIGH" if effort in ("max", "xhigh") else effort.upper(),
            "includeThoughts": True,
        }
    return {"contents": [{"role": "user", "parts": parts}], "generationConfig": config}


def google_parse(events: Events) -> Completion:
    """Collect answer text, thoughts and usage from GenAI chunks.

    Raises:
        RefusalError: Blocked prompt or safety finish.
        TransientError: Error chunk or a stream without a finish reason.
    """
    answer, thoughts, finish, tin, tout = "", "", "", 0, 0
    for chunk in events:
        if chunk.get("error"):
            raise TransientError(f"GenAI error: {chunk['error']}")
        block = (chunk.get("promptFeedback") or {}).get("blockReason")
        if block:
            raise RefusalError(f"GenAI blockReason={block}")
        usage = chunk.get("usageMetadata") or {}
        if usage:
            tin = int(usage.get("promptTokenCount") or 0)
            tout = int(usage.get("candidatesTokenCount") or 0) + int(usage.get("thoughtsTokenCount") or 0)
        for cand in chunk.get("candidates") or []:
            finish = str(cand.get("finishReason") or finish).upper()
            for part in (cand.get("content") or {}).get("parts") or []:
                if part.get("thought"):
                    thoughts += str(part.get("text") or "")
                else:
                    answer += str(part.get("text") or "")
    if finish in GOOGLE_SAFETY:
        raise RefusalError(f"GenAI finishReason={finish}")
    if not finish:
        raise TransientError("GenAI stream ended without finishReason")
    return Completion(answer.strip(), thoughts.strip(), tin, tout)


def anthropic_request(slug: str, prompt: str, image: tuple[str, bytes] | None, effort: str) -> dict[str, Any]:
    """Messages API payload for one draw (image before text, as the official agent sends it)."""
    content: list[dict[str, Any]] = []
    if image:
        data = base64.b64encode(image[1]).decode("ascii")
        content.append({"type": "image", "source": {"type": "base64", "media_type": image[0], "data": data}})
    content.append({"type": "text", "text": prompt})
    payload: dict[str, Any] = {
        "model": slug,
        "max_tokens": 128000,
        "stream": True,
        "messages": [{"role": "user", "content": content}],
    }
    if effort != "none":
        payload["thinking"] = {"type": "adaptive", "display": "summarized"}
        payload["output_config"] = {"effort": "max" if effort in ("max", "xhigh") else effort}
    return payload


def anthropic_parse(events: Events) -> Completion:
    """Collect text, thinking and usage from Messages API events.

    Raises:
        RefusalError: `stop_reason == "refusal"` or a content-filter error.
        TransientError: Error event or a stream without `message_stop`.
    """
    text, thinking, stop, tin, tout, done = [], [], "", 0, 0, False
    for ev in events:
        kind = ev.get("type")
        if kind == "error" or "error" in ev:
            msg = json.dumps(ev.get("error") or ev)
            if "content filtering" in msg.lower():
                raise RefusalError(msg)
            raise TransientError(f"Anthropic error: {msg}")
        if kind == "message_start":
            usage = (ev.get("message") or {}).get("usage") or {}
            tin = int(usage.get("input_tokens") or 0)
        elif kind == "content_block_delta":
            delta = ev.get("delta") or {}
            if delta.get("type") == "thinking_delta":
                thinking.append(str(delta.get("thinking") or ""))
            elif delta.get("type") == "text_delta":
                text.append(str(delta.get("text") or ""))
        elif kind == "message_delta":
            stop = str((ev.get("delta") or {}).get("stop_reason") or stop)
            tout = int((ev.get("usage") or {}).get("output_tokens") or tout)
        elif kind == "message_stop":
            done = True
    if stop == "refusal":
        raise RefusalError("Anthropic stop_reason=refusal")
    if not done:
        raise TransientError("Anthropic stream ended without message_stop")
    return Completion("".join(text).strip(), "".join(thinking).strip(), tin, tout)


def openai_request(model: str, prompt: str, image: tuple[str, bytes] | None, effort: str) -> dict[str, Any]:
    """Responses API payload for one draw."""
    content: list[dict[str, Any]] = [{"type": "input_text", "text": prompt}]
    if image:
        url = f"data:{image[0]};base64,{base64.b64encode(image[1]).decode('ascii')}"
        content.append({"type": "input_image", "image_url": url, "detail": "high"})
    payload: dict[str, Any] = {
        "model": model,
        "input": [{"role": "user", "content": content}],
        "max_output_tokens": 128000,
        "stream": True,
    }
    if effort != "none":
        payload["reasoning"] = {"effort": effort, "summary": "auto"}
    return payload


def openai_parse(events: Events) -> Completion:
    """Collect output text, reasoning summary and usage from Responses API events.

    Raises:
        RefusalError: Refusal output or a content-policy error.
        TransientError: Error event or a stream without a terminal event.
    """
    text: list[str] = []
    summary: list[str] = []
    refusal: list[str] = []
    final: dict[str, Any] = {}
    done = False
    for ev in events:
        kind = ev.get("type")
        if kind in ("error", "response.failed"):
            msg = json.dumps(ev)
            if "content_policy" in msg or "content filter" in msg.lower():
                raise RefusalError(msg[:500])
            raise TransientError(f"OpenAI error: {msg[:500]}")
        if kind == "response.output_text.delta":
            text.append(str(ev.get("delta") or ""))
        elif kind == "response.reasoning_summary_text.delta":
            summary.append(str(ev.get("delta") or ""))
        elif kind == "response.refusal.delta":
            refusal.append(str(ev.get("delta") or ""))
        elif kind in ("response.completed", "response.incomplete"):
            done, final = True, ev.get("response") or {}
    if refusal and not text:
        raise RefusalError("".join(refusal))
    if not done:
        raise TransientError("OpenAI stream ended without response.completed")
    usage = final.get("usage") or {}
    return Completion(
        "".join(text).strip(),
        "".join(summary).strip(),
        int(usage.get("input_tokens") or 0),
        int(usage.get("output_tokens") or 0),
    )


class ProxyModelClient:
    """`ModelClient` for the Kaggle model proxy.

    Args:
        base_url: Proxy root (provider suffixes such as `/openapi` are stripped).
        api_key: Proxy key from `kaggle benchmarks init`.
        effort: Reasoning effort (`high` is the official default).
        transport: Injected for tests; defaults to HTTP.
        sleep: Injected for tests; defaults to `time.sleep`.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        effort: str = "high",
        transport: Transport = http_transport,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._base = strip_suffix(base_url)
        self._key = api_key
        self._effort = effort
        self._transport = transport
        self._sleep = sleep

    def complete(self, model: str, prompt: str, image: Path | None) -> Completion:
        """Sample one answer, retrying transient failures.

        Raises:
            RefusalError: The provider refused.
            ModelCallError: All attempts failed.
        """
        delay = BACKOFF_S
        for attempt in range(1, ATTEMPTS + 1):
            try:
                return self._once(model, prompt, image)
            except TransientError:
                if attempt == ATTEMPTS:
                    raise
                self._sleep(delay)
                delay *= 2
        raise AssertionError("unreachable")

    def _once(self, model: str, prompt: str, image: Path | None) -> Completion:
        auth = {"Authorization": f"Bearer {self._key}"}
        if model.startswith("google/"):
            slug = model.removeprefix("google/")
            payload = google_request(slug, prompt, encode_image(image, "google"), self._effort)
            url = f"{self._base}/genai/v1beta/models/{slug}:streamGenerateContent?alt=sse"
            return google_parse(self._transport(url, payload, {**auth, "x-goog-api-key": self._key}))
        if model.startswith("anthropic/"):
            slug = model.removeprefix("anthropic/")
            payload = anthropic_request(slug, prompt, encode_image(image, "anthropic"), self._effort)
            headers = {**auth, "x-api-key": self._key, "anthropic-version": "2023-06-01"}
            return anthropic_parse(self._transport(f"{self._base}/anthropic/v1/messages", payload, headers))
        payload = openai_request(model, prompt, encode_image(image, "openai"), self._effort)
        return openai_parse(self._transport(f"{self._base}/openapi/responses", payload, auth))


def strip_suffix(base_url: str) -> str:
    """Proxy root without a trailing provider suffix, as the official agent normalises it."""
    base = base_url.strip().rstrip("/")
    for suffix in ("/v1beta", "/v1", "/openapi", "/genai", "/anthropic"):
        base = base.removesuffix(suffix).rstrip("/")
    return base
