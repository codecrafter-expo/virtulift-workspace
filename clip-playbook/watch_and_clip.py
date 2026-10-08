#!/usr/bin/env python
"""
watch_and_clip.py - watch a live channel's chat and clip when the crowd reacts.

Chat rate is a proxy for "something just happened". This holds a rolling baseline of messages
per second, and when the rate spikes past a multiple of that baseline it fires
POST /helix/clips - which captures the PRECEDING ~90 seconds, so the moment is already in the
can by the time chat reacts to it.

    python watch_and_clip.py --channel lacy
    python watch_and_clip.py --channel lacy --threshold 3.0 --max-clips 8 --dry-run

Every clip is logged to clip_log.jsonl with the trigger rate and the chat markers that fired,
so you can judge afterwards whether the detector is picking the right moments.

SCOPE: this creates clips on your Twitch account (a normal viewer action, and deletable).
It does NOT post anything anywhere. Publishing stays a human decision.
"""

import argparse
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(ROOT, ".twitch")
TOKENS = os.path.join(ROOT, ".twitch_tokens.json")
LOG = os.path.join(ROOT, "clip_log.jsonl")

MARKERS = {
    "shock":   r"wtf|omg|no way|what the|💀|😳",
    "laugh":   r"lmao|lmfao|😂|😭|kekw|lul|icant|crying",
    "concern": r"not funny|bullied|damn|hurt|ouch|stop|poor|nooo",
    "hype":    r"lets ?go|letsgo|sheesh|🔥|goated|w ",
}


TOKEN_URL = "https://id.twitch.tv/oauth2/token"


def _cid():
    return re.search(r'TWITCH_CLIENT_ID=(\S+)', open(CFG, encoding="utf-8-sig").read()).group(1)


def creds():
    """Read the token fresh from disk every time - never cache it in memory.

    Twitch access tokens last ~4h. An earlier version grabbed the token once at startup and
    held it, so on a long stream every clip call started returning 401 and the watcher exited
    mid-stream - silently, because a dead process and a quiet one look identical.
    """
    tok = json.load(open(TOKENS, encoding="utf-8"))["access_token"]
    cid = _cid()
    return cid, {"Client-Id": cid, "Authorization": f"Bearer {tok}"}


def refresh_token():
    """Exchange the refresh token for a new access token. True on success."""
    try:
        t = json.load(open(TOKENS, encoding="utf-8"))
        if not t.get("refresh_token"):
            return False
        body = urllib.parse.urlencode({
            "client_id": _cid(),
            "grant_type": "refresh_token",
            "refresh_token": t["refresh_token"],
        }).encode()
        req = urllib.request.Request(TOKEN_URL, data=body)
        with urllib.request.urlopen(req, timeout=25) as r:
            new = json.loads(r.read())
        new["obtained_at"] = int(time.time())
        with open(TOKENS, "w", encoding="utf-8") as f:
            json.dump(new, f, indent=2)
        return True
    except Exception:
        return False


def api(path, headers, method="GET"):
    try:
        r = urllib.request.Request("https://api.twitch.tv/helix" + path, headers=headers, method=method)
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, json.loads(resp.read() or "{}")
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw or "{}")
        except json.JSONDecodeError:
            return e.code, {"raw": raw[:200]}


