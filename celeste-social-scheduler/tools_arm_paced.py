"""Arm pending slots slowly enough that Meta keeps answering.

The stock `arm` command commits the whole queue in one pass. That is fine for
70 slots and hopeless for 600: Meta's app-level request budget is shared by
everything touching this account, and today it has already refused downloads,
caption edits and reel publishes once the rate climbed. So Facebook slots go
out in small batches with a pause between, a throttle is retried rather than
counted as a failure, and the queue is written after every batch -- stopping
this script half way leaves a consistent queue, not a torn one.

Instagram slots cost no API call here; they are marked armed and the local
runner publishes them at their time.
"""
import sys, os, json, time, datetime as dt
LIVE = r"C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live"
os.chdir(LIVE); sys.path.insert(0, LIVE)
from scheduler import config, graph, facebook
from scheduler.graph import GraphError

KIND = sys.argv[1] if len(sys.argv) > 1 else "all"
BATCH, PAUSE = 12, 75
g = graph.Graph(config.get("META_PUBLISH_TOKEN") or config.get("META_ACCESS_TOKEN"))

def take_lock():
    for _ in range(120):
        try:
            fd = os.open(str(config.LOCK_PATH), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode()); os.close(fd); return True
        except FileExistsError:
            time.sleep(5)
    return False

def drop_lock():
    try: os.unlink(str(config.LOCK_PATH))
    except OSError: pass

def load():
    return json.load(open("state/queue.json", encoding="utf-8"))

def save(q):
    json.dump(q, open("state/queue.json", "w", encoding="utf-8"), indent=1)

q = load()
PT = g.get(q["slots"][0]["page_id"], {"fields": "access_token"})["access_token"]

def want(s):
    if s["status"] != "pending": return False
    if KIND == "image" and s.get("asset_kind") != "image": return False
    if KIND == "video" and s.get("asset_kind") != "video": return False
    return True

# Instagram first: no API cost, so the local runner is ready immediately
if take_lock():
    q = load(); n = 0
    for s in q["slots"]:
        if want(s) and s["platform"] == "instagram":
            s["status"] = "armed"; n += 1
    save(q); drop_lock()
    print(f"instagram armed locally: {n}", flush=True)

todo = [s["slot_id"] for s in load()["slots"] if want(s) and s["platform"] == "facebook"]
print(f"facebook slots to schedule: {len(todo)}", flush=True)
ok = hard = 0
i = 0
while i < len(todo):
    batch = todo[i:i + BATCH]
    if not take_lock():
        print("could not take the lock; stopping"); break
    q = load(); by = {s["slot_id"]: s for s in q["slots"]}
    retry_later = []
    for sid in batch:
        s = by[sid]
        if s["status"] != "pending": continue
        try:
            rid = facebook.schedule(g, s, PT)
            s["remote_id"] = rid; s["status"] = "scheduled"; s["last_error"] = None
            ok += 1
        except GraphError as e:
            if getattr(e, "is_transient", False) or e.code in (4, 17, 32, 341, 613):
                retry_later.append(sid); s["last_error"] = f"{e} [transient]"
            else:
                s["status"] = "failed"; s["last_error"] = str(e); hard += 1
        except Exception as e:
            retry_later.append(sid); s["last_error"] = str(e)[:200]
        time.sleep(1.5)
    save(q); drop_lock()
    if retry_later:
        print(f"  {ok} scheduled, {hard} hard-failed, {len(retry_later)} throttled -- pausing longer",
              flush=True)
        time.sleep(PAUSE * 3)
    else:
        i += BATCH
        print(f"  {ok}/{len(todo)} scheduled, {hard} hard-failed", flush=True)
        time.sleep(PAUSE)
print(f"\nDONE facebook scheduled {ok}, hard failures {hard}", flush=True)
left = [s["slot_id"] for s in load()["slots"] if s["status"] == "pending"]
print(f"still pending: {len(left)}", flush=True)
