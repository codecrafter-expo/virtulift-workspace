import json, io, re, datetime as dt
from pathlib import Path
from collections import defaultdict

S = Path(__file__).parent
life = json.load(io.open(S / "life.json", encoding="utf-8"))
daily = json.load(io.open(S / "daily.json", encoding="utf-8"))


def av(lst, t):
    for x in (lst or []):
        if x.get("action_type") == t:
            try:
                return float(x.get("value", 0) or 0)
            except Exception:
                return 0.0
    return 0.0


# ---- run dates from daily ----
seen = defaultdict(list)
for r in daily:
    if float(r.get("spend", 0) or 0) > 0 or float(r.get("impressions", 0) or 0) > 0:
        seen[r["ad_id"]].append(r["date_start"])
runs = {k: (min(v), max(v), len(set(v))) for k, v in seen.items()}

# ---- creative metadata ----
cre = {}
for c in life["creatives"]:
    cr = c.get("creative") or {}
    oss = cr.get("object_story_spec") or {}
    vd = oss.get("video_data") or {}
    lnk = oss.get("link_data") or {}
    cta_link = ((vd.get("call_to_action") or {}).get("value") or {}).get("link")
    cre[c["id"]] = dict(
        status=c.get("effective_status"), created=c.get("created_time"),
        thumb=cr.get("thumbnail_url"), image=cr.get("image_url"),
        video_id=cr.get("video_id") or vd.get("video_id"),
        obj_type=cr.get("object_type"), ig=cr.get("instagram_permalink_url"),
        body=cr.get("body") or vd.get("message") or lnk.get("message"),
        title=cr.get("title") or vd.get("title") or lnk.get("name"),
        link=cr.get("link_url") or lnk.get("link") or cta_link,
        cta=cr.get("call_to_action_type") or (vd.get("call_to_action") or {}).get("type")
            or (lnk.get("call_to_action") or {}).get("type"),
    )

# ---- local media index ----
FBC = Path(r"C:\Users\keita\Downloads\Facebook Creatives")
UGC = Path(r"C:\Users\keita\Downloads\UGC Creative Angles")
POOL = Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\Making Creatives"
            r"\analysis\halara_meta_ads_2026-09\videos")


def idx(p):
    return {f.stem.lower(): f for f in p.iterdir() if f.is_file()} if p.is_dir() else {}


fbc, ugc, pool = idx(FBC), idx(UGC), idx(POOL)
OFFER_STATIC = {"fifty": "50% off", "b2g1": "buy 1 get 1 free", "b2g3": "buy 3 get 3 free",
                "bogo": "buy 1 get 1 free", "seventy": "70% off"}


def find_media(name):
    n = name.strip()
    low = n.lower()
    m = re.search(r"\b(\d{15,22})\b", n)
    if m and m.group(1).lower() in pool:
        return pool[m.group(1).lower()], "pool"
    for d, tag in ((ugc, "ugc"), (fbc, "fbc")):
        if low in d:
            return d[low], tag
    s = re.sub(r"^ugc\s*-\s*", "", low).strip()
    for d, tag in ((fbc, "fbc"), (ugc, "ugc")):
        if s in d:
            return d[s], tag
    pm = re.match(r"^(fifty|b2g1|b2g3|bogo|seventy)\b", low)
    if pm:
        want = OFFER_STATIC[pm.group(1)]
        if want in fbc:
            return fbc[want], "fbc"
    if "clearance" in low and "clearance" in fbc:
        return fbc["clearance"], "fbc"
    return None, None


