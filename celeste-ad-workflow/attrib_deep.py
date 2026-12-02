"""Is #1271 hiding in a different attribution window, a different action type,
or did its Purchase event never reach the pixel at all?
"""
import json, time
from pathlib import Path
import requests

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
env = {}
for l in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    l = l.strip()
    if l and not l.startswith("#") and "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
T = env["META_ACCESS_TOKEN"]
ACCT = "act_" + env["META_AD_ACCOUNT_ID"].replace("act_", "")
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION','v21.0')}"
PIXEL = "1422010409258940"
ADSET = None  # resolved below

def sa(x): return str(x).encode("ascii","replace").decode("ascii")
def get(path, params=None):
    last=None
    for a in range(8):
        p=dict(params or {}); p["access_token"]=T
        j=requests.get(f"{B}/{path}",params=p,timeout=240).json()
        if "error" not in j: return j
        last=j
        if j["error"].get("code") in (17,80004,4,1,2): time.sleep(25*(a+1)); continue
        return j
    return last or {}

print("1. ALL PURCHASE-ISH ACTION TYPES, ACCOUNT, TODAY")
d = get(f"{ACCT}/insights", {"date_preset":"today","level":"account",
        "fields":"spend,actions,action_values",
        "action_attribution_windows": json.dumps(
            ["1d_click","7d_click","28d_click","1d_view","7d_view"])})
r = (d.get("data") or [{}])[0]
for a in (r.get("actions") or []):
    if "purchase" in a.get("action_type","").lower() or "checkout" in a.get("action_type","").lower():
        extra = {k:v for k,v in a.items() if k not in ("action_type","value")}
        print(f"  {a['action_type']:<46} value={a.get('value')}  {json.dumps(extra)}")

print("\n2. THE AD SET THAT SHOULD HAVE IT, ALL WINDOWS")
sets = get(f"120251059785370073/adsets", {"fields":"name","limit":100}).get("data",[])
for s in sets:
    if s.get("name","").strip() == "Athleisure + Streetwear - v3LP @catshrank (3)":
        ADSET = s["id"]
print(f"  ad set id: {ADSET}")
if ADSET:
    d = get(f"{ADSET}/insights", {"date_preset":"today",
            "fields":"spend,impressions,clicks,inline_link_clicks,actions,action_values",
            "action_attribution_windows": json.dumps(
                ["1d_click","7d_click","28d_click","1d_view","7d_view"])})
    r = (d.get("data") or [{}])[0]
    print(f"  spend ${float(r.get('spend') or 0):.2f}  imp {r.get('impressions')}  "
          f"clicks {r.get('clicks')}  link clicks {r.get('inline_link_clicks')}")
    found = False
    for a in (r.get("actions") or []):
        if "purchase" in a.get("action_type","").lower():
            found = True
            print(f"    {a['action_type']}: {json.dumps(a)}")
    if not found:
        print("    NO purchase action on this ad set in ANY window")
    print("  all action types present on this ad set today:")
    for a in (r.get("actions") or []):
        print(f"    {a.get('action_type'):<48} {a.get('value')}")

print("\n3. PIXEL - WAS A PURCHASE EVENT RECEIVED AT ALL?")
p = get(PIXEL, {"fields":"name,last_fired_time,is_unavailable,"
                         "automatic_matching_fields,enable_automatic_matching,"
                         "data_use_setting,first_party_cookie_status"})
print("  " + sa(json.dumps(p))[:420])

st = get(f"{PIXEL}/stats", {"aggregation":"event","start_time":"2026-12-01"})
if "error" in st:
    print("  /stats: " + sa(json.dumps(st.get("error",{}).get("message")))[:160])
else:
    for row in (st.get("data") or [])[:14]:
        print("  " + sa(json.dumps(row))[:200])
