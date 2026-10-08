"""Rebuild-Verification Harness — the Phase-1 gate referee.

Reconstructs each captured section TWO ways (RAW = stored HTML+CSS+assets, and
TOKEN = the same with raw values swapped for OUR tokens), renders both in the
pinned Chromium from LOCAL files (zero network to brand sites), and pixel-diffs
the result against the original captured screenshots — turning the Phase-1
advancement gate into an objective PASS/FAIL.

Does NOT modify the capture pipeline and does NOT start Phase 2.
"""
