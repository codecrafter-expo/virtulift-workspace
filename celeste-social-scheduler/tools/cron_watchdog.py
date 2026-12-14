"""Fire the Instagram publisher when GitHub's scheduler does not.

WHY THIS EXISTS
The workflow carries `on.schedule` with cron '7,37 * * * *'. It has never
run. Not late -- never: as of 2026-12-14 the repository had 11 workflow runs
and every single one was event=workflow_dispatch, zero were event=schedule,
while the schedule block is present on the default branch and the workflow
reports state=active. Moving the minutes off the top of the hour, the
documented remedy for delayed schedules, changed nothing. That is GitHub's
scheduler, not something this repository can fix, and the visible cost is
real: nothing published between 01:59Z and 06:27Z on 2026-12-14 while nine
slots sat due.

WHAT IT DOES
Checks how long it has been since the publisher last finished. If that is
longer than --stale-minutes, it dispatches the workflow. That is all. The
publish itself still happens on GitHub's runners, against the queue on the
state branch, through exactly the same code path as before -- this only
supplies the trigger GitHub is failing to supply.

WHY IT DOES NOT PUBLISH LOCALLY BY DEFAULT
The queue is the orphan `scheduler-state` branch, not anything on disk. The
checkout at celeste-social-scheduler-live/ has its own stale state/queue.json.
A local run against that copy would re-publish slots the hosted runner has
already posted, because its idea of which slots are armed is hours out of
date. Duplicate reels on the brand account are worse than late ones, and
runner.DEFAULT_MAX_LATE_HOURS is 12, so lateness is absorbed anyway.

--allow-local-publish exists for the case where Actions itself is unavailable.
It syncs the state branch first, runs, and pushes back, mirroring the workflow
step for step so there is still one source of truth. It is off unless asked
for.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = "codecrafter-expo/virtulift-workspace"
WORKFLOW = "instagram-publisher.yml"
STATE_BRANCH = "scheduler-state"
PROJECT = Path(__file__).resolve().parent.parent
LOG = PROJECT / "state" / "watchdog.log"


def log(msg: str) -> None:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    line = f"{stamp}  {msg}"
    print(line, flush=True)
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


# gh phones home to check for a new release on EVERY invocation, and that
# check is what hung this watchdog. MEASURED 2026-12-14, same command, three
# runs each, from a subprocess exactly as below:
#     as shipped .............. 6.2s, 53.0s, 1.4s
#     GH_NO_UPDATE_CHECKER=1 .. 1.2s,  1.3s, 2.0s
# Under Task Scheduler the slow case blew past the old 120s timeout and the
# watchdog logged "CANNOT REACH ACTIONS" instead of checking anything. On
# 2026-12-14 that was 16 of 22 runs -- so for most of the day the publisher
# had NO safety net at all, which is how a 41-minute posting gap went
# unnoticed. The network was never the problem: the same call from an
# interactive shell took 1-2 seconds throughout.
#
# Keep GH_NO_UPDATE_CHECKER set. Do not "clean up" this env dict.
GH_ENV = {
    "GH_NO_UPDATE_CHECKER": "1",   # the actual fix
    "GH_PROMPT_DISABLED": "1",     # never block waiting for a terminal
    "GH_PAGER": "cat",
    "NO_COLOR": "1",
}


def gh(*args: str, timeout: int = 45, attempts: int = 3) -> subprocess.CompletedProcess:
    """Run gh, retrying briefly rather than blocking for one long timeout.

    Three 45s tries beat one 120s try: the failure mode here is an occasional
    stalled connection, and a fresh process gets a fresh one. The total stays
    under the 5-minute gap between watchdog runs even in the worst case.
    """
    exe = shutil.which("gh")
    if not exe:
        raise RuntimeError("the GitHub CLI is not on PATH; cannot reach Actions")
    env = dict(os.environ)
    env.update(GH_ENV)
    last: Exception | None = None
    for i in range(attempts):
        try:
            res = subprocess.run([exe, *args], capture_output=True, text=True,
                                 timeout=timeout, env=env)
            if res.returncode == 0 or i == attempts - 1:
                return res
            last = RuntimeError((res.stderr or "").strip()[:160])
        except subprocess.TimeoutExpired as exc:
            last = exc
            log(f"gh timed out after {timeout}s (try {i + 1}/{attempts})")
    raise last if last else RuntimeError("gh failed for an unknown reason")


def latest_runs(limit: int = 20) -> list[dict]:
    res = gh("run", "list", "--repo", REPO, "--workflow", WORKFLOW,
             "--limit", str(limit), "--json",
             "databaseId,status,conclusion,createdAt,updatedAt,event")
    if res.returncode != 0:
        raise RuntimeError(f"gh run list failed: {(res.stderr or '').strip()[:200]}")
    return json.loads(res.stdout or "[]")


def parse(ts: str) -> dt.datetime:
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stale-minutes", type=int, default=12,
                    help="dispatch if the publisher has not finished inside this "
                         "window. Default 12, down from 45 on 2026-12-14. The "
                         "old 45 was sized for a half-hourly cron, but posts "
                         "now go out about every 11 minutes, so 45 let a slot "
                         "sit 40+ minutes late while the watchdog called it "
                         "healthy. This number must stay BELOW the tightest "
                         "posting interval in the queue, or the net has a hole "
                         "the size of the difference.")
    ap.add_argument("--allow-local-publish", action="store_true",
                    help="if dispatching fails, publish from this machine, "
                         "syncing the state branch first")
    ap.add_argument("--dry-run", action="store_true",
                    help="report what it would do and change nothing")
    a = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc)
    try:
        runs = latest_runs()
    except Exception as exc:
        log(f"CANNOT REACH ACTIONS -- {exc}")
        return local_publish(a) if a.allow_local_publish and not a.dry_run else 1

    live = [r for r in runs if r["status"] in ("in_progress", "queued", "requested", "waiting")]
    if live:
        log(f"healthy -- run {live[0]['databaseId']} is {live[0]['status']}, standing down")
        return 0

    done = [r for r in runs if r["status"] == "completed"]
    if not done:
        log("no completed run on record -- dispatching")
        age = None
    else:
        newest = max(done, key=lambda r: parse(r["updatedAt"]))
        age = (now - parse(newest["updatedAt"])).total_seconds() / 60
        sched = sum(1 for r in runs if r.get("event") == "schedule")
        if age <= a.stale_minutes:
            log(f"healthy -- last run {newest['databaseId']} finished "
                f"{age:.0f} min ago ({newest['conclusion']}); "
                f"{sched}/{len(runs)} recent runs came from cron")
            return 0
        log(f"STALE -- last run {newest['databaseId']} finished {age:.0f} min ago, "
            f"over the {a.stale_minutes} min threshold; "
            f"{sched}/{len(runs)} recent runs came from cron")

    if a.dry_run:
        log("dry run -- would dispatch now")
        return 0

    res = gh("workflow", "run", WORKFLOW, "--repo", REPO, "--ref", "main")
    if res.returncode == 0:
        log("dispatched the publisher")
        return 0
    log(f"DISPATCH FAILED -- {(res.stderr or '').strip()[:200]}")
    return local_publish(a) if a.allow_local_publish else 1


def local_publish(a: argparse.Namespace) -> int:
    """Last resort: publish from here, against the real queue, then push it back.

    Mirrors the workflow's own steps -- fetch the state branch, drop its
    queue.json where the runner looks, run, copy back, push -- so the branch
    stays the single source of truth even when the trigger came from here.
    """
    log("falling back to publishing from this machine")
    tmp = Path(tempfile.mkdtemp(prefix="celeste-queue-"))
    try:
        url = f"https://github.com/{REPO}.git"
        r = subprocess.run(["git", "clone", "--depth", "1", "--branch", STATE_BRANCH,
                            url, str(tmp / "q")], capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            log(f"could not fetch the queue branch: {(r.stderr or '').strip()[:200]}")
            return 1
        state = PROJECT / "state"
        state.mkdir(parents=True, exist_ok=True)
        live_queue = state / "queue.json"
        if live_queue.exists():
            shutil.copy2(live_queue, state / "queue.local-before-watchdog.json")
        shutil.copy2(tmp / "q" / "queue.json", live_queue)

        r = subprocess.run([sys.executable, "-m", "scheduler.runner"],
                           cwd=str(PROJECT), capture_output=True, text=True, timeout=3600)
        log((r.stdout or "").strip()[-2000:] or "(runner produced no output)")
        if r.returncode != 0:
            log(f"runner exited {r.returncode}: {(r.stderr or '').strip()[:300]}")

        shutil.copy2(live_queue, tmp / "q" / "queue.json")
        q = tmp / "q"
        if subprocess.run(["git", "diff", "--quiet", "--", "queue.json"],
                          cwd=str(q)).returncode == 0:
            log("queue unchanged -- nothing was due")
            return 0
        for cmd in (["git", "config", "user.name", "celeste-scheduler"],
                    ["git", "config", "user.email", "celeste-scheduler@users.noreply.github.com"],
                    ["git", "add", "queue.json"],
                    ["git", "commit", "-m",
                     f"scheduler state {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%MZ} "
                     f"(published by the local watchdog, Actions unreachable)"],
                    ["git", "push", "origin", f"HEAD:{STATE_BRANCH}"]):
            rr = subprocess.run(cmd, cwd=str(q), capture_output=True, text=True, timeout=300)
            if rr.returncode != 0:
                log(f"{' '.join(cmd[:2])} failed: {(rr.stderr or '').strip()[:200]}")
                return 1
        log("queue pushed back to the state branch")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
