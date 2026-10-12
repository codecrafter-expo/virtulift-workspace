#!/usr/bin/env python
"""Lifetime pull of every ad in the Celeste Meta account with creative + funnel actions."""
import os, json, time, urllib.request, urllib.parse, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENVF = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\.env")

env = {}
for line in ENVF.read_text().splitlines():
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()

TOK = env["META_ACCESS_TOKEN"]
ACCT = env["META_AD_ACCOUNT_ID"]
GV = env.get("GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"


def get(path, **params):
    params["access_token"] = TOK
    url = f"{BASE}/{path}?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf8", "replace")
            if e.code in (500, 429, 503) or "request limit" in body.lower():
                time.sleep(20 * (attempt + 1))
                continue
            raise RuntimeError(f"{e.code} {body[:600]}")
        except Exception:
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"failed: {url[:160]}")


def paged(path, **params):
    out = []
    params["access_token"] = TOK
    url = f"{BASE}/{path}?" + urllib.parse.urlencode(params)
    while url:
        for attempt in range(6):
            try:
                with urllib.request.urlopen(url, timeout=180) as r:
                    d = json.load(r)
                break
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf8", "replace")
                if e.code in (500, 429, 503) or "request limit" in body.lower():
                    time.sleep(20 * (attempt + 1)); continue
                raise RuntimeError(f"{e.code} {body[:600]}")
            except Exception:
                time.sleep(10 * (attempt + 1))
        else:
            raise RuntimeError("paged failed")
        out.extend(d.get("data", []))
        url = d.get("paging", {}).get("next")
        print(f"   ... {len(out)} rows", flush=True)
    return out


# ---------- 1. campaigns & adsets ----------
print("== campaigns ==", flush=True)
campaigns = paged(f"{ACCT}/campaigns", limit=200,
                  fields="id,name,objective,status,effective_status,created_time,start_time,stop_time,"
                         "daily_budget,lifetime_budget,bid_strategy,buying_type,special_ad_categories")
print(f"campaigns: {len(campaigns)}", flush=True)

print("== adsets ==", flush=True)
adsets = paged(f"{ACCT}/adsets", limit=200,
               fields="id,name,campaign_id,status,effective_status,created_time,start_time,end_time,"
                      "optimization_goal,billing_event,bid_amount,daily_budget,lifetime_budget,"
                      "destination_type,promoted_object,targeting,attribution_spec")
print(f"adsets: {len(adsets)}", flush=True)

# ---------- 2. ads + creative ----------
print("== ads ==", flush=True)
CREATIVE_FIELDS = ("creative{id,name,status,object_story_spec,asset_feed_spec,thumbnail_url,image_url,"
                   "image_hash,video_id,body,title,link_url,call_to_action_type,object_type,"
                   "effective_object_story_id,instagram_permalink_url,degrees_of_freedom_spec,"
                   "url_tags,template_url_spec,object_url}")
ads = paged(f"{ACCT}/ads", limit=100,
            fields="id,name,adset_id,campaign_id,status,effective_status,created_time,updated_time,"
                   "tracking_specs,conversion_specs," + CREATIVE_FIELDS)
print(f"ads: {len(ads)}", flush=True)

# ---------- 3. lifetime insights per ad ----------
print("== insights (lifetime, per ad) ==", flush=True)
INS_FIELDS = ",".join([
    "ad_id", "ad_name", "adset_id", "adset_name", "campaign_id", "campaign_name",
    "impressions", "reach", "frequency", "spend", "clicks", "ctr", "cpc", "cpm", "cpp",
    "inline_link_clicks", "inline_link_click_ctr", "cost_per_inline_link_click",
    "outbound_clicks", "outbound_clicks_ctr", "cost_per_outbound_click",
    "unique_outbound_clicks", "unique_clicks", "unique_ctr",
    "actions", "action_values", "cost_per_action_type", "unique_actions",
    "conversions", "conversion_values", "purchase_roas", "website_purchase_roas",
    "video_play_actions", "video_p25_watched_actions", "video_p50_watched_actions",
    "video_p75_watched_actions", "video_p95_watched_actions", "video_p100_watched_actions",
    "video_thruplay_watched_actions", "video_avg_time_watched_actions",
    "video_30_sec_watched_actions", "video_continuous_2_sec_watched_actions",
    "quality_ranking", "engagement_rate_ranking", "conversion_rate_ranking",
    "objective", "optimization_goal", "attribution_setting", "date_start", "date_stop",
])
insights = paged(f"{ACCT}/insights", level="ad", date_preset="maximum",
                 time_increment="all_days", limit=200, fields=INS_FIELDS,
                 action_attribution_windows=json.dumps(["7d_click", "1d_view"]))
print(f"insight rows: {len(insights)}", flush=True)

# ---------- 4. account-level funnel totals ----------
print("== account totals ==", flush=True)
acct_totals = get(f"{ACCT}/insights", date_preset="maximum", time_increment="all_days",
                  fields="impressions,reach,spend,clicks,ctr,cpm,actions,action_values,"
                         "outbound_clicks,purchase_roas,cost_per_action_type",
                  action_attribution_windows=json.dumps(["7d_click", "1d_view"]))

monthly = paged(f"{ACCT}/insights", date_preset="maximum", time_increment="monthly",
                fields="date_start,date_stop,impressions,spend,clicks,ctr,cpm,actions,action_values",
                action_attribution_windows=json.dumps(["7d_click", "1d_view"]))

out = {
    "pulled_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "account": ACCT,
    "graph_version": GV,
    "campaigns": campaigns,
    "adsets": adsets,
    "ads": ads,
    "insights_lifetime": insights,
    "account_totals": acct_totals,
    "monthly": monthly,
}
p = HERE / "data" / "meta_lifetime_pull.json"
p.write_text(json.dumps(out, indent=1))
print(f"\nwrote {p}  ({p.stat().st_size/1e6:.2f} MB)", flush=True)
