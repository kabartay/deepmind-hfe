# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Mukharbek Organokov
"""Scripted candidate images with an answer key by construction (openspec add-drawn-images).

Each generator takes a seed, searches forward to the first layout that passes its legibility checks and
returns a `Drawing`: the image, the answer key and the numbers behind the checks.
"""