rows = []
for a in life["ads"]:
    def f(k):
        return float(a.get(k, 0) or 0)

    acts, vals = a.get("actions"), a.get("action_values")
    aid = a.get("ad_id")
    sp, imp = f("spend"), f("impressions")
    v3 = av(acts, "video_view")
    p25 = av(a.get("video_p25_watched_actions"), "video_view")
    p50 = av(a.get("video_p50_watched_actions"), "video_view")
    p75 = av(a.get("video_p75_watched_actions"), "video_view")
    p100 = av(a.get("video_p100_watched_actions"), "video_view")
    thru = av(a.get("video_thruplay_watched_actions"), "video_view")
    avgw = av(a.get("video_avg_time_watched_actions"), "video_view")
    plays = av(a.get("video_play_actions"), "video_view")
    lc = av(acts, "link_click")
    lpv = av(acts, "landing_page_view")
    atc = av(acts, "offsite_conversion.fb_pixel_add_to_cart")
    ic = av(acts, "offsite_conversion.fb_pixel_initiate_checkout")
    pur = av(acts, "offsite_conversion.fb_pixel_purchase")
    rev = av(vals, "offsite_conversion.fb_pixel_purchase")
    react = av(acts, "post_reaction")
    com = av(acts, "comment")
    save = av(acts, "onsite_conversion.post_save")
    share = av(acts, "post")
    lead = av(acts, "lead")
    c = cre.get(aid, {})
    r0 = runs.get(aid)
    src, tag = find_media(a.get("ad_name", ""))
    eng = react + com + save + share
    rows.append(dict(
        id=aid, name=a.get("ad_name", ""), adset=a.get("adset_name", ""),
        campaign=a.get("campaign_name", ""), status=c.get("status"),
        first=r0[0] if r0 else None, last=r0[1] if r0 else None, days=r0[2] if r0 else 0,
        spend=round(sp, 2), imp=int(imp), reach=int(f("reach")), freq=round(f("frequency"), 2),
        cpm=round(f("cpm"), 2), ctr=round(f("ctr"), 2), cpc_all=round(f("cpc"), 2),
        clicks=int(f("clicks")), lc=int(lc), link_ctr=round(f("inline_link_click_ctr"), 2),
        cpc=round(sp / lc, 2) if lc else None, lpv=int(lpv),
        cplpv=round(sp / lpv, 2) if lpv else None,
        v3=int(v3), plays=int(plays), p25=int(p25), p50=int(p50), p75=int(p75), p100=int(p100),
        thru=int(thru), avgw=round(avgw, 1),
        hook=round(100 * v3 / imp, 1) if imp else None,
        hold=round(100 * p100 / v3, 1) if v3 else None,
        p50r=round(100 * p50 / v3, 1) if v3 else None,
        thrur=round(100 * thru / imp, 1) if imp else None,
        cp3s=round(sp / v3, 3) if v3 else None,
        react=int(react), com=int(com), save=int(save), share=int(share), eng=int(eng),
        engr=round(100 * eng / imp, 2) if imp else None, lead=int(lead),
        atc=int(atc), cpatc=round(sp / atc, 2) if atc else None,
        ic=int(ic), cpic=round(sp / ic, 2) if ic else None,
        pur=int(pur), rev=round(rev, 2),
        roas=round(rev / sp, 2) if sp else None, cpa=round(sp / pur, 2) if pur else None,
        aov=round(rev / pur, 2) if pur else None,
        lpv_atc=round(100 * atc / lpv, 1) if lpv else None,
        atc_ic=round(100 * ic / atc, 1) if atc else None,
        ic_pur=round(100 * pur / ic, 1) if ic else None,
        lpv_pur=round(100 * pur / lpv, 2) if lpv else None,
        qual=a.get("quality_ranking"), engrank=a.get("engagement_rate_ranking"),
        convrank=a.get("conversion_rate_ranking"),
        kind="video" if plays > 0 else ("static" if imp > 0 else "none"),
        ig=c.get("ig"), body=c.get("body"), title=c.get("title"), cta=c.get("cta"),
        video_id=c.get("video_id"), obj=c.get("obj_type"),
        _thumb=c.get("thumb"), _image=c.get("image"),
        _src=str(src) if src else None, _srctag=tag,
    ))

rows.sort(key=lambda r: -r["spend"])
json.dump(rows, io.open(S / "live_rows.json", "w", encoding="utf-8"))

tot = sum(r["spend"] for r in rows)
npur = sum(r["pur"] for r in rows)
nrev = sum(r["rev"] for r in rows)
print("ads=%d  spend=$%,.2f".replace("%,", "%") % (len(rows), tot) if False else
      f"ads={len(rows)}  spend=${tot:,.2f}  purchases={npur}  revenue=${nrev:,.2f}")
firsts = [r["first"] for r in rows if r["first"]]
lasts = [r["last"] for r in rows if r["last"]]
print(f"date span: {min(firsts)} -> {max(lasts)}")
matched = [r for r in rows if r["_src"]]
msp = sum(r["spend"] for r in matched)
print(f"local media matched: {len(matched)}/{len(rows)} ads = ${msp:,.0f} ({100*msp/tot:.0f}% of spend)")
print(f"has API thumbnail:  {sum(1 for r in rows if r['_thumb'])}/{len(rows)}")
print(f"has IG permalink:   {sum(1 for r in rows if r['ig'])}/{len(rows)}")
print(f"kinds: video={sum(1 for r in rows if r['kind']=='video')} "
      f"static={sum(1 for r in rows if r['kind']=='static')} "
      f"none={sum(1 for r in rows if r['kind']=='none')}")
print()
print("unmatched ads with spend >= $40:")
for r in rows:
    if r["spend"] >= 40 and not r["_src"]:
        print(f"  ${r['spend']:>7.0f}  {r['kind']:<7} {r['name'][:62]}")
