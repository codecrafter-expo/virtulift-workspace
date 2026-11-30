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

STATUS = {1: "ACTIVE", 2: "DISABLED", 3: "UNSETTLED", 7: "PENDING_RISK_REVIEW",
          8: "PENDING_SETTLEMENT", 9: "IN_GRACE_PERIOD", 100: "PENDING_CLOSURE",
          101: "CLOSED", 201: "ANY_ACTIVE", 202: "ANY_CLOSED"}

a = get(ACCT, {"fields": "name,account_status,disable_reason,balance,"
                         "amount_spent,spend_cap,currency,funding_source,"
                         "funding_source_details,is_prepay_account,"
                         "business{id,name}"})
if "error" in a:
    print("account read failed:", json.dumps(a)[:300])
else:
    st = a.get("account_status")
    print(f"account        : {sa(a.get('name'))}")
    print(f"account_status : {st}  = {STATUS.get(st, '?')}")
    print(f"disable_reason : {a.get('disable_reason')}")
    print(f"balance        : ${int(a.get('balance') or 0)/100:,.2f}")
    print(f"amount_spent   : ${int(a.get('amount_spent') or 0)/100:,.2f}")
    print(f"spend_cap      : {a.get('spend_cap')}")
    print(f"is_prepay      : {a.get('is_prepay_account')}")
    print(f"funding source : {a.get('funding_source')}")
    fsd = a.get("funding_source_details") or {}
    print(f"funding details: {sa(json.dumps(fsd))[:200]}")
    pass

print("\nORPHAN CAMPAIGN FROM THE FAILED RUN")
c = get("120251059785370073", {"fields": "name,status,effective_status,"
                                         "created_time,objective"})
print("  " + sa(json.dumps(c))[:300])

print("\nCAN WE STILL READ? (proves it is a WRITE block, not auth)")
d = get(f"{ACCT}/campaigns", {"fields": "name", "limit": 3})
print(f"  campaigns readable: {len(d.get('data', []))}")
