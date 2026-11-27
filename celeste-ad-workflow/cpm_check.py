"""Sanity-check the lifetime numbers before acting on them. $317 on 1,433
impressions is a $222 CPM, which is far enough from this account's known ~$63
that it has to be verified rather than assumed.
"""
import io
import json
import time
from pathlib import Path

import requests

HERE = Path(__file__).parent
ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
T = env["META_ACCESS_TOKEN"]
ACCT = "act_" + env["META_AD_ACCOUNT_ID"].replace("act_", "")
B = f"https://graph.facebook.com/{env.get('GRAPH_VERSION', 'v21.0')}"


def get(path, params=None):
    last = None
    for a in range(8):
        p = dict(params or {})
        p["access_token"] = T
        j = requests.get(f"{B}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(25 * (a + 1))
            continue
        break
    raise RuntimeError("GET " + path + ": " + json.dumps(last)[:260])


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


audit = json.load(io.open(HERE / "kill_audit.json", encoding="utf-8"))
top = sorted(audit, key=lambda x: -x["life"]["spend"])[:3]

print("ACCOUNT, LIFETIME")
d = get(f"{ACCT}/insights",
        {"date_preset": "maximum", "level": "account",
         "fields": "spend,impressions,reach,frequency,cpm,cpc,ctr,clicks"})
for r in d.get("data", []):
    print(f"  spend ${float(r['spend']):,.2f}  imp {int(r['impressions']):,}  "
          f"reach {int(r.get('reach') or 0):,}  CPM ${float(r.get('cpm') or 0):.2f}"
          f"  CPC ${float(r.get('cpc') or 0):.2f}  CTR {float(r.get('ctr') or 0):.2f}%")

print("\nTOP 3 LIVE AD SETS, per-object read (independent of the bulk call)")
for t in top:
    d = get(f"{t['id']}/insights",
            {"date_preset": "maximum",
             "fields": "spend,impressions,reach,frequency,cpm,cpc,ctr,clicks,"
                       "inline_link_clicks"})
    for r in d.get("data", []):
        print(f"  {sa(t['name'])[:46]:<48} ${float(r['spend']):>8.2f} "
              f"imp {int(r['impressions']):>6,} reach {int(r.get('reach') or 0):>6,} "
              f"freq {float(r.get('frequency') or 0):.2f} "
              f"CPM ${float(r.get('cpm') or 0):>7.2f}")
