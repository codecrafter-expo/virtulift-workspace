"""Emit data/live-ads.json for the Live ad data tab."""
import json, io
from pathlib import Path

S = Path(__file__).parent
DST = Path(r"C:\Users\keita\OneDrive\Desktop\leggings-ad-library")
rows = json.load(io.open(S / "live_rows_media.json", encoding="utf-8"))

# ---- scoring -------------------------------------------------------------
# Percentile rank within the scored field only. Ads below the volume floor are
# left unscored rather than flattered by a tiny denominator.
IMP_FLOOR = 800
SPEND_FLOOR = 50


def pct_ranks(vals, higher_better):
    """vals: list of (i, v) with v not None. Returns {i: 0..100}."""
    xs = sorted(vals, key=lambda t: t[1], reverse=higher_better)
    n = len(xs)
    out = {}
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[j + 1][1] == xs[i][1]:
            j += 1
        # average rank for ties
        avg = (i + j) / 2
        for k in range(i, j + 1):
            out[xs[k][0]] = 100.0 * (1 - (avg / (n - 1))) if n > 1 else 100.0
        i = j + 1
    return out


def score(rows, specs, eligible):
    """specs: [(field, higher_better, weight)]"""
    acc = {i: [] for i in eligible}
    for field, hb, w in specs:
        vals = [(i, rows[i][field]) for i in eligible if rows[i].get(field) is not None]
        if len(vals) < 3:
            continue
        pr = pct_ranks(vals, hb)
        for i, p in pr.items():
            acc[i].append((p, w))
    out = {}
    for i, lst in acc.items():
        if not lst:
            continue
        tw = sum(w for _, w in lst)
        out[i] = round(sum(p * w for p, w in lst) / tw, 1) if tw else None
    return out


elig_soft = [i for i, r in enumerate(rows) if r["imp"] >= IMP_FLOOR]
elig_hard = [i for i, r in enumerate(rows) if r["spend"] >= SPEND_FLOOR]

soft = score(rows, [
    ("cpm", False, 1.0), ("cpc", False, 1.0), ("cplpv", False, 0.7),
    ("ctr", True, 1.0), ("hook", True, 0.8), ("hold", True, 0.6),
    ("thrur", True, 0.6), ("engr", True, 0.5),
], elig_soft)

hard = score(rows, [
    ("roas", True, 1.4), ("cpa", False, 1.0), ("cpatc", False, 0.9),
    ("pur", True, 0.7), ("lpv_pur", True, 0.6),
], elig_hard)

# attention-only and cost-only sub-scores, since the analysis found they diverge
attn = score(rows, [
    ("hook", True, 1.0), ("hold", True, 1.0), ("thrur", True, 1.0), ("engr", True, 1.0),
], elig_soft)
cost = score(rows, [
    ("cpm", False, 1.0), ("cpc", False, 1.0), ("cplpv", False, 1.0), ("cpatc", False, 1.0),
], elig_soft)

for i, r in enumerate(rows):
    r["soft_score"] = soft.get(i)
    r["hard_score"] = hard.get(i)
    r["attn_score"] = attn.get(i)
    r["cost_score"] = cost.get(i)

# ---- trim + emit ---------------------------------------------------------
KEEP = ["id", "name", "adset", "campaign", "status", "first", "last", "days", "kind",
        "spend", "imp", "reach", "freq", "cpm", "ctr", "link_ctr", "cpc", "cpc_all",
        "clicks", "lc", "lpv", "cplpv", "v3", "plays", "p25", "p50", "p75", "p100",
        "thru", "avgw", "hook", "hold", "p50r", "thrur", "cp3s",
        "react", "com", "save", "share", "eng", "engr", "lead",
        "atc", "cpatc", "ic", "cpic", "pur", "rev", "roas", "cpa", "aov",
        "lpv_atc", "atc_ic", "ic_pur", "lpv_pur",
        "qual", "engrank", "convrank", "ig", "body", "title", "cta",
        "poster", "clip", "soft_score", "hard_score", "attn_score", "cost_score"]

out = []
for r in rows:
    o = {k: r.get(k) for k in KEEP}
    if o.get("body"):
        o["body"] = o["body"][:600]
    out.append(o)

tot = sum(r["spend"] for r in rows)
meta = dict(
    built_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    account="act_1197919442286046",
    window_start=min(r["first"] for r in rows if r["first"]),
    window_end=max(r["last"] for r in rows if r["last"]),
    ads=len(rows),
    spend=round(tot, 2),
    impressions=sum(r["imp"] for r in rows),
    purchases=sum(r["pur"] for r in rows),
    revenue=round(sum(r["rev"] for r in rows), 2),
    roas=round(sum(r["rev"] for r in rows) / tot, 3),
    cpa=round(tot / sum(r["pur"] for r in rows), 2),
    cpm=round(1000 * tot / sum(r["imp"] for r in rows), 2),
    link_clicks=sum(r["lc"] for r in rows),
    lpv=sum(r["lpv"] for r in rows),
    atc=sum(r["atc"] for r in rows),
    ic=sum(r["ic"] for r in rows),
    imp_floor=IMP_FLOOR, spend_floor=SPEND_FLOOR,
    with_clip=sum(1 for r in rows if r["clip"]),
    with_poster=sum(1 for r in rows if r["poster"]),
)
meta["cpc"] = round(tot / meta["link_clicks"], 2)

(DST / "data").mkdir(parents=True, exist_ok=True)
p = DST / "data" / "live-ads.json"
json.dump({"meta": meta, "ads": out}, io.open(p, "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print("wrote", p, f"{p.stat().st_size/1e6:.2f} MB")
print(json.dumps(meta, indent=1))
print("scored soft:", sum(1 for r in rows if r["soft_score"] is not None),
      " hard:", sum(1 for r in rows if r["hard_score"] is not None))
