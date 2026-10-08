#!/usr/bin/env python
"""
kick_watch.py - live-status watcher for a Kick channel.

Kick has NO clips API - no create, no list, no get. So unlike the Twitch pipeline, this cannot
capture anything. All it does is tell you the moment a channel goes live (and optionally track
viewer-count surges, which are a rough proxy for "something is happening"), so YOU can hit
Kick's own clip button while the moment is fresh.

    python kick_watch.py --channel n3on                 # poll until live, then report
    python kick_watch.py --channel n3on --once          # single status check
    python kick_watch.py --channel n3on --surge 1.35    # also flag viewer surges

Output is one line per event, so it works as a Monitor command.
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.request

UA = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
}

# Stream titles routinely contain emoji; the Windows console defaults to cp1252 and a bare
# print() of one raises UnicodeEncodeError mid-run. Force UTF-8 with replacement.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


def channel(slug):
    """Return the channel payload, or None if the request was blocked/failed."""
    url = f"https://kick.com/api/v2/channels/{slug}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def status(slug):
    """-> (is_live, info dict). info is empty when offline/unknown."""
    c = channel(slug)
    if not c:
        return None, {}
    ls = c.get("livestream")
    if not ls:
        return False, {"followers": c.get("followers_count")}
    return True, {
        "title": (ls.get("session_title") or "")[:100],
        "viewers": ls.get("viewer_count") or 0,
        "category": ((ls.get("categories") or [{}])[0] or {}).get("name", "?"),
        "started": ls.get("start_time"),
        "followers": c.get("followers_count"),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--channel", required=True)
    p.add_argument("--interval", type=int, default=120, help="seconds between polls")
    p.add_argument("--once", action="store_true")
    p.add_argument("--surge", type=float, default=0.0,
                   help="flag when viewers exceed this multiple of the rolling average (0=off)")
    a = p.parse_args()

    live, info = status(a.channel)
    if a.once:
        if live is None:
            print(f"{a.channel}: request blocked - cannot determine status")
        elif live:
            print(f"{a.channel} is LIVE - {info['category']} - {info['viewers']:,} viewers")
            print(f"  {info['title']}")
        else:
            print(f"{a.channel} is OFFLINE")
        return

    prev, hist, fails = live, [], 0
    print(f"watching kick/{a.channel} (every {a.interval}s) - currently "
          f"{'LIVE' if live else 'offline' if live is not None else 'unknown'}", flush=True)

    while True:
        time.sleep(a.interval)
        live, info = status(a.channel)

        if live is None:                       # transient block - don't spam, don't flap
            fails += 1
            if fails in (5, 20):
                print(f"[{time.strftime('%H:%M')}] kick unreachable x{fails}", flush=True)
            continue
        fails = 0

        if live and not prev:
            print(f"N3ON IS LIVE >> {info['category']} | {info['viewers']:,} viewers | "
                  f"{info['title']}", flush=True)
            hist = []
        elif prev and not live:
            print(f"[{time.strftime('%H:%M')}] {a.channel} went offline", flush=True)
        elif live and a.surge:
            v = info["viewers"]
            if len(hist) >= 5:
                avg = sum(hist) / len(hist)
                if avg > 0 and v / avg >= a.surge:
                    print(f"VIEWER SURGE >> {v:,} vs {avg:,.0f} avg "
                          f"({v/avg:.2f}x) - something may be happening", flush=True)
                    hist = []
            hist.append(v)
            hist = hist[-15:]
        prev = live


if __name__ == "__main__":
    main()
