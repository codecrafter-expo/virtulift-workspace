#!/usr/bin/env python
"""Trybe Brand API client (jointrybe.com) — Celeste L'Amour Core Creators.

Read-only. Auth is `Authorization: Bearer $TRYBE_API_KEY`, loaded from the .env
next to this file (never hard-code the key, never echo it).

Spec: https://api.jointrybe.com/v1/openapi.json  (cached here as trybe-openapi.json)
Docs: https://jointrybe.com/help/api-reference

The API also exposes three state-changing review endpoints
(POST /submissions/{id}/approve | reject | request-revision). They are
deliberately NOT implemented here — approving a submission pays a creator.

Usage:
    python trybe.py creators
    python trybe.py creator <creator_id>
    python trybe.py performance [--start 2026-08-01] [--end 2026-08-25]
    python trybe.py submissions [--status pending]
    python trybe.py raw /creators --limit 5
Add --json to any command to dump raw JSON instead of the table.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.jointrybe.com/v1"
USER_AGENT = "celeste-trybe-client/1.0 (+https://jointrybe.com)"
ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")


def load_key():
    key = os.environ.get("TRYBE_API_KEY")
    if not key and os.path.exists(ENV_PATH):
        with open(ENV_PATH, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("TRYBE_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        sys.exit(f"TRYBE_API_KEY not set and not found in {ENV_PATH}")
    return key


def get(path, **params):
    """Single GET. Returns the decoded JSON body."""
    params = {k: v for k, v in params.items() if v is not None}
    url = f"{BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {load_key()}",
        "Accept": "application/json",
        # Cloudflare on api.jointrybe.com 403s the default urllib UA (error 1010).
        "User-Agent": USER_AGENT,
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        sys.exit(f"HTTP {e.code} on {path}\n{body}")


def get_all(path, **params):
    """Follow next_cursor until exhausted. Returns the flattened data list."""
    out, after = [], None
    while True:
        page = get(path, limit=params.pop("limit", 100), after=after, **params)
        out.extend(page.get("data", []))
        if not page.get("has_more"):
            return out
        after = page.get("next_cursor")
        if not after:
            return out


def cents(v):
    return f"${(v or 0) / 100:,.2f}"


def main():
    ap = argparse.ArgumentParser(description="Trybe Brand API (read-only)")
    ap.add_argument("command", choices=["creators", "creator", "performance", "submissions", "raw"])
    ap.add_argument("target", nargs="?", help="creator_id, or path for `raw`")
    ap.add_argument("--status", choices=["pending", "approved", "rejected", "revision_requested"])
    ap.add_argument("--creator-id")
    ap.add_argument("--start", help="performance start_date YYYY-MM-DD")
    ap.add_argument("--end", help="performance end_date YYYY-MM-DD")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--json", action="store_true", help="dump raw JSON")
    a = ap.parse_args()

    if a.command == "creators":
        rows = get_all("/creators")
        if a.json:
            print(json.dumps(rows, indent=2)); return
        print(f"{len(rows)} creators\n")
        for c in rows:
            print(f"  {c['joined_at'][:19].replace('T', ' ')}  {c['name'][:32]:34} {c['id']}")

    elif a.command == "creator":
        if not a.target:
            sys.exit("usage: python trybe.py creator <creator_id>")
        print(json.dumps(get(f"/creators/{a.target}"), indent=2))

    elif a.command == "performance":
        rows = get_all("/creator-performance", start_date=a.start, end_date=a.end,
                       creator_id=a.creator_id)
        if a.json:
            print(json.dumps(rows, indent=2)); return
        rows.sort(key=lambda r: r["performance"].get("trybe_gmv_cents") or 0, reverse=True)
        window = rows[0]["performance"] if rows else {}
        print(f"window {window.get('start_date')} .. {window.get('end_date')}  ({len(rows)} creators)\n")
        print(f"  {'CREATOR':34} {'GMV':>12} {'EARNED':>10} {'CONV':>5} {'SUBS':>5} {'ADS':>4}")
        tot_gmv = tot_earn = 0
        for r in rows:
            p, c = r["performance"], r["creator"]
            tot_gmv += p.get("trybe_gmv_cents") or 0
            tot_earn += p.get("earnings_cents") or 0
            print(f"  {c['name'][:32]:34} {cents(p.get('trybe_gmv_cents')):>12} "
                  f"{cents(p.get('earnings_cents')):>10} {p.get('trybe_conversions', 0):>5} "
                  f"{p.get('active_submissions', 0):>5} {p.get('ads', 0):>4}")
        print(f"\n  {'TOTAL':34} {cents(tot_gmv):>12} {cents(tot_earn):>10}")

    elif a.command == "submissions":
        rows = get_all("/submissions", status=a.status, creator_id=a.creator_id)
        if a.json:
            print(json.dumps(rows, indent=2)); return
        print(f"{len(rows)} submissions" + (f" (status={a.status})" if a.status else "") + "\n")
        for s in rows:
            print(f"  {s.get('status','?'):20} {(s.get('creator') or {}).get('name','?')[:28]:30} {s.get('id')}")

    elif a.command == "raw":
        if not a.target:
            sys.exit("usage: python trybe.py raw /creators [--limit N]")
        print(json.dumps(get(a.target, limit=a.limit), indent=2))


if __name__ == "__main__":
    main()
