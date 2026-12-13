"""Hand Instagram publishing to GitHub Actions, or take it back.

The laptop cannot publish Instagram while it is off, and Instagram cannot be
scheduled -- /media_publish takes a creation_id and no time, and a container
expires in 24 hours -- so the only way a reel goes out at 3am with the lid
closed is for something else to be awake. .github/workflows/instagram-publisher.yml
is that something. This script is the switch.

It does three things, in this order, because the order is the whole safety
argument:

  1. stamps the live queue with publisher = github-actions
  2. pushes that queue to the scheduler-state branch
  3. disables the two Windows scheduled tasks

Step 1 before step 3 on purpose. Between them, BOTH runners read a queue that
names github-actions, so the laptop stands down on its own even though its task
is still enabled -- the window where two machines could both publish a reel
never opens. Doing it the other way round would leave a gap in which neither
publishes, and a crash in the middle would leave a gap in which both do.

  python tools_remote_cutover.py --check      what it would do, changes nothing
  python tools_remote_cutover.py --go         hand over
  python tools_remote_cutover.py --rollback   take it back to this laptop
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time

LIVE = pathlib.Path(
    os.environ.get("CELESTE_LIVE_DIR")
    or pathlib.Path.home() / "OneDrive" / "Desktop" / "celeste-social-scheduler-live"
)
QUEUE = LIVE / "state" / "queue.json"
LOCK = LIVE / "state" / "runner.lock"
REMOTE_ID = "github-actions"
STATE_BRANCH = "scheduler-state"
TASKS = ("CelesteSocialScheduler", "CelesteSocialSchedulerWake")
LOCK_FRESH_SECONDS = 600


def load_queue() -> dict:
    """The live queue, retrying a torn read.

    The runner writes through planner.save_atomic -- temp file then rename --
    but a reader can still open the temp file's successor mid-rename on
    Windows, and a half-written 1.7 MB JSON raises rather than returning
    nonsense. Retrying is cheaper than guessing.
    """
    for attempt in range(15):
        try:
            return json.loads(QUEUE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            if attempt == 14:
                raise
            time.sleep(1)
    raise AssertionError("unreachable")


def save_queue(queue: dict) -> None:
    tmp = QUEUE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(queue, indent=2), encoding="utf-8")
    os.replace(tmp, QUEUE)


def run(cmd: list[str], cwd: pathlib.Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def repo_url() -> str:
    got = run(["gh", "repo", "view", "--json", "url", "--jq", ".url"],
              cwd=pathlib.Path(__file__).resolve().parent)
    if got.returncode != 0:
        sys.exit(f"could not read the repo url: {got.stderr.strip()}")
    return got.stdout.strip() + ".git"


def branch_exists(url: str) -> bool:
    got = run(["git", "ls-remote", "--heads", url, STATE_BRANCH])
    if got.returncode != 0:
        sys.exit(f"could not reach the remote: {got.stderr.strip()}")
    return bool(got.stdout.strip())


def push_state(queue: dict, url: str, force: bool) -> None:
    """Put this queue on the state branch as a single standalone commit.

    A throwaway repo rather than a clone or a worktree: the branch carries one
    file and no shared history, so there is nothing to fetch, nothing of the
    workspace to drag along, and no way for this to disturb whatever the
    checkout it was run from is in the middle of.
    """
    if branch_exists(url) and not force:
        sys.exit(
            f"{STATE_BRANCH} already exists. Overwriting it would discard whatever\n"
            "the hosted runner has published since. Check its commits first, then\n"
            "re-run with --force if replacing it is really what you want."
        )
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="celeste-state-"))
    try:
        (tmp / "queue.json").write_text(json.dumps(queue, indent=2), encoding="utf-8")
        (tmp / "README.md").write_text(
            "# scheduler-state\n\n"
            "The live publishing queue for celeste-social-scheduler.\n\n"
            "This branch is written by .github/workflows/instagram-publisher.yml\n"
            "on main, and is the single source of truth for what has and has not\n"
            "been posted. Its commits are the publishing log: each one is a run\n"
            "that put something out.\n\n"
            "It is an orphan branch on purpose -- it shares no history with main\n"
            "and must never be merged into it.\n\n"
            "Do not edit it by hand while the workflow is enabled. To take\n"
            "publishing back to the laptop, run tools_remote_cutover.py --rollback,\n"
            "which copies this file back down before re-enabling the local task.\n",
            encoding="utf-8",
        )
        for cmd in (
            ["git", "init", "--quiet", "--initial-branch", STATE_BRANCH],
            ["git", "config", "user.name", "celeste-scheduler"],
            ["git", "config", "user.email", "celeste-scheduler@users.noreply.github.com"],
            ["git", "add", "."],
            ["git", "commit", "--quiet", "-m",
             f"scheduler state: handed to {REMOTE_ID}"],
            ["git", "remote", "add", "origin", url],
            ["git", "push", "--force", "origin", f"HEAD:{STATE_BRANCH}"],
        ):
            got = run(cmd, cwd=tmp)
            if got.returncode != 0:
                sys.exit(f"{' '.join(cmd[:2])} failed: {got.stderr.strip()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pull_state(url: str) -> dict:
    """The queue as the hosted runner last left it."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="celeste-state-"))
    try:
        got = run(["git", "clone", "--quiet", "--depth", "1",
                   "--branch", STATE_BRANCH, url, str(tmp / "s")])
        if got.returncode != 0:
            sys.exit(f"could not fetch {STATE_BRANCH}: {got.stderr.strip()}")
        return json.loads((tmp / "s" / "queue.json").read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def task_states() -> dict[str, str]:
    out = {}
    for name in TASKS:
        got = run(["powershell", "-NoProfile", "-Command",
                   f"(Get-ScheduledTask -TaskName '{name}' "
                   "-ErrorAction SilentlyContinue).State"])
        out[name] = (got.stdout or "").strip() or "missing"
    return out


def set_tasks(enabled: bool) -> None:
    verb = "Enable-ScheduledTask" if enabled else "Disable-ScheduledTask"
    for name in TASKS:
        got = run(["powershell", "-NoProfile", "-Command",
                   f"{verb} -TaskName '{name}' | Out-Null"])
        if got.returncode != 0:
            print(f"  ! {verb} {name}: {got.stderr.strip()[:200]}")


def lock_is_fresh() -> bool:
    if not LOCK.exists():
        return False
    return (time.time() - LOCK.stat().st_mtime) < LOCK_FRESH_SECONDS


def pending(queue: dict) -> list[dict]:
    return [s for s in queue.get("slots", [])
            if s.get("platform") == "instagram" and s.get("status") == "armed"]


def report(queue: dict) -> None:
    due = pending(queue)
    unhosted = [s for s in due if not (s.get("public_url") or s.get("asset_kind"))]
    print(f"  queue          {QUEUE}")
    print(f"  armed flag     {queue.get('armed')}")
    print(f"  publisher      {queue.get('publisher') or '(unstamped -- any runner)'}")
    print(f"  this host      {socket.gethostname()}")
    print(f"  IG slots armed {len(due)}")
    if due:
        print(f"  next due       {min(s['publish_at_utc'] for s in due)}")
        print(f"  last due       {max(s['publish_at_utc'] for s in due)}")
    print(f"  without media  {len(unhosted)}"
          + ("  <-- these cannot publish anywhere" if unhosted else "  (all hosted)"))
    fb = [s for s in queue.get("slots", [])
          if s.get("platform") == "facebook" and s.get("status") == "armed"]
    print(f"  FB slots Meta refused to hold: {len(fb)} (the hosted runner posts these too)")
    for name, state in task_states().items():
        print(f"  task           {name}: {state}")
    print(f"  runner.lock    {'HELD (a run is in flight)' if lock_is_fresh() else 'clear'}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--go", action="store_true")
    mode.add_argument("--rollback", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help="replace an existing scheduler-state branch")
    args = ap.parse_args()

    if not QUEUE.is_file():
        sys.exit(f"no queue at {QUEUE}")

    if args.check:
        print("CHECK -- nothing will be changed\n")
        report(load_queue())
        url = repo_url()
        print(f"  remote         {url}")
        print(f"  {STATE_BRANCH:<14} {'exists' if branch_exists(url) else 'not created yet'}")
        return 0

    if args.rollback:
        url = repo_url()
        print("Taking publishing back to this laptop.")
        remote_queue = pull_state(url)
        remote_queue["publisher"] = socket.gethostname()
        save_queue(remote_queue)
        print(f"  queue pulled down from {STATE_BRANCH} and stamped "
              f"{socket.gethostname()}")
        set_tasks(True)
        for name, state in task_states().items():
            print(f"  task {name}: {state}")
        print("\nDisable the workflow too, or both will publish:")
        print("  gh workflow disable instagram-publisher.yml")
        return 0

    # --go
    if lock_is_fresh():
        sys.exit("the local runner is mid-publish (runner.lock is fresh). "
                 "Wait for it to finish, then re-run.")
    queue = load_queue()
    due = pending(queue)
    if not due:
        print("warning: no armed Instagram slots -- handing over an empty queue")

    url = repo_url()
    print("1/3  stamping the queue")
    queue["publisher"] = REMOTE_ID
    save_queue(queue)
    print(f"     publisher = {REMOTE_ID}; the local runner now stands down on its own")

    print(f"2/3  pushing the queue to {STATE_BRANCH}")
    push_state(queue, url, force=args.force)
    print(f"     {len(due)} armed Instagram slot(s) are now hosted state")

    print("3/3  disabling the local scheduled tasks")
    set_tasks(False)
    for name, state in task_states().items():
        print(f"     {name}: {state}")

    print("\nHanded over. Remaining, and neither can be done from here:")
    print("  - the workflow must be on the DEFAULT branch before cron fires")
    print("  - gh secret set META_PUBLISH_TOKEN   (the runner has no token until then)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
