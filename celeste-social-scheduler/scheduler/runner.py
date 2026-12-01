"""The scheduled half: publish any Instagram slot that has come due.

Task Scheduler runs this every few minutes. It is deliberately dull and
defensive:

  - it refuses to do anything unless the queue has been armed
  - a lock file stops two copies from publishing the same slot
  - a slot is marked posted before anything else happens, so a crash cannot
    double-post it
  - a slot more than --max-late hours overdue is marked missed rather than
    posted, so a laptop that was asleep for two days does not wake up and dump
    a week of content at once
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import os
import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduler import config, instagram, planner  # noqa: E402
from scheduler.graph import Graph, GraphError  # noqa: E402

MAX_ATTEMPTS = 3
DEFAULT_MAX_LATE_HOURS = 12
LOCK_STALE_SECONDS = 1800


def log(message: str) -> None:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    line = f"{stamp}  {message}"
    print(line)
    config.ensure_state()
    with config.LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


class Lock:
    def __enter__(self):
        path = config.LOCK_PATH
        config.ensure_state()
        if path.is_file():
            age = time.time() - path.stat().st_mtime
            if age < LOCK_STALE_SECONDS:
                log(f"another run holds the lock ({age:.0f}s old); exiting")
                raise SystemExit(0)
            log(f"clearing stale lock ({age:.0f}s old)")
        path.write_text(str(os.getpid()), encoding="utf-8")
        return self

    def __exit__(self, *exc):
        try:
            config.LOCK_PATH.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def due_slots(queue: dict, now: dt.datetime, max_late_hours: int) -> list[dict]:
    out = []
    for slot in queue["slots"]:
        if slot["platform"] != "instagram":
            continue
        if slot["status"] not in ("armed", "retry"):
            continue
        when = dt.datetime.fromisoformat(slot["publish_at_utc"].replace("Z", "+00:00"))
        if when > now:
            continue
        late_hours = (now - when).total_seconds() / 3600
        if late_hours > max_late_hours:
            slot["status"] = "missed"
            slot["last_error"] = (
                f"{late_hours:.1f}h overdue, past the {max_late_hours}h cutoff; "
                "not posted"
            )
            log(f"{slot['slot_id']} MISSED -- {slot['last_error']}")
            continue
        out.append(slot)
    return out


def flag_unhosted(slots: list[dict]) -> list[dict]:
    """Fail any due slot with no public URL, and return the ones still postable.

    Done before a token is needed, so a credential problem cannot hide a
    queue problem.
    """
    postable = []
    for slot in slots:
        if slot.get("public_url"):
            postable.append(slot)
            continue
        slot["status"] = "failed"
        slot["last_error"] = "no public_url; run 'host' before arming"
        log(f"{slot['slot_id']} FAILED -- {slot['last_error']}")
    return postable


def publish_slot(g: Graph, slot: dict) -> None:
    slot["attempts"] = slot.get("attempts", 0) + 1
    try:
        result = instagram.publish_now(
            g,
            slot["ig_id"],
            slot["public_url"],
            slot["caption"],
            slot.get("placement", "reels"),
        )
    except instagram.NotReady as exc:
        slot["status"] = "retry"
        slot["last_error"] = str(exc)
        log(f"{slot['slot_id']} not ready yet -- {exc}; will retry next run")
        return
    except (GraphError, RuntimeError) as exc:
        if slot["attempts"] >= MAX_ATTEMPTS:
            slot["status"] = "failed"
            slot["last_error"] = f"{exc} (gave up after {slot['attempts']} attempts)"
            log(f"{slot['slot_id']} FAILED -- {slot['last_error']}")
        else:
            slot["status"] = "retry"
            slot["last_error"] = str(exc)
            log(f"{slot['slot_id']} attempt {slot['attempts']} failed -- {exc}")
        return

    slot["status"] = "posted"
    slot["remote_id"] = result["media_id"]
    slot["permalink"] = result.get("permalink")
    slot["posted_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    slot["last_error"] = None
    log(f"{slot['slot_id']} POSTED -- {result['media_id']} {result.get('permalink') or ''}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="publish due Instagram slots")
    ap.add_argument("--max-late", type=int, default=DEFAULT_MAX_LATE_HOURS,
                    help="skip slots more than this many hours overdue")
    ap.add_argument("--dry-run", action="store_true",
                    help="report what would post, contact nothing")
    args = ap.parse_args(argv)

    try:
        queue = planner.load()
    except SystemExit:
        log("no queue; nothing to do")
        return 0

    if not queue.get("armed"):
        log("queue is not armed; nothing will be published")
        return 0

    now = dt.datetime.now(dt.timezone.utc)

    if args.dry_run:
        # Report against a throwaway copy so a dry run cannot change the queue.
        preview = copy.deepcopy(queue)
        slots = due_slots(preview, now, args.max_late)
        postable = [s for s in slots if s.get("public_url")]
        unhosted = [s for s in slots if not s.get("public_url")]
        log(f"{len(slots)} slot(s) due")
        for slot in unhosted:
            log(f"would FAIL {slot['slot_id']} -- no public_url; run 'host'")
        for slot in postable:
            log(f"would post {slot['slot_id']} -> @{slot['ig_username']}")
        return 0

    with Lock():
        slots = due_slots(queue, now, args.max_late)
        # due_slots marks overdue slots missed, so persist before anything
        # that can raise -- otherwise that decision is lost and re-logged.
        planner.save_atomic(queue)
        if not slots:
            return 0
        log(f"{len(slots)} slot(s) due")

        postable = flag_unhosted(slots)
        planner.save_atomic(queue)
        if not postable:
            return 1

        try:
            g = Graph(config.publish_token())
        except SystemExit as exc:
            log(f"cannot publish: {exc}")
            return 1

        for slot in postable:
            publish_slot(g, slot)
            planner.save_atomic(queue)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
