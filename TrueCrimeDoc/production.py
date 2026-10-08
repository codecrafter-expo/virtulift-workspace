#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
production.py - Cadence planner and pipeline tracker.

The premise, from FORMAT-SPEC.md: @DrInsanityCrime's view spread is only 4.5x
(5.08M floor, 22.75M ceiling, 13.5M median). His format does not fail. What
varies is his calendar - 13.5 days between uploads with a std dev of 4.0, from
a 6-day gap to a 20-day gap.

Beating him therefore is not a content problem. It is a queueing problem.

Public-records latency is weeks to months and is unpredictable per request. If
you file reactively you inherit that variance and your calendar wobbles exactly
like his. If you hold enough requests in flight, arrivals smooth out and you
publish from inventory on a fixed slot.

How many is "enough" is Little's Law:

    L = lambda * W          L = cases in flight
                            lambda = publish rate (videos/day)
                            W = mean days from filing to published

adjusted for the fact that a share of requests come back denied, exempt or
useless:

    L_required = (lambda * W) / yield_rate

Usage:
    python production.py --baseline
    python production.py --plan --cadence 7
    python production.py --plan --cadence 7 --foia-days 60 --yield 0.5
    python production.py --calendar 12
    python production.py --status
"""

import argparse
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"

# --------------------------------------------------------------------------
# Measured baseline - @DrInsanityCrime, 15 uploads, 2026-01-23 to 2026-07-31
# --------------------------------------------------------------------------

BASELINE_GAPS = [14.22, 9.81, 14.24, 11.24, 19.43, 14.11, 8.10,
                 6.00, 15.66, 14.03, 18.29, 19.88, 10.00, 14.00]

BASELINE_VIEWS_M = [5.08, 7.76, 9.70, 10.29, 12.30, 12.39, 12.85,
                    14.07, 14.58, 17.03, 17.62, 17.74, 19.75, 22.75]

# He has moved his last three uploads onto a scheduled 19:00 UTC slot.
HIS_SLOT_UTC_HOUR = 19

# Pipeline stages, in order. A case sits in exactly one.
STAGES = [
    "shortlist",   # case identified, closed, worth covering
    "requested",   # records request filed, waiting on the agency
    "received",    # footage in hand
    "scripted",    # narration written, facts checked
    "recorded",    # voiceover done
    "edited",      # cut and mastered
    "scheduled",   # uploaded, slot booked, not public
    "published",
]

# Stages that count as "in flight" for Little's Law - filed but not yet out.
IN_FLIGHT = set(STAGES[:-1])


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _stdev(xs):
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return 0.0
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


# --------------------------------------------------------------------------

def cmd_baseline():
    m, sd = _mean(BASELINE_GAPS), _stdev(BASELINE_GAPS)
    print("\n  BASELINE - @DrInsanityCrime, 15 uploads (2026-01-23 -> 2026-07-31)\n")
    print(f"    upload gap      mean {m:.1f} d   std dev {sd:.1f} d")
    print(f"                    min  {min(BASELINE_GAPS):.1f} d   "
          f"max {max(BASELINE_GAPS):.1f} d")
    print(f"    implied rate    {365 / m:.1f} videos/year\n")
    print(f"    views (n=14)    median {_median(BASELINE_VIEWS_M):.2f}M")
    print(f"                    min {min(BASELINE_VIEWS_M):.2f}M   "
          f"max {max(BASELINE_VIEWS_M):.2f}M")
    print(f"                    spread {max(BASELINE_VIEWS_M)/min(BASELINE_VIEWS_M):.1f}x\n")
    print("    Read: the format is reliable and the calendar is not.")
    print(f"    A {sd:.1f}-day std dev on a {m:.1f}-day mean is a +/-30% wobble.")
    print("    Every video he has published in six months cleared 5M views.\n")
    return 0


def cmd_plan(cadence, foia_days, prod_days, yield_rate, weeks):
    """Little's Law sizing for a target cadence."""
    W = foia_days + prod_days
    lam = 1.0 / cadence
    l_raw = lam * W
    l_req = l_raw / yield_rate
    filings_per_month = (30.0 / cadence) / yield_rate

    base_m = _mean(BASELINE_GAPS)
    per_year = 365 / cadence
    his_year = 365 / base_m

    print(f"\n  CADENCE PLAN - one upload every {cadence} days\n")
    print(f"    pipeline latency W    {foia_days:.0f} d records + "
          f"{prod_days:.0f} d production = {W:.0f} d")
    print(f"    publish rate lambda   {lam:.4f} videos/day")
    print(f"    request yield         {yield_rate:.0%} usable\n")
    print(f"    cases in flight       lambda * W        = {l_raw:.1f}")
    print(f"    REQUIRED IN FLIGHT    / yield           = {math.ceil(l_req)}")
    print(f"    new filings needed    {filings_per_month:.1f} per month\n")

    print(f"    output    you {per_year:.0f} videos/yr   "
          f"him {his_year:.0f} videos/yr   "
          f"({per_year / his_year:.1f}x)\n")

    # Warm-up: you cannot publish weekly until the first cohort lands.
    print(f"    WARM-UP   first {math.ceil(W / 7)} weeks produce nothing publishable.")
    print(f"              File all {math.ceil(l_req)} requests in week 1, then wait.")
    print(f"              Bridge the gap with Tier 3 PIO footage (SOURCING.md)")
    print(f"              or licensed material, or launch late with inventory.\n")

    if cadence < 7:
        print("    WARNING   sub-weekly on 45-120 min documentaries is a studio")
        print("              workload, not a solo one. Model your edit hours before")
        print("              committing to a slot you will miss.\n")
    return 0


