"""Distinct ad copy across the 10 ad sets, with how many ads carry each string.
Deduplicated so the real offer language is visible instead of 90 near-copies.
"""
import io
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
ads = json.load(io.open(HERE / "the10_ads.json", encoding="utf-8"))


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def texts(c):
    out = []
    oss = c.get("object_story_spec") or {}
    for blk in ("video_data", "link_data", "photo_data"):
        b = oss.get(blk)
        if not isinstance(b, dict):
            continue
        for k in ("message", "name", "title", "description", "caption",
                  "link_description"):
            if b.get(k):
                out.append((k, b[k]))
        for ch in (b.get("child_attachments") or []):
            for k in ("name", "description"):
                if ch.get(k):
                    out.append(("child." + k, ch[k]))
    afs = c.get("asset_feed_spec") or {}
    for key in ("bodies", "titles", "descriptions"):
        for it in (afs.get(key) or []):
            if isinstance(it, dict) and it.get("text"):
                out.append(("afs." + key, it["text"]))
    return out


buckets = {}
for a in ads:
    c = a.get("creative") or {}
    for k, v in texts(c):
        field = "body" if k in ("message", "afs.bodies") else \
                "headline" if k in ("name", "title", "afs.titles",
                                    "child.name") else "description"
        buckets.setdefault(field, Counter())[v.strip()] += 1

# offer language that is NOT the current v10 ladder
STALE = re.compile(
    r"(buy\s*2\s*get\s*1|b2g1|buy\s*3\s*get\s*1|b3g1|"
    r"\$69|\$59|\$49(?!\.)|\$39|50%\s*off|60%\s*off|70%\s*off|"
    r"buy\s*one\s*get\s*one(?!\s*free\s*for\s*\$64)|"
    r"2\s*for\s*\$|3\s*for\s*\$|CELESTE15|WELCOME15|CELESTE5)", re.I)
CURRENT = re.compile(r"(64\.95|99(\.95)?|129\.95|buy\s*1\s*get\s*1|"
                     r"buy\s*2\s*get\s*2|buy\s*3\s*get\s*3)", re.I)

for field in ("body", "headline", "description"):
    cnt = buckets.get(field) or Counter()
    print("=" * 94)
    print(f"{field.upper()}  -  {len(cnt)} distinct, {sum(cnt.values())} uses")
    print("=" * 94)
    for txt, n in cnt.most_common():
        stale = STALE.findall(txt)
        cur = CURRENT.findall(txt)
        tag = ""
        if stale:
            tag = "  [STALE OFFER]"
        elif cur:
            tag = "  [current-ladder language]"
        one = " ".join(txt.split())
        print(f"\n  x{n:<3}{tag}")
        print(f"      {sa(one)[:400]}")
