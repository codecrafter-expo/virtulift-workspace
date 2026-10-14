"""Read-only LIFETIME pull: ad-level insights + creative metadata. No ad-account writes."""
import json, time, sys
from pathlib import Path
import requests

ROOT = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline")
OUT = Path(__file__).parent
SINCE, UNTIL = "2025-12-01", "2026-10-14"

env = {}
for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line: continue
    k, v = line.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
TOKEN = env["META_ACCESS_TOKEN"]; ACCT = env["META_AD_ACCOUNT_ID"]
if not ACCT.startswith("act_"): ACCT = "act_" + ACCT
VER = env.get("GRAPH_VERSION", "v21.0"); BASE = f"https://graph.facebook.com/{VER}"

def paged(path, **params):
    rows = []; params["access_token"] = TOKEN; url = f"{BASE}/{path}"
    while url:
        r = None
        for attempt in range(6):
            r = requests.get(url, params=params, timeout=300)
            if r.status_code == 200: break
            b = r.text[:300]
            if r.status_code in (429,500,503) or "request limit" in b.lower() or "reduce the amount" in b.lower():
                time.sleep(10*(attempt+1)); continue
            print("ERR", r.status_code, b, file=sys.stderr); return rows
        if r is None or r.status_code != 200: return rows
        j = r.json(); rows.extend(j.get("data", []))
        url = j.get("paging", {}).get("next"); params = None
        if url: time.sleep(1)
    return rows

AD_FIELDS = ["ad_id","ad_name","adset_id","adset_name","campaign_id","campaign_name",
 "spend","impressions","reach","frequency","clicks","unique_clicks","inline_link_clicks",
 "inline_link_click_ctr","ctr","cpm","cpc","actions","action_values","cost_per_action_type",
 "purchase_roas","outbound_clicks","outbound_clicks_ctr","video_play_actions",
 "video_thruplay_watched_actions","video_p25_watched_actions","video_p50_watched_actions",
 "video_p75_watched_actions","video_p100_watched_actions","video_avg_time_watched_actions",
 "quality_ranking","engagement_rate_ranking","conversion_rate_ranking","objective"]

print("lifetime ad insights...", file=sys.stderr)
ads = paged(f"{ACCT}/insights", level="ad", fields=",".join(AD_FIELDS),
            time_range=json.dumps({"since": SINCE, "until": UNTIL}), limit=300,
            action_attribution_windows=json.dumps(["7d_click","1d_view"]))
print(" rows:", len(ads), file=sys.stderr)

# first/last active day per ad
print("ad daily (for first/last seen)...", file=sys.stderr)
daily = paged(f"{ACCT}/insights", level="ad", fields="ad_id,spend",
              time_range=json.dumps({"since": SINCE, "until": UNTIL}), limit=500, time_increment=1)
print(" daily rows:", len(daily), file=sys.stderr)

# creative metadata for every ad in the account
print("ad creatives...", file=sys.stderr)
creatives = paged(f"{ACCT}/ads", limit=200, fields=(
  "id,name,status,effective_status,created_time,updated_time,"
  "creative{id,name,thumbnail_url,image_url,video_id,object_type,"
  "effective_object_story_id,instagram_permalink_url,object_story_spec,asset_feed_spec,"
  "body,title,link_url,call_to_action_type}"))
print(" creatives:", len(creatives), file=sys.stderr)

(OUT / "life.json").write_text(json.dumps(
    {"ads": ads, "daily": daily, "creatives": creatives}), encoding="utf-8")
print("wrote life.json", file=sys.stderr)
