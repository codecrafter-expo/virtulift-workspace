"""Append 16 days of image slots to the live queue.

Facebook takes all 432 -- its photo endpoint accepts any aspect ratio.
Instagram takes only the 149 whose ratio falls between 4:5 and 1.91:1; the
other 283 are 9:16 story creatives and the feed refuses them outright, so
they go out on Facebook alone rather than being padded with bars.

Images need no hosting. Unlike an ad VIDEO's source url, which is signed and
expires within hours, an ad image's permalink_url carries no oh=/oe= token --
checked across the whole set -- so Meta can still fetch it two weeks from now.
"""
import sys, os, json, time, datetime as dt
LIVE = r"C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live"
os.chdir(LIVE); sys.path.insert(0, LIVE); sys.path.insert(0, sys.argv[1])
from scheduler import config
from captions150a import A
from captions150b import B
from captions70 import BODIES as C

EST = dt.timezone(dt.timedelta(hours=-5))
POOL = C + A + B
CTA = config.bio_cta(); PID = config.product_tag_id()
TAGS = "#celestelamour #ultrasculpt #leggings"
TAIL = {"instagram": "The leggings are tagged in this post: tap the tag to shop them.",
        "facebook":  "Shop them at the link in the first comment."}

S = sys.argv[1]
allimg = json.load(open(S + "/images432.json", encoding="utf-8"))
igok = {i["hash"] for i in json.load(open(S + "/images_ig_ok.json", encoding="utf-8"))}
print(f"images: {len(allimg)}  instagram-eligible: {len(igok)}")

DAYS = [dt.date(2026, 12, 12) + dt.timedelta(days=k) for k in range(16)]
now = dt.datetime.now(EST)

def times(day, n, first=None):
    s = first or dt.datetime(day.year, day.month, day.day, 0, 0, tzinfo=EST)
    e = dt.datetime(day.year, day.month, day.day, 23, 59, tzinfo=EST)
    if n == 1: return [s]
    return [s + dt.timedelta(seconds=(e - s).total_seconds() * k / (n - 1)) for k in range(n)]

fb_list = list(allimg)
ig_list = [i for i in allimg if i["hash"] in igok]
def chunk(lst, days):
    per, extra = divmod(len(lst), days)
    out, i = [], 0
    for d in range(days):
        n = per + (1 if d < extra else 0)
        out.append(lst[i:i + n]); i += n
    return out
fb_days = chunk(fb_list, 16)
ig_days = chunk(ig_list, 16)
print("facebook per day:", [len(x) for x in fb_days])
print("instagram per day:", [len(x) for x in ig_days])

# today starts 20 minutes out: Facebook refuses a schedule under ~10 minutes
start_today = (now + dt.timedelta(minutes=20)).replace(second=0, microsecond=0)

lock = config.LOCK_PATH
for _ in range(60):
    try:
        fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode()); os.close(fd); break
    except FileExistsError:
        time.sleep(5)
else:
    raise SystemExit("could not take the runner lock")
try:
    q = json.load(open("state/queue.json", encoding="utf-8"))
    acct = q["slots"][0]
    base = max(int(s["slot_id"].split("-")[0]) for s in q["slots"])
    n = 0
    for d_i, day in enumerate(DAYS):
        first = start_today if d_i == 0 else None
        for plat, buckets in (("facebook", fb_days), ("instagram", ig_days)):
            bucket = buckets[d_i]
            if not bucket: continue
            # offset Instagram by a few minutes so the two platforms do not
            # fire at the same instant and compete for the same request budget
            off = dt.timedelta(minutes=7 if plat == "instagram" else 0)
            for img, t in zip(bucket, times(day, len(bucket), first)):
                n += 1
                num = base + n
                body = POOL[(num - 1) % len(POOL)]
                q["slots"].append({
                    "slot_id": f"{num:03d}-{'ig' if plat=='instagram' else 'fb'}",
                    "video": None, "video_name": img.get("name"),
                    "asset_kind": "image", "asset_id": img["hash"],
                    "asset_title": img.get("name"), "asset_created": img.get("created_time"),
                    "asset_length": None,
                    "platform": plat, "placement": "feed",
                    "caption": f"{body}\n\n{TAIL[plat]}\n\n{TAGS}\n\n{CTA}",
                    "comment": config.comment_text(plat),
                    "comment_id": None, "comment_status": "pending",
                    "page_id": acct["page_id"], "page_name": acct["page_name"],
                    "ig_id": acct["ig_id"], "ig_username": acct["ig_username"],
                    "publish_at_utc": (t + off).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "publish_at_local": (t + off).strftime("%Y-%m-%d %H:%M EST"),
                    "public_url": img.get("permalink_url") or img.get("url"),
                    "status": "pending", "remote_id": None, "attempts": 0,
                    "last_error": None, "logo_status": "cleared",
                    "logo_cleared_by": acct["logo_cleared_by"],
                    "product_ids_intended": [PID], "warnings": [],
                })
    json.dump(q, open("state/queue.json", "w", encoding="utf-8"), indent=1)
    print(f"appended {n} image slots; queue now {len(q['slots'])} slots")
finally:
    try: os.unlink(str(lock))
    except OSError: pass