def irc_connect(channel):
    s = socket.socket()
    s.settimeout(6)
    s.connect(("irc.chat.twitch.tv", 6667))
    s.send(b"PASS SCHMOOPIIE\r\nNICK justinfan" + str(int(time.time()) % 99999).encode() + b"\r\n")
    s.send(f"JOIN #{channel}\r\n".encode())
    return s


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--channel", required=True)
    p.add_argument("--threshold", type=float, default=2.6, help="spike = rate > baseline * this")
    p.add_argument("--min-rate", type=float, default=1.5, help="ignore spikes below this msg/sec")
    p.add_argument("--cooldown", type=int, default=150, help="seconds between clips")
    p.add_argument("--max-clips", type=int, default=10, help="stop after this many (session cap)")
    p.add_argument("--baseline-window", type=int, default=180, help="seconds of history for baseline")
    p.add_argument("--dry-run", action="store_true", help="detect and log, never actually clip")
    a = p.parse_args()

    cid, H = creds()
    st, u = api(f"/users?login={urllib.parse.quote(a.channel)}", H)
    if st != 200 or not u.get("data"):
        sys.exit(f"cannot resolve channel: {u}")
    bid, name = u["data"][0]["id"], u["data"][0]["display_name"]

    st, s_ = api(f"/streams?user_id={bid}", H)
    if not (s_.get("data") or []):
        sys.exit(f"{name} is OFFLINE - nothing to watch")
    info = s_["data"][0]
    print(f"watching {name} - {info.get('game_name')} - {info.get('viewer_count'):,} viewers")
    print(f"threshold {a.threshold}x baseline | cooldown {a.cooldown}s | cap {a.max_clips}"
          + ("  [DRY RUN]" if a.dry_run else ""))

    sock = irc_connect(a.channel)
    buf = ""
    buckets = deque()            # (timestamp, count, text)
    recent_text = deque(maxlen=400)
    clips, last_clip = 0, 0.0
    last_refresh = time.time()
    bucket_t, bucket_n, bucket_txt = time.time(), 0, []

    while clips < a.max_clips:
        try:
            data = sock.recv(8192).decode("utf-8", "replace")
            if not data:
                raise ConnectionError("empty read")
        except (socket.timeout, ConnectionError, OSError):
            try:
                sock.close()
            except OSError:
                pass
            time.sleep(2)
            try:
                sock = irc_connect(a.channel)
                buf = ""
                continue
            except OSError:
                time.sleep(5)
                continue

        if data.startswith("PING"):
            sock.send(b"PONG :tmi.twitch.tv\r\n")
            continue
        buf += data
        while "\r\n" in buf:
            line, buf = buf.split("\r\n", 1)
            m = re.match(r"^:(\w+)!.*PRIVMSG #\w+ :(.*)$", line)
            if m:
                bucket_n += 1
                bucket_txt.append(m.group(2))

        now = time.time()
        if now - last_refresh > 3000:            # ~50 min, well inside the ~4h token life
            if refresh_token():
                print(f"[{time.strftime('%H:%M')}] token refreshed proactively", flush=True)
            last_refresh = now
        if now - bucket_t < 5:
            continue

        # close the 5s bucket
        buckets.append((now, bucket_n, " ".join(bucket_txt)))
        recent_text.extend(bucket_txt)
        rate = bucket_n / (now - bucket_t)
        bucket_t, bucket_n, bucket_txt = now, 0, []
        while buckets and now - buckets[0][0] > a.baseline_window:
            buckets.popleft()

        hist = list(buckets)[:-1]
        if len(hist) < 6:
            # progress goes to STDERR: it uses \r, so a stdout filter buffers it and dumps the
            # whole blob whenever a real line arrives, flooding the monitor.
            print(f"  calibrating... {rate:.1f} msg/s", end="\r", flush=True, file=sys.stderr)
            continue
        baseline = sum(b[1] for b in hist) / (len(hist) * 5.0)
        ratio = rate / baseline if baseline > 0.05 else 0

        print(f"  rate {rate:5.1f}/s  baseline {baseline:5.1f}/s  ratio {ratio:4.1f}x  clips {clips}   ",
              end="\r", flush=True, file=sys.stderr)

        spiked = ratio >= a.threshold and rate >= a.min_rate
        if not spiked or now - last_clip < a.cooldown:
            continue

        blob = " ".join(list(recent_text)[-120:]).lower()
        sig = {k: len(re.findall(v, blob)) for k, v in MARKERS.items()}
        top = max(sig, key=sig.get) if any(sig.values()) else "unknown"

        entry = {"ts": time.strftime("%H:%M:%S"), "rate": round(rate, 2),
                 "baseline": round(baseline, 2), "ratio": round(ratio, 2),
                 "markers": sig, "dominant": top}

        if a.dry_run:
            entry["clip"] = "DRY RUN"
            print(f"\n[{entry['ts']}] SPIKE {ratio:.1f}x ({top}) - would clip")
        else:
            _, H = creds()                       # re-read from disk; may have been refreshed
            st, out = api(f"/clips?broadcaster_id={bid}", H, "POST")
            if st == 401:
                print(f"\n[{entry['ts']}] 401 - refreshing token...", flush=True)
                if refresh_token():
                    _, H = creds()
                    st, out = api(f"/clips?broadcaster_id={bid}", H, "POST")
                    print("  refreshed, retried", flush=True)
            if st == 202 and out.get("data"):
                c = out["data"][0]
                entry["clip"] = c["id"]
                entry["url"] = f"https://clips.twitch.tv/{c['id']}"
                entry["edit_url"] = c["edit_url"]
                clips += 1
                last_clip = now
                print(f"\n[{entry['ts']}] CLIPPED  {ratio:.1f}x spike ({top})  {entry['url']}")
            else:
                entry["clip"] = f"FAILED {st}"
                print(f"\n[{entry['ts']}] clip failed {st}: {str(out)[:120]}", flush=True)
                if st == 401:
                    print("  401 survived a refresh - run: python twitch_clipper.py auth",
                          flush=True)
                # keep watching either way; one failure must not end the session

        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    print(f"\ndone - {clips} clips. log: {LOG}")


if __name__ == "__main__":
    main()
