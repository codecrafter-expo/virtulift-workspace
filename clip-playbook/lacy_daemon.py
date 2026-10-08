#!/usr/bin/env python
"""
lacy_daemon.py - always-on supervisor: waits for a channel to go live, then runs the
chat-spike auto-clipper, then goes back to waiting. Forever.

This exists because every in-session watcher so far has died silently when the Claude session
ended, and a dead watcher looks exactly like a quiet stream. Run this as a Windows Scheduled
Task instead and it survives logout, reboot and any session ending.

    python lacy_daemon.py                       # foreground
    python lacy_daemon.py --channel n3on        # different channel (Kick unsupported - Twitch only)
    python lacy_daemon.py --install-task        # register a Windows Scheduled Task at logon
    python lacy_daemon.py --status              # is it running? what has it caught?

Everything it does is logged to daemon.log so a silent failure is visible after the fact.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "daemon.log")
CLIPLOG = os.path.join(ROOT, "clip_log.jsonl")
TASK_NAME = "LacyClipDaemon"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def is_live(channel):
    """-> (live: bool|None, info: str). None means the check itself failed."""
    try:
        r = subprocess.run(
            [sys.executable, os.path.join(ROOT, "twitch_clipper.py"), "live", "--channel", channel],
            capture_output=True, text=True, timeout=60, cwd=ROOT,
        )
        out = (r.stdout or "") + (r.stderr or "")
        if "is LIVE" in out:
            return True, out.strip().replace("\n", " | ")[:160]
        if "is OFFLINE" in out:
            return False, ""
        return None, out.strip()[:160]
    except Exception as e:
        return None, str(e)[:120]


def clip_count():
    try:
        with open(CLIPLOG, encoding="utf-8") as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


def run_session(channel, threshold, cooldown, max_clips):
    """Run the clipper for one live session. Returns when it exits."""
    before = clip_count()
    log(f"LIVE -> starting clipper (threshold {threshold}x, cap {max_clips})")
    try:
        p = subprocess.run(
            [sys.executable, os.path.join(ROOT, "watch_and_clip.py"),
             "--channel", channel, "--threshold", str(threshold),
             "--cooldown", str(cooldown), "--max-clips", str(max_clips)],
            capture_output=True, text=True, cwd=ROOT,
        )
        for ln in (p.stdout or "").splitlines():
            if "CLIPPED" in ln or "failed" in ln.lower():
                log("  " + ln.strip())
    except Exception as e:
        log(f"  clipper crashed: {str(e)[:160]}")
    gained = clip_count() - before
    log(f"session over - {gained} new clip(s), {clip_count()} total")


def install_task():
    """Register a Windows Scheduled Task that runs this daemon at logon and keeps it alive."""
    script = os.path.join(ROOT, "lacy_daemon.py")
    cmd = [
        "schtasks", "/Create", "/TN", TASK_NAME, "/SC", "ONLOGON", "/RL", "LIMITED", "/F",
        "/TR", f'"{sys.executable}" "{script}"',
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())
    if r.returncode == 0:
        print(f"\nRegistered '{TASK_NAME}' - starts at every logon.")
        print("Start it now without logging out:")
        print(f"    schtasks /Run /TN {TASK_NAME}")
        print(f"Remove it:\n    schtasks /Delete /TN {TASK_NAME} /F")
    return r.returncode


def status():
    r = subprocess.run(["schtasks", "/Query", "/TN", TASK_NAME, "/FO", "LIST"],
                       capture_output=True, text=True)
    print(r.stdout.strip() if r.returncode == 0 else f"task '{TASK_NAME}' not registered")
    print(f"\nclips logged: {clip_count()}")
    if os.path.exists(LOG):
        print(f"\nlast 12 lines of {LOG}:")
        with open(LOG, encoding="utf-8") as f:
            for ln in f.readlines()[-12:]:
                print("  " + ln.rstrip())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--channel", default="lacy")
    p.add_argument("--threshold", type=float, default=2.5)
    p.add_argument("--cooldown", type=int, default=140)
    p.add_argument("--max-clips", type=int, default=14)
    p.add_argument("--poll", type=int, default=120, help="seconds between live checks")
    p.add_argument("--install-task", action="store_true")
    p.add_argument("--status", action="store_true")
    a = p.parse_args()

    if a.install_task:
        sys.exit(install_task())
    if a.status:
        status()
        return

    log(f"daemon start - watching {a.channel} every {a.poll}s")
    was_live, fails, last_beat = False, 0, time.time()
    while True:
        live, info = is_live(a.channel)

        if live is None:
            fails += 1
            # NEVER go permanently silent. The previous version logged only at 1/10/60, so a
            # daemon stuck failing forever became indistinguishable from a quiet stream - that
            # is exactly how both 2026-08-04 surgery streams were missed. Log on a decaying
            # schedule that still fires periodically no matter how long the outage runs.
            if fails <= 3 or fails % 30 == 0:
                log(f"live-check FAILED x{fails}: {info[:200]}")
            time.sleep(min(a.poll * 2, 600))
            continue
        if fails:
            log(f"live-check recovered after {fails} failure(s)")
        fails = 0

        # Heartbeat: prove the loop is alive even when nothing is happening, so "no clips"
        # can be distinguished from "process died".
        if time.time() - last_beat > 3600:
            log(f"heartbeat - alive, {a.channel} offline, {clip_count()} clips logged")
            last_beat = time.time()

        if live and not was_live:
            log(f"{info}")
            run_session(a.channel, a.threshold, a.cooldown, a.max_clips)
            was_live = True
            # clipper exited: either the cap was hit or the stream ended. Re-check next loop.
            was_live = False
        elif not live:
            was_live = False
        time.sleep(a.poll)


if __name__ == "__main__":
    main()
