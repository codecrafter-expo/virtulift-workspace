"""Account-level statistics over analysis_input.json.

Does the counting half of the teardown -- view distribution, what correlates
with reach, hook and CTA patterns, posting-order trend -- and writes both a
stats.json and a markdown section. The qualitative read of the contact sheets
is written by hand on top of this; nothing here guesses at what is on screen.

    python ig_report.py --account thebranding.ai
"""
import argparse
import json
import re
import statistics as st
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CTA_PATTERNS = {
    "comment-to-DM": r"\bcomment\b",
    "save": r"\bsave (it|this)\b",
    "follow": r"\bfollow\b",
    "share/send": r"\b(share|send) (it|this)\b",
    "link in bio": r"\blink in bio\b",
    "free/freebie": r"\b(free|freebie)\b",
}


def pct(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    k = max(0, min(len(s) - 1, int(round((len(s) - 1) * p / 100))))
    return s[k]


def bucket_stats(records, keyfn, buckets):
    out = []
    for label, test in buckets:
        group = [r for r in records if test(keyfn(r))]
        views = [r["grid_views_n"] for r in group if r.get("grid_views_n")]
        out.append({"bucket": label, "n": len(group),
                    "median_views": int(st.median(views)) if views else None,
                    "max_views": max(views) if views else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True)
    args = ap.parse_args()
    adir = ROOT / "data" / args.account.replace(".", "_")  # see ig_scrape.py

    bundle = json.loads((adir / "analysis_input.json").read_text(encoding="utf-8"))
    idx = {i["shortcode"]: i for i in
           json.loads((adir / "shortcodes.json").read_text(encoding="utf-8"))["items"]}
    recs = []
    for r in bundle["records"]:
        meta = idx.get(r["shortcode"], {})
        r["grid_views_n"] = meta.get("grid_views_n")
        r["grid_views"] = meta.get("grid_views")
        recs.append(r)

    views = [r["grid_views_n"] for r in recs if r.get("grid_views_n")]
    durs = [(r.get("media") or {}).get("duration_s") for r in recs]
    durs = [d for d in durs if d]

    stats = {
        "account": args.account,
        "videos": len(recs),
        "views": {
            "total": sum(views), "mean": int(st.mean(views)), "median": int(st.median(views)),
            "p25": pct(views, 25), "p75": pct(views, 75), "p90": pct(views, 90),
            "max": max(views), "min": min(views),
        },
        "duration_s": {
            "mean": round(st.mean(durs), 1), "median": round(st.median(durs), 1),
            "min": min(durs), "max": max(durs),
        },
    }

    # Does length buy reach?
    stats["views_by_duration"] = bucket_stats(
        recs, lambda r: (r.get("media") or {}).get("duration_s") or 0,
        [("<20s", lambda d: 0 < d < 20), ("20-35s", lambda d: 20 <= d < 35),
         ("35-50s", lambda d: 35 <= d < 50), ("50s+", lambda d: d >= 50)])

    # Does the account's reach trend with recency? rank 1 == newest.
    stats["views_by_recency"] = bucket_stats(
        recs, lambda r: r.get("grid_rank") or 999,
        [("1-25 (newest)", lambda k: k <= 25), ("26-50", lambda k: 25 < k <= 50),
         ("51-75", lambda k: 50 < k <= 75), ("76-100 (oldest)", lambda k: 75 < k <= 100)])

    # Pace of speech, a proxy for edit density.
    wpm = [r["words_per_min"] for r in recs if r.get("words_per_min")]
    if wpm:
        stats["words_per_min"] = {"median": round(st.median(wpm), 1),
                                  "p25": round(pct(wpm, 25), 1), "p90": round(pct(wpm, 90), 1)}

    # CTA + caption shape.
    cap_cta, tr_cta = Counter(), Counter()
    for r in recs:
        cap = (r.get("caption") or "").lower()
        tr = (r.get("transcript") or "").lower()
        for name, pat in CTA_PATTERNS.items():
            if re.search(pat, cap):
                cap_cta[name] += 1
            if re.search(pat, tr):
                tr_cta[name] += 1
    stats["cta_in_caption"] = dict(cap_cta.most_common())
    stats["cta_in_script"] = dict(tr_cta.most_common())

    caps = [len(r.get("caption") or "") for r in recs]
    stats["caption_chars"] = {"median": int(st.median(caps)), "max": max(caps)}
    stats["hashtags_used"] = sum(1 for r in recs if r.get("hashtags"))
    stats["music"] = dict(Counter((r.get("music") or "none") for r in recs).most_common(5))
    stats["silent_videos"] = sum(1 for r in recs if (r.get("media") or {}).get("has_audio") is False)

    comments = [(r.get("comments"), r.get("grid_views_n")) for r in recs
                if r.get("comments") and r.get("grid_views_n")]
    if comments:
        rates = [c / v * 100 for c, v in comments]
        stats["comment_rate_pct"] = {"median": round(st.median(rates), 3),
                                     "p90": round(pct(rates, 90), 3)}

    ranked = sorted([r for r in recs if r.get("grid_views_n")],
                    key=lambda r: r["grid_views_n"], reverse=True)
    def row(r):
        return {"rank": r.get("grid_rank"), "shortcode": r["shortcode"],
                "views": r.get("grid_views"), "dur": (r.get("media") or {}).get("duration_s"),
                "hook": (r.get("hook_line") or "")[:120],
                "caption": (r.get("caption") or "").split("\n")[0][:110]}
    stats["top_15"] = [row(r) for r in ranked[:15]]
    stats["bottom_15"] = [row(r) for r in ranked[-15:]]

    (adir / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items()
                      if k not in ("top_15", "bottom_15")}, indent=2))
    print(f"\n-> {adir/'stats.json'}")


if __name__ == "__main__":
    main()
