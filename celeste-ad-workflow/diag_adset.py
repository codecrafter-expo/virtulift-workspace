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
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION','v21.0')}"

def sa(x): return str(x).encode("ascii", "replace").decode("ascii")

def get(path, params=None):
    for a in range(6):
        p = dict(params or {}); p["access_token"] = T
        j = requests.get(f"{B}/{path}", params=p, timeout=120).json()
        if "error" not in j: return j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(20 * (a + 1)); continue
        return j
    return {}

F = ("name,status,effective_status,campaign_id,daily_budget,lifetime_budget,"
     "start_time,end_time,optimization_goal,billing_event,bid_strategy,"
     "bid_amount,destination_type,promoted_object,attribution_spec,"
     "targeting,pacing_type,is_dynamic_creative,multi_optimization_goal_weight,"
     "optimization_sub_event,use_new_app_click,learning_stage_info")

print("ORPHAN AD SET created by the failed run")
o = get("120251061455220073", {"fields": F})
if "error" in o:
    print("  " + sa(json.dumps(o))[:200])
else:
    for k in ("name", "status", "campaign_id", "daily_budget", "start_time",
              "end_time", "optimization_goal", "billing_event", "bid_strategy",
              "destination_type"):
        print(f"  {k:<20} {sa(o.get(k))}")
    print(f"  promoted_object      {sa(json.dumps(o.get('promoted_object')))}")

print("\nSOURCE AD SET (Fabletics - v3LP @catshrank (3))")
s = get("120250385505530073", {"fields": F})
for k in ("name", "status", "daily_budget", "start_time", "end_time",
          "optimization_goal", "billing_event", "bid_strategy", "bid_amount",
          "destination_type", "pacing_type", "is_dynamic_creative"):
    print(f"  {k:<20} {sa(s.get(k))}")
print(f"  promoted_object      {sa(json.dumps(s.get('promoted_object')))}")
print(f"  attribution_spec     {sa(json.dumps(s.get('attribution_spec')))}")
tg = s.get("targeting") or {}
print(f"  targeting keys       {sorted(tg.keys())}")

print("\nWHAT IS IN THE NEW CAMPAIGN RIGHT NOW")
d = get("120251059785370073/adsets",
        {"fields": "name,status,daily_budget,start_time", "limit": 100,
         "effective_status": json.dumps(["ACTIVE","PAUSED","CAMPAIGN_PAUSED",
                                         "IN_PROCESS","WITH_ISSUES"])})
rows = d.get("data", [])
print(f"  {len(rows)} ad set(s)")
for r in rows:
    print(f"    {r['id']}  ${int(r.get('daily_budget') or 0)/100:>7.2f}  "
          f"{r.get('status'):<7} start {sa(r.get('start_time'))}  "
          f"{sa(r.get('name'))[:46]}")
