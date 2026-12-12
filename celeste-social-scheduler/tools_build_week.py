"""Append the Monday-to-Friday slots to the live queue.

Two things make this different from building a queue from scratch. The queue
is LIVE -- the 5-minute task reads and rewrites it while this runs -- so the
merge takes the runner's own lock first and holds it for the whole read,
modify, write. And it only ever appends: an existing slot is never touched, so
a bug here cannot disturb the weekend's posts.
"""
import sys, os, json, time, datetime as dt
LIVE = r"C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live"
os.chdir(LIVE); sys.path.insert(0, LIVE)
sys.path.insert(0, sys.argv[1])
from scheduler import config
from captions150a import A
from captions150b import B

EST = dt.timezone(dt.timedelta(hours=-5))
BODIES = A + B
CTA = config.bio_cta(); PID = config.product_tag_id()
TAGS = "#celestelamour #ultrasculpt #leggings"
TAIL = {"instagram": "The leggings are tagged in this post: tap the tag to shop them.",
        "facebook":  "Shop them at the link in the first comment."}

media = json.load(open(os.path.join(sys.argv[1], "adlib_media2.json"), encoding="utf-8"))["mapping"]
ready = [(a, v) for a, v in media.items() if v.get("public_url") and v.get("fixed")]
print(f"assets with a hosted URL: {len(ready)}")

DAYS = [dt.date(2026, 12, d) for d in (14, 15, 16, 17, 18)]
per = len(ready) // len(DAYS)
extra = len(ready) - per * len(DAYS)
print(f"per day: {per}" + (f" (+{extra} spread over the first days)" if extra else ""))

def spread(day, n):
    s = dt.datetime(day.year, day.month, day.day, 0, 0, tzinfo=EST)
    e = dt.datetime(day.year, day.month, day.day, 23, 59, tzinfo=EST)
    return [s + dt.timedelta(seconds=(e - s).total_seconds() * k / (n - 1)) for k in range(n)]

plan, i = [], 0
for d_i, day in enumerate(DAYS):
    n = per + (1 if d_i < extra else 0)
    for t in spread(day, n):
        plan.append((ready[i][0], ready[i][1], t)); i += 1
print(f"planned: {len(plan)} videos across {len(DAYS)} days")

# hold the runner's lock for the whole read-modify-write
lock = config.LOCK_PATH
for attempt in range(60):
    try:
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode()); os.close(fd); break
    except FileExistsError:
        time.sleep(5)
else:
    raise SystemExit("could not take the runner lock")
try:
    q = json.load(open("state/queue.json", encoding="utf-8"))
    have = {s["asset_id"] for s in q["slots"]}
    acct = q["slots"][0]
    base = max(int(s["slot_id"].split("-")[0]) for s in q["slots"])
    added = 0
    for k, (aid, v, t) in enumerate(plan, 1):
        if aid in have:
            print("  skip, already queued:", aid); continue
        num = base + k
        body = BODIES[(num - 1) % len(BODIES)]
        for plat in ("instagram", "facebook"):
            q["slots"].append({
                "slot_id": f"{num:03d}-{'ig' if plat=='instagram' else 'fb'}",
                "video": v["fixed"],
                "video_name": os.path.basename(v["fixed"]),
                "asset_kind": "video", "asset_id": aid,
                "asset_title": v.get("title"), "asset_created": None,
                "asset_length": v.get("length"),
                "platform": plat,
                "placement": "reels" if plat == "instagram" else "feed",
                "caption": f"{body}\n\n{TAIL[plat]}\n\n{TAGS}\n\n{CTA}",
                "comment": config.comment_text(plat),
                "comment_id": None, "comment_status": "pending",
                "page_id": acct["page_id"], "page_name": acct["page_name"],
                "ig_id": acct["ig_id"], "ig_username": acct["ig_username"],
                "publish_at_utc": t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "publish_at_local": t.strftime("%Y-%m-%d %H:%M EST"),
                "public_url": v["public_url"],
                "status": "pending", "remote_id": None, "attempts": 0,
                "last_error": None, "logo_status": "cleared",
                "logo_cleared_by": acct["logo_cleared_by"],
                "product_ids_intended": [PID], "warnings": [],
            })
        added += 1
    json.dump(q, open("state/queue.json", "w", encoding="utf-8"), indent=1)
    print(f"appended {added} videos ({added*2} slots); queue now {len(q['slots'])} slots")
finally:
    try: os.unlink(str(lock))
    except OSError: pass
