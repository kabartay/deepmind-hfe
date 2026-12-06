# Submission (owner steps on Kaggle)

Everything here happens in the browser on the owner's Kaggle account; nothing is automated.

1. **Join** the competition: open https://www.kaggle.com/competitions/hfe-competition, accept the
   rules. Not done on 2026-12-06 (`userHasEntered False`).
2. **Submit a task**: on https://www.kaggle.com/benchmarks/deepmind/hfe click "Submit a task". Paste the
   seed prompt, attach its one image if any, and fill the answer field (exact value or rubric, copied
   from `candidates/<id>/candidate.yaml`). The sandbox runs Gemini 4 Hydrogen, Claude Sonnet 5.5 and
   GPT-6.2 Sol and shows "models failed k/3".
3. **Mind the limits**: the sandbox has a daily spend cap and a rate limit. Send only candidates that
   passed lint, the local screen and a human check.
4. **Read every response** (organisers' advice). For each failed model, check:
   - did it receive the image and the whole prompt?
   - is its answer wrong, or did the judge misread a right answer (participants report judge errors)?
   - was it a refusal or an error (BadRequest, truncated output)? Those are not failures.
   Write the outcome with the date into the candidate's `notes` and a row in docs/DESIGN.md section 4.
5. **Variants**: submit one or two variants as well to show the failure is reproducible.
6. **Select 2 finals** before **2026-12-15 23:59 UTC** ("Select up to 2 tasks for final evaluation" in the
   HFE Tasks UI), by the rule in DESIGN.md D5. Set their status to `final`.

After the deadline, keep the repository private: selected tasks may enter a future HFE dataset.
