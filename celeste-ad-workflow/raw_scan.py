"""Raw scan of the ENTIRE creative JSON - every field, not a chosen subset.
The field-based scan can only find what it thinks to look at."""
import io, json, re, time, unicodedata
from collections import Counter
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
CAMP = "120251059785370073"
ST = json.dumps(["ACTIVE","PAUSED","ADSET_PAUSED","CAMPAIGN_PAUSED",
                 "PENDING_REVIEW","WITH_ISSUES","DISAPPROVED","PREAPPROVED"])

def sa(x): return str(x).encode("ascii","replace").decode("ascii")

def fold(s):
    """Unicode decimal digits -> ASCII. Ten creatives write the price in
    MATHEMATICAL BOLD digits; without this a price scan simply cannot see
    them, which is how $49.95 survived the first cleaner."""
    return "".join(str(unicodedata.digit(ch))
                   if unicodedata.category(ch) == "Nd" and not ch.isascii()
                   else ch for ch in s)

def get(path, params=None, url=None):
    last=None
    for a in range(10):
        p=dict(params or {}); p["access_token"]=T
        j=requests.get(url or f"{B}/{path}",params=p,timeout=300).json()
        if "error" not in j: return j
        last=j
        if j["error"].get("code") in (17,80004,4,1,2):
            time.sleep(30*(a+1)); continue
        break
    raise RuntimeError("GET "+str(url or path)+": "+json.dumps(last)[:260])

def get_all(path, params):
    out,url,pr=[],None,dict(params)
    while True:
        j=get(path,pr,url=url); out+=j.get("data",[])
        url=(j.get("paging") or {}).get("next")
        if not url: return out
        pr=None

ads = get_all(f"{CAMP}/ads",
              {"fields":"name,creative{id,name,object_story_spec,"
                        "asset_feed_spec,url_tags}","limit":50,
               "effective_status":ST})
cre={}
for a in ads:
    c=a.get("creative") or {}
    if c.get("id"): cre[c["id"]]=c
print(f"{len(cre)} creatives, scanning full JSON of each\n")

BUYGET = re.compile(r"buy[^.!?\n]{0,18}?get[^.!?\n]{0,18}?free", re.I)
MONEY  = re.compile(r"\$\s?[\d?]{1,4}(?:[.,][\d?]{1,2})?")
bg, mn = Counter(), Counter()
for cid,c in cre.items():
    blob = fold(json.dumps(c, ensure_ascii=False))
    for m in BUYGET.findall(blob):
        bg[" ".join(m.split()).lower()] += 1
    for m in MONEY.findall(blob):
        mn[m.replace(" ","")] += 1

print("EVERY buy..get..free CONSTRUCTION (raw JSON, any field)")
for k,v in bg.most_common():
    print(f"  x{v:<4} {sa(k)}")
print("\nEVERY MONEY TOKEN (raw JSON, any field)")
for k,v in mn.most_common():
    print(f"  x{v:<4} {sa(k)}")
