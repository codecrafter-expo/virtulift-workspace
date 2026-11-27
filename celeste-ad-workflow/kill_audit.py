"""Read-only. For every LIVE ad set: add-to-carts, CPC, CTR and purchases, on
three windows (today / last 7d / lifetime), so the pause rule is applied to a
defensible window rather than to whichever one happens to be handy.

Both CPC definitions and both CTR definitions are printed, because Meta's UI
shows "CPC (cost per link click)" in some views and "CPC (all)" in others, and
the two differ by 2-4x. A $3.00 / 5% rule means very different things depending
on which one is meant.

action_type aliases (purchase / omni_purchase / offsite_conversion.*) are the
SAME conversion - FIRST match only, never summed.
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


def sa(x):
    return str(x).encode("ascii", "replace").decode("ascii")


def get(path, params=None, url=None):
    last = None
    for a in range(10):
        p = dict(params or {})
        p["access_token"] = T
        j = requests.get(url or f"{B}/{path}", params=p, timeout=300).json()
        if "error" not in j:
            return j
        last = j
        if j["error"].get("code") in (17, 80004, 4, 1, 2):
            time.sleep(30 * (a + 1))
            continue
        break
    raise RuntimeError("GET " + str(url or path) + ": " + json.dumps(last)[:260])


def get_all(path, params):
    out, url, pr = [], None, dict(params)
    while True:
        j = get(path, pr, url=url)
        out += j.get("data", [])
        url = (j.get("paging") or {}).get("next")
        if not url:
            return out
        pr = None


ATC = ("add_to_cart", "omni_add_to_cart",
       "offsite_conversion.fb_pixel_add_to_cart")
PUR = ("purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase")


def first(acts, names):
    m = {}
    for a in (acts or []):
        m.setdefault(a.get("action_type"), float(a.get("value") or 0))
    for n in names:
        if n in m:
            return m[n]
    return 0.0


F = ("adset_id,adset_name,spend,impressions,clicks,ctr,cpc,inline_link_clicks,"
     "inline_link_click_ctr,cost_per_inline_link_click,actions")

sets = get_all(f"{ACCT}/adsets",
               {"fields": "name,status,effective_status,daily_budget,"
                          "created_time,campaign{id,name}", "limit": 500,
                "effective_status": json.dumps(["ACTIVE", "IN_PROCESS",
                                                "WITH_ISSUES"])})
live = {s["id"]: s for s in sets if s.get("status") == "ACTIVE"}
if not live:
    raise SystemExit("ABORT: 0 live ad sets returned - refusing to treat that "
                     "as a fact")

win = {}
for lbl, dp in (("today", "today"), ("d7", "last_7d"), ("life", "maximum")):
    rows = get_all(f"{ACCT}/insights",
                   {"level": "adset", "date_preset": dp, "fields": F,
                    "limit": 500})
    d = {}
    for r in rows:
        acts = r.get("actions")
        d[r["adset_id"]] = {
            "spend": float(r.get("spend") or 0),
            "imp": int(r.get("impressions") or 0),
            "clk": int(r.get("clicks") or 0),
            "ctr": float(r.get("ctr") or 0),
            "cpc": float(r.get("cpc") or 0),
            "lclk": int(r.get("inline_link_clicks") or 0),
            "lctr": float(r.get("inline_link_click_ctr") or 0),
            "lcpc": float(r.get("cost_per_inline_link_click") or 0),
            "atc": first(acts, ATC),
            "pur": first(acts, PUR),
        }
    win[lbl] = d
    print(f"{lbl:<6} {len(rows)} ad sets delivered")

Z = {"spend": 0, "imp": 0, "clk": 0, "ctr": 0, "cpc": 0, "lclk": 0, "lctr": 0,
     "lcpc": 0, "atc": 0, "pur": 0}
out = []
for sid, s in live.items():
    r = {"id": sid, "name": s.get("name"),
         "budget": int(s.get("daily_budget") or 0) / 100,
         "created": (s.get("created_time") or "")[:10],
         "camp": ((s.get("campaign") or {}).get("name") or "")}
    for lbl in ("today", "d7", "life"):
        r[lbl] = win[lbl].get(sid, dict(Z))
    out.append(r)

json.dump(out, io.open(HERE / "kill_audit.json", "w", encoding="utf-8"),
          indent=1)

print("\n" + "=" * 118)
print(f"{len(out)} LIVE AD SETS - LIFETIME")
print("=" * 118)
print(f"{'spend':>9} {'imp':>8} {'clk':>6} {'ctrA':>6} {'ctrL':>6} "
      f"{'cpcA':>7} {'cpcL':>7} {'ATC':>5} {'PUR':>4}  created    name")
for r in sorted(out, key=lambda x: -x["life"]["spend"]):
    L = r["life"]
    print(f"${L['spend']:>8.2f} {L['imp']:>8,} {L['clk']:>6} "
          f"{L['ctr']:>5.2f}% {L['lctr']:>5.2f}% ${L['cpc']:>6.2f} "
          f"${L['lcpc']:>6.2f} {L['atc']:>5.0f} {L['pur']:>4.0f}  "
          f"{r['created']} {sa(r['name'])[:52]}")

tot = sum(r["life"]["spend"] for r in out)
print(f"\nlifetime spend on live ad sets: ${tot:,.2f}   "
      f"daily budget: ${sum(r['budget'] for r in out):,.2f}")
