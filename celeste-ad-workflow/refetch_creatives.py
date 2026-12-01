"""Re-read the 100 ads with degrees_of_freedom_spec included.

The first audit omitted that field, so the build fell back to a guessed value
using standard_enhancements - which Meta has deprecated (100/3858504). Carry
over what the working ads actually use instead of inventing a shape.
"""
import io, json, time
from pathlib import Path
import requests

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
env = {}
for l in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    l = l.strip()
    if l and not l.startswith("#") and "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
T = env["META_ACCESS_TOKEN"]
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION','v21.0')}"
ST = json.dumps(["ACTIVE","PAUSED","ADSET_PAUSED","CAMPAIGN_PAUSED",
                 "PENDING_REVIEW","WITH_ISSUES","DISAPPROVED","PREAPPROVED"])

def sa(x): return str(x).encode("ascii", "replace").decode("ascii")

def get(path, params=None, url=None):
    last = None
    for a in range(10):
        p = dict(params or {}); p["access_token"] = T
        j = requests.get(url or f"{B}/{path}", params=p, timeout=300).json()
        if "error" not in j: return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(30 * (a + 1)); continue
        break
    raise RuntimeError("GET " + str(url or path) + ": " + json.dumps(last)[:260])

def get_all(path, params):
    out, url, pr = [], None, dict(params)
    while True:
        j = get(path, pr, url=url)
        out += j.get("data", [])
        url = (j.get("paging") or {}).get("next")
        if not url: return out
        pr = None

plan = json.load(io.open("the10.json", encoding="utf-8"))
F = ("name,status,effective_status,adset_id,creative{id,name,"
     "object_story_spec,asset_feed_spec,url_tags,object_type,"
     "degrees_of_freedom_spec,contextual_multi_ads,authorization_category,"
     "instagram_user_id}")
allads = []
for r in plan:
    allads += get_all(f"{r['id']}/ads", {"fields": F, "limit": 50,
                                         "effective_status": ST})
json.dump(allads, io.open("the10_ads.json", "w", encoding="utf-8"), indent=1)
print(f"re-read {len(allads)} ads")

cre = {}
for a in allads:
    c = a.get("creative") or {}
    if c.get("id"): cre[c["id"]] = c
print(f"{len(cre)} distinct creatives\n")

shapes = {}
for cid, c in cre.items():
    d = c.get("degrees_of_freedom_spec")
    k = json.dumps(d, sort_keys=True) if d else "(absent)"
    shapes.setdefault(k, []).append(cid)
print("degrees_of_freedom_spec shapes in use:")
for k, v in sorted(shapes.items(), key=lambda x: -len(x[1])):
    has_afs = sum(1 for cid in v if cre[cid].get("asset_feed_spec"))
    print(f"  x{len(v):<3} ({has_afs} with asset_feed_spec)  {sa(k)[:150]}")

ig = {c.get("instagram_user_id") for c in cre.values()}
print(f"\ninstagram_user_id values: {ig}")
cma = sum(1 for c in cre.values() if c.get("contextual_multi_ads"))
print(f"creatives with contextual_multi_ads: {cma}")
