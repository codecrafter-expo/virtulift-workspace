"""
Topics — one module per Short. Data only, no logic.

The point of this package is the repeatability test: if a new video needs a new
module here and nothing else, the format is a format. If it needs edits to
build_medical.py, it was a one-off dressed up as a pipeline.

A topic module exports:
    SLUG      output folder + filename stem
    TITLE     for the upload sheet
    VOICE     edge-tts voice id
    RATE      edge-tts rate, e.g. "-8%"
    BEATS     [(sentence, [scene, ...]), ...]  — one entry per spoken sentence
    FILLER    scenes pulled in when a beat needs more variety than its pool has
"""
from __future__ import annotations

import importlib


def load(name: str):
    m = importlib.import_module(f"topics.{name}")
    for f in ("SLUG", "TITLE", "VOICE", "RATE", "BEATS", "FILLER"):
        if not hasattr(m, f):
            raise AttributeError(f"topic '{name}' is missing {f}")
    return m
