"""Meta ad guard - catch ads that will never serve, before they waste a day.

Run this after ANY ad build, and before walking away from a launch:

    python celeste-ad-workflow/meta_ad_guard.py              # active ads
    python celeste-ad-workflow/meta_ad_guard.py --all        # include paused
    python celeste-ad-workflow/meta_ad_guard.py --adset <id> # one ad set

Exit code 0 = clean, 1 = at least one FAIL. Read-only: it never writes to Meta.

Why this exists
---------------
On 2026-10-16 thirty-two ads sat ACTIVE with zero impressions and $0.00 for
nineteen hours. No disapprovals, no issues, working previews, every API call
returned 200. The creatives had been built in the Dynamic Creative shape - the
whole creative inside asset_feed_spec with optimization_type REGULAR - which
flips the ad set to is_dynamic_creative=true, and such an ad set serves at most
ONE ad. Meta validates none of this at write time, so the only symptom is
silence.

Checks
------
F1  >1 body with media inside asset_feed_spec     -> Dynamic Creative shape
F2  >1 body and optimization_type != DEGREES_OF_FREEDOM
F3  is_dynamic_creative=true ad set holding >1 ad
F4  ACTIVE ad, 0 impressions, while its ad set has spent and run a while
W1  ad set in a DC state at all (cannot be undone - flag is immutable)

The right shape for 5 text variations: video/image, link and CTA stay in
object_story_spec; asset_feed_spec carries ONLY bodies/titles/descriptions plus
optimization_type=DEGREES_OF_FREEDOM. See META-MULTI-TEXT-ADS.md.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import requests

ENV_PATH = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\.env")
ACTIVE_ONLY = ["ACTIVE", "IN_PROCESS", "PENDING_REVIEW", "WITH_ISSUES", "PREAPPROVED"]
ALL_STATUS = ACTIVE_ONLY + ["PAUSED", "ADSET_PAUSED", "CAMPAIGN_PAUSED", "DISAPPROVED",
                            "PENDING_BILLING_INFO"]
# F4 only fires once the ad set has had a fair chance to spend
F4_MIN_ADSET_SPEND = 5.0
F4_MIN_ADSET_IMPRESSIONS = 200


def load_env():
    env = {}
    for line in ENV_PATH.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    acct = env["META_AD_ACCOUNT_ID"]
    if not acct.startswith("act_"):
        acct = "act_" + acct
    return (env["META_ACCESS_TOKEN"], acct,
            f"https://graph.facebook.com/{env.get('GRAPH_VERSION', 'v21.0')}")


def page(base, token, path, params):
    out, url, p = [], f"{base}/{path}", dict(params)
    p["access_token"] = token
    p.setdefault("limit", 100)
    for _ in range(100):
        j = requests.get(url, params=p, timeout=300).json()
        if "error" in j:
            raise SystemExit(f"GUARD ABORTED - {path}: "
                             f"{json.dumps(j['error'])[:220]}")
        out += j.get("data", [])
        nxt = (j.get("paging") or {}).get("next")
        if not nxt:
            return out
        url, p = nxt, {}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="include paused ads")
    ap.add_argument("--adset", help="limit to one ad set id")
    args = ap.parse_args()

    token, acct, base = load_env()
    statuses = json.dumps(ALL_STATUS if args.all else ACTIVE_ONLY)

    scope = f"{args.adset}/ads" if args.adset else f"{acct}/ads"
    ads = page(base, token, scope, {
        "fields": ("name,adset_id,status,effective_status,"
                   "creative{id,asset_feed_spec,object_story_spec}"),
        "effective_status": statuses})
    if not ads:
        print("no ads in scope")
        return 0

    adset_ids = sorted({a.get("adset_id") for a in ads if a.get("adset_id")})
    sets = {}
    for i in range(0, len(adset_ids), 40):
        for sid in adset_ids[i:i + 40]:
            j = requests.get(f"{base}/{sid}", params={
                "fields": "name,is_dynamic_creative,effective_status",
                "access_token": token}, timeout=240).json()
            sets[sid] = {} if "error" in j else j

    ins = page(base, token, f"{acct}/insights", {
        "fields": "ad_id,impressions,spend", "level": "ad",
        "date_preset": "maximum", "time_increment": "all_days"})
    imp = {r["ad_id"]: (int(float(r.get("impressions", 0) or 0)),
                        float(r.get("spend", 0) or 0)) for r in ins}

    per_set = defaultdict(lambda: [0, 0, 0.0])      # ads, impressions, spend
    for a in ads:
        sid = a.get("adset_id")
        i, s = imp.get(a["id"], (0, 0.0))
        per_set[sid][0] += 1
        per_set[sid][1] += i
        per_set[sid][2] += s

    fails, warns = [], []
    for a in sorted(ads, key=lambda x: (sets.get(x.get("adset_id"), {}).get("name", ""),
                                        x["name"])):
        cr = a.get("creative") or {}
        afs = cr.get("asset_feed_spec") or {}
        sid = a.get("adset_id")
        sname = sets.get(sid, {}).get("name", "?")
        nb = len(afs.get("bodies") or [])
        ot = afs.get("optimization_type") or ""
        media = [k for k in ("videos", "images") if afs.get(k)]
        i, s = imp.get(a["id"], (0, 0.0))
        tag = f"{a['name'][:44]} [{sname[:26]}]"

        if nb > 1 and media:
            fails.append(("F1", tag, f"{nb} bodies with {','.join(media)} inside "
                                     f"asset_feed_spec - Dynamic Creative shape"))
        if nb > 1 and ot != "DEGREES_OF_FREEDOM":
            fails.append(("F2", tag, f"{nb} bodies but optimization_type={ot or '(none)'} "
                                     f"- must be DEGREES_OF_FREEDOM"))
        if (a.get("effective_status") == "ACTIVE" and i == 0
                and per_set[sid][2] >= F4_MIN_ADSET_SPEND
                and per_set[sid][1] >= F4_MIN_ADSET_IMPRESSIONS):
            warns.append(("F4", tag, f"ACTIVE with 0 impressions while its ad set has "
                                     f"spent ${per_set[sid][2]:.2f} on "
                                     f"{per_set[sid][1]:,} impressions"))

    for sid, info in sets.items():
        if not info.get("is_dynamic_creative"):
            continue
        n = per_set[sid][0]
        nm = info.get("name", "?")[:40]
        if n > 1:
            fails.append(("F3", f"[{nm}]", f"Dynamic Creative ad set holding {n} ads "
                                           f"- it serves at most ONE"))
        else:
            warns.append(("W1", f"[{nm}]", "ad set is Dynamic Creative; the flag is "
                                           "immutable, so recreate it to undo"))

    print(f"META AD GUARD - {len(ads)} ads, {len(sets)} ad sets"
          f"{' (active only)' if not args.all else ''}")
    print("=" * 94)
    if fails:
        print(f"\n{len(fails)} FAIL - these will not serve:")
        for code, who, why in fails:
            print(f"  {code}  {who}\n        {why}")
    if warns:
        print(f"\n{len(warns)} WARN:")
        for code, who, why in warns:
            print(f"  {code}  {who}\n        {why}")
    if not fails and not warns:
        print("\nclean - no silent-delivery shapes found")
    print(f"\n{'FAIL' if fails else 'PASS'}  ({len(fails)} fail, {len(warns)} warn)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
