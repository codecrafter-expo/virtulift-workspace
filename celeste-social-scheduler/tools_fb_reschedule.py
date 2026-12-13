"""Hand Facebook slots back to Meta to hold, once it will take them again.

Native scheduling is the route worth having: Meta holds the post and nothing
on this machine has to be awake at 2am. A page spam block (code 368, subcode
1390008) takes that away for as long as it lasts, and on 2026-12-12 it refused
25 video slots during arming.

Those slots are left 'armed' so the runner publishes them itself at their slot
time -- they go out either way. This converts them back to natively scheduled
whenever Meta is willing, which is strictly better, and can be re-run as often
as you like until it reports none left.

The one rule it will not break: STOP on the first 368. The block is Facebook
saying this page is posting too often, and the way a page turns a few hours of
restriction into a few days is by being hammered through it. One refusal ends
the run.

    python tools_fb_reschedule.py            # convert what Meta will take
    python tools_fb_reschedule.py --dry-run  # just say what it would try
"""
import sys
import os
import json
import time
import datetime as dt

LIVE = r"C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live"
os.chdir(LIVE)
sys.path.insert(0, LIVE)

from scheduler import config, graph, facebook        # noqa: E402
from scheduler.graph import GraphError               # noqa: E402

DRY = "--dry-run" in sys.argv
PACE = 20          # seconds between calls; a video upload is not a cheap call
SPAM_BLOCK = 368
TRANSIENT = {4, 17, 32, 341, 613}
MAX_TRANSIENT = 6


def take_lock():
    for _ in range(120):
        try:
            fd = os.open(str(config.LOCK_PATH), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            time.sleep(5)
    return False


def drop_lock():
    try:
        os.unlink(str(config.LOCK_PATH))
    except OSError:
        pass


def load():
    return json.load(open("state/queue.json", encoding="utf-8"))


def save(q):
    json.dump(q, open("state/queue.json", "w", encoding="utf-8"), indent=1)


def wants_meta_to_hold(slot, now):
    """A Facebook slot that is not scheduled with Meta and still could be."""
    if slot.get("platform") != "facebook":
        return False
    if slot.get("status") not in ("armed", "retry", "failed"):
        return False
    if slot.get("remote_id"):
        return False
    when = dt.datetime.fromisoformat(slot["publish_at_utc"].replace("Z", "+00:00"))
    # Nothing can be scheduled into the past, and a slot already due belongs
    # to the runner, not here.
    return when > now + dt.timedelta(minutes=20)


def main():
    now = dt.datetime.now(dt.timezone.utc)
    todo = [s["slot_id"] for s in load()["slots"] if wants_meta_to_hold(s, now)]
    print(f"Facebook slots Meta is not holding: {len(todo)}")
    if not todo:
        print("Nothing to convert.")
        return 0
    if DRY:
        q = {s["slot_id"]: s for s in load()["slots"]}
        for sid in todo:
            s = q[sid]
            print(f"  would schedule {sid}  {s['publish_at_local']}  "
                  f"{s.get('asset_kind')}  status={s['status']}")
        return 0

    g = graph.Graph(config.get("META_PUBLISH_TOKEN") or config.get("META_ACCESS_TOKEN"))
    done = transient = 0
    blocked = False

    for n, sid in enumerate(todo, 1):
        if not take_lock():
            print("could not take the lock; stopping")
            break
        try:
            q = load()
            by = {s["slot_id"]: s for s in q["slots"]}
            s = by[sid]
            if not wants_meta_to_hold(s, dt.datetime.now(dt.timezone.utc)):
                continue
            token = g.get(s["page_id"], {"fields": "access_token"})["access_token"]
            try:
                rid = facebook.schedule(g, s, token)
                s["remote_id"] = rid
                s["status"] = "scheduled"
                s["last_error"] = None
                done += 1
                print(f"  [{n}/{len(todo)}] {sid} scheduled {rid}", flush=True)
            except GraphError as exc:
                code = getattr(exc, "code", None)
                s["last_error"] = str(exc)
                if code == SPAM_BLOCK:
                    blocked = True
                    print(f"  [{n}/{len(todo)}] {sid} refused -- the page block is "
                          "still on. Stopping; the slots stay armed and the "
                          "runner will publish them.", flush=True)
                elif code in TRANSIENT or getattr(exc, "is_transient", False):
                    transient += 1
                    print(f"  [{n}/{len(todo)}] {sid} throttled ({transient})",
                          flush=True)
                else:
                    print(f"  [{n}/{len(todo)}] {sid} refused -- {exc}", flush=True)
            except Exception as exc:                      # noqa: BLE001
                s["last_error"] = str(exc)[:300]
                transient += 1
                print(f"  [{n}/{len(todo)}] {sid} error -- {exc}", flush=True)
            save(q)
        finally:
            drop_lock()
        if blocked or transient >= MAX_TRANSIENT:
            if transient >= MAX_TRANSIENT and not blocked:
                print("too many throttles in a row; stopping. Re-run later.")
            break
        time.sleep(PACE)

    left = [s["slot_id"] for s in load()["slots"]
            if wants_meta_to_hold(s, dt.datetime.now(dt.timezone.utc))]
    print()
    print(f"converted to a native Meta schedule: {done}")
    print(f"still armed for the runner to publish: {len(left)}")
    if left:
        print("Re-run this later to hand more of them back to Meta.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