def _load_cases():
    if not CASES.exists():
        return []
    out = []
    for p in sorted(CASES.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            d["_file"] = p.name
            out.append(d)
        except json.JSONDecodeError as e:
            print(f"  ! {p.name}: bad JSON ({e})", file=sys.stderr)
    return out


def cmd_status(cadence):
    cases = _load_cases()
    if not cases:
        print(f"\n  No case files in {CASES}/ yet.")
        print("  Copy cases/example.json and fill one in per case.\n")
        return 0

    by_stage = {s: [] for s in STAGES}
    unknown = []
    for c in cases:
        st = c.get("stage", "").strip().lower()
        (by_stage[st] if st in by_stage else unknown).append(c)

    print(f"\n  PIPELINE - {len(cases)} cases in {CASES}/\n")
    for s in STAGES:
        n = len(by_stage[s])
        bar = "#" * n
        print(f"    {s:<11} {n:>3}  {bar}")
        for c in by_stage[s]:
            print(f"                  - {c.get('slug', c['_file'])}")
    if unknown:
        print(f"\n    ! {len(unknown)} case(s) with an unrecognized stage:")
        for c in unknown:
            print(f"        {c['_file']}: stage={c.get('stage')!r}")
        print(f"      Valid stages: {', '.join(STAGES)}")

    in_flight = sum(len(by_stage[s]) for s in STAGES if s in IN_FLIGHT)
    ready = len(by_stage["scheduled"]) + len(by_stage["edited"])

    print(f"\n    in flight     {in_flight}")
    print(f"    ready to ship {ready}  "
          f"(defends {ready * cadence} days of slots)\n")

    # Default plan assumptions, kept in step with cmd_plan defaults.
    need = math.ceil(((1.0 / cadence) * (45 + 10)) / 0.6)
    if in_flight < need:
        print(f"    UNDER-SUPPLIED for a {cadence}-day cadence.")
        print(f"    Need ~{need} in flight, have {in_flight}. "
              f"File {need - in_flight} more request(s).\n")
    else:
        print(f"    Supply OK for a {cadence}-day cadence (need ~{need}).\n")
    return 0


def cmd_calendar(n, cadence, hour, weekday):
    """Next n publish slots on a fixed weekly slot, in UTC."""
    now = datetime.now(timezone.utc)
    d = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    while d.weekday() != weekday or d <= now:
        d += timedelta(days=1)

    print(f"\n  SLOT CALENDAR - every {cadence} d, "
          f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][weekday]} "
          f"{hour:02d}:00 UTC\n")
    print(f"    (his last 3 uploads went out at {HIS_SLOT_UTC_HOUR}:00 UTC - "
          f"he is only now\n     moving to a fixed slot. Pick a different hour "
          f"and own it.)\n")
    cases = {c.get("slot"): c for c in _load_cases() if c.get("slot")}
    for i in range(n):
        slot = d + timedelta(days=cadence * i)
        key = slot.strftime("%Y-%m-%d")
        held = cases.get(key)
        mark = f"  <- {held.get('slug')}" if held else "  <- OPEN"
        print(f"    {slot.strftime('%a %Y-%m-%d %H:%M UTC')}{mark}")
    print()
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--baseline", action="store_true",
                   help="show his measured cadence and view distribution")
    g.add_argument("--plan", action="store_true",
                   help="size the pipeline for a target cadence")
    g.add_argument("--status", action="store_true",
                   help="show current pipeline state from cases/*.json")
    g.add_argument("--calendar", type=int, metavar="N",
                   help="print the next N publish slots")

    ap.add_argument("--cadence", type=float, default=7,
                    help="days between uploads (default 7)")
    ap.add_argument("--foia-days", type=float, default=45,
                    help="mean days from filing to footage in hand (default 45)")
    ap.add_argument("--prod-days", type=float, default=10,
                    help="mean days from footage to finished cut (default 10)")
    ap.add_argument("--yield", dest="yield_rate", type=float, default=0.6,
                    help="share of requests that come back usable (default 0.6)")
    ap.add_argument("--weeks", type=int, default=52)
    ap.add_argument("--hour", type=int, default=17, help="slot hour UTC (default 17)")
    ap.add_argument("--weekday", type=int, default=3,
                    help="0=Mon .. 6=Sun (default 3, Thursday)")
    a = ap.parse_args()

    if not 0 < a.yield_rate <= 1:
        ap.error("--yield must be between 0 and 1")
    if a.cadence <= 0:
        ap.error("--cadence must be positive")

    if a.baseline:
        return cmd_baseline()
    if a.plan:
        return cmd_plan(a.cadence, a.foia_days, a.prod_days, a.yield_rate, a.weeks)
    if a.status:
        return cmd_status(a.cadence)
    return cmd_calendar(a.calendar, a.cadence, a.hour, a.weekday)


if __name__ == "__main__":
    sys.exit(main())
