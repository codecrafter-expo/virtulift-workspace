"""Phase 3 -- Mass Desire analysis (Breakthrough Advertising Ch. 1).

Scores each candidate mass desire on Schwartz's three dimensions:

    urgency       how acute the want is
    staying power whether it can be satiated, or keeps recurring
    scope         how many people share it

Those are qualities of people, not of text, so each is measured through a
stated PROXY. The proxies are declared here and in 04-mass-desire.md so the
reasoning can be checked rather than taken on trust:

    scope        = share of ALL reviews that raise the theme
    urgency      = share of NEGATIVE (1-2 star) reviews that raise it, counted
                   only within brands whose widgets demonstrably surface
                   negatives. A theme people complain about when it fails is a
                   theme they feel acutely.
    stayingpower = share of a theme's mentions that co-occur with habitual or
                   repeat-purchase language ("every day", "bought another",
                   "third pair", "live in them"). Schwartz's test is whether
                   the desire can be satisfied once and go quiet.

Corpora (nine brands):
    data/brands/corpus.jsonl      3,124 reviews, 7 brands
    data/halara/reviews.jsonl       495 reviews, censored, no 1-2 star
    Gym Shark/output/.../reviews.csv  ~12k rows incl. 1-3 star

CRITICAL: rates are computed ONLY over brands that surface negatives
(Girlfriend, Set Active, AYBL, Gymshark). Pooling Halara's 0% or CRZ Yoga's
0% into a denominator would silently understate every objection.

Usage:
  python desire_analysis.py
  python desire_analysis.py --json      machine-readable output
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
GYMSHARK_CSV = (r"C:\Users\keita\OneDrive\Desktop\Gym Shark\output"
                r"\leggings_womens\csv\reviews.csv")

# Brands whose widgets demonstrably surface 1-2 star reviews. Measured, not
# assumed: see 03-brand-corpus.md. Everything else is vocabulary-only.
TRUSTWORTHY_NEG = {"girlfriend", "setactive", "aybl", "gymshark"}

# --------------------------------------------------------------------- themes
# Each theme is a candidate mass desire. Patterns are deliberately narrow:
# a false positive here inflates a dimension and corrupts the ranking.
DESIRES = {
    "shaping_lift": (
        "Shaping / visible lift",
        r"butt.?lift|booty|lifts? my|snatched|peach|sculpt|curv(?:e|y|es)|"
        r"shapes? my|accentuat|rounder|perky"),
    "tummy_control": (
        "Tummy control / flat front",
        r"tummy|stomach|belly|muffin.?top|holds? (?:me|everything) in|"
        r"suck(?:s|ed)? (?:me|it) in|flat(?:ten)?s? my|pooch|c.?section"),
    "comfort": (
        "Comfort / softness",
        r"comfort|comfy|so soft|buttery|like wearing nothing|second skin|"
        r"cloud|cozy|not restrictiv"),
    "compression_balance": (
        "Compression that holds without squeezing",
        r"compress|supportive|hold(?:s|ing)? me|firm but|tight but|"
        r"without squeez|not constrict|snug but"),
    "opacity": (
        "Opacity / squat-proof",
        r"see.?thr(?:ough|u)|sheer|squat.?proof|opaque|not see|transparent|"
        r"can see my"),
    "pockets": (
        "Pockets",
        r"pocket"),
    "waistband_stay": (
        "Waistband stays put",
        r"roll(?:s|ing|ed)?.{0,12}down|rolls? over|slide? down|slid down|"
        r"stay(?:s|ed)? (?:up|put)|waist ?band|didn.?t budge|falls? down"),
    "durability": (
        "Durability / no pilling",
        r"pill(?:s|ing|ed)?\b|held up|after (?:a|several|many) wash|"
        r"fad(?:e|ed|ing)|fell apart|still look|wore (?:a )?hole|thinning"),
    "value": (
        "Value vs premium brands",
        r"lulu|dupe|worth (?:the|every)|for the price|affordable|"
        r"cheaper than|expensive|half the price|better than.{0,20}lulu"),
    "fit_confidence": (
        "Fit / sizing confidence",
        r"true to size|\btts\b|size(?:d)? (?:up|down)|runs? (?:small|large|big)|"
        r"sizing|fits? perfect|wrong size"),
    "versatility": (
        "Works beyond the gym",
        r"every ?day|errand|to work|school run|travel|lounging|"
        r"gym to|dress(?:ed)? (?:them )?up|all.?day|out and about"),
    "confidence_feel": (
        "Feeling confident in them",
        r"confiden|feel(?:s)? (?:so )?good|love how (?:i|they) look|"
        r"flatter|feel sexy|best i.{0,10}(?:ve)? (?:looked|felt)|self.?conscious"),
}

# Objections, read from the negatives only.
OBJECTIONS = {
    "see_through":   ("Sheer / not squat-proof",
                      r"see.?thr(?:ough|u)|sheer|transparent|can see my"),
    "rolls_down":    ("Waistband rolls or slides",
                      r"roll(?:s|ing|ed)?.{0,12}down|rolls? over|"
                      r"slid(?:es|e)? down|falls? down|won.?t stay up"),
    "too_tight":     ("Too tight / restrictive",
                      r"too tight|constrict|cut(?:s|ting) into|can.?t breathe|"
                      r"dug into|squeez|painful"),
    "sizing_off":    ("Sizing unreliable",
                      r"runs? (?:small|large|big)|size(?:d)? (?:up|down)|"
                      r"wrong size|inconsistent siz|not true to size"),
    "pilling":       ("Pills or wears out",
                      r"pill(?:s|ing|ed)?\b|fell apart|wore (?:a )?hole|"
                      r"after (?:one|two|a few) wash|thinning|fad(?:ed|ing)"),
    "camel_toe":     ("Camel toe / front seam",
                      r"camel.?toe|front seam|unflattering.{0,15}front"),
    "too_revealing": ("Too revealing / self-conscious",
                      r"too revealing|self.?conscious|embarrass|"
                      r"show(?:s|ed) everything|leaves nothing"),
    "price_high":    ("Too expensive for what it is",
                      r"not worth|overpriced|too expensive|waste of money|"
                      r"for this price"),
    "length_wrong":  ("Length wrong",
                      r"too (?:short|long)|length.{0,12}(?:off|wrong)|"
                      r"ankle|capri.{0,10}(?:on me|length)"),
}

HABITUAL = re.compile(
    r"every ?day|all the time|live in (?:them|these)|bought (?:another|a second|"
    r"more|two|three)|second pair|third pair|another pair|ordered more|"
    r"stock(?:ed)? up|my go.?to|on repeat|can.?t stop wearing", re.I)

COMPILED_D = {k: (lbl, re.compile(p, re.I)) for k, (lbl, p) in DESIRES.items()}
COMPILED_O = {k: (lbl, re.compile(p, re.I)) for k, (lbl, p) in OBJECTIONS.items()}


def load_all():
    recs = []
    # 1. the seven-brand corpus
    p = os.path.join(DATA, "brands", "corpus.jsonl")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            try:
                rating = float(r.get("rating")) if r.get("rating") is not None else None
            except (TypeError, ValueError):
                rating = None
            recs.append({"brand": r["brand"], "label": r.get("brand_label"),
                         "rating": rating,
                         "text": " ".join(filter(None, [r.get("title"), r.get("text")]))})
    # 2. halara (censored -- vocabulary only)
    p = os.path.join(DATA, "halara", "reviews.jsonl")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            try:
                rating = float(r.get("rating")) if r.get("rating") is not None else None
            except (TypeError, ValueError):
                rating = None
            recs.append({"brand": "halara", "label": "Halara",
                         "rating": rating, "text": r.get("text") or ""})
    # 3. gymshark
    if os.path.exists(GYMSHARK_CSV):
        with open(GYMSHARK_CSV, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                try:
                    rating = float(row.get("rating") or "")
                except ValueError:
                    rating = None
                txt = " ".join(filter(None, [row.get("title"),
                                             row.get("review_text")]))
                if not txt.strip():
                    continue
                recs.append({"brand": "gymshark", "label": "Gymshark",
                             "rating": rating, "text": txt})
    return recs


def analyse(recs):
    total = len(recs)
    trust = [r for r in recs if r["brand"] in TRUSTWORTHY_NEG]
    trust_neg = [r for r in trust if r["rating"] is not None and r["rating"] <= 2]
    trust_pos = [r for r in trust if r["rating"] is not None and r["rating"] >= 4]

    rows = []
    for key, (label, rx) in COMPILED_D.items():
        hits = [r for r in recs if rx.search(r["text"])]
        scope = 100.0 * len(hits) / total if total else 0
        neg_hits = [r for r in trust_neg if rx.search(r["text"])]
        urgency = 100.0 * len(neg_hits) / len(trust_neg) if trust_neg else 0
        hab = sum(1 for r in hits if HABITUAL.search(r["text"]))
        staying = 100.0 * hab / len(hits) if hits else 0
        pos_hits = sum(1 for r in trust_pos if rx.search(r["text"]))
        rows.append({
            "key": key, "label": label, "mentions": len(hits),
            "scope_pct": scope, "urgency_pct": urgency,
            "staying_pct": staying, "neg_mentions": len(neg_hits),
            "pos_mentions": pos_hits,
        })

    # Composite: all three dimensions matter, so rank on their product after
    # normalizing each to its own max. Schwartz does not weight them, and
    # neither does this.
    for dim in ("scope_pct", "urgency_pct", "staying_pct"):
        mx = max((r[dim] for r in rows), default=0) or 1
        for r in rows:
            r[dim.replace("_pct", "_n")] = r[dim] / mx
    for r in rows:
        r["composite"] = (r["scope_n"] * r["urgency_n"] * r["staying_n"]) ** (1 / 3)
    rows.sort(key=lambda r: -r["composite"])

    objs = []
    for key, (label, rx) in COMPILED_O.items():
        n = sum(1 for r in trust_neg if rx.search(r["text"]))
        objs.append({"key": key, "label": label, "n": n,
                     "pct": 100.0 * n / len(trust_neg) if trust_neg else 0})
    objs.sort(key=lambda o: -o["n"])

    return {
        "total_reviews": total,
        "trustworthy_reviews": len(trust),
        "trustworthy_negatives": len(trust_neg),
        "desires": rows, "objections": objs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--exclude", default="",
                    help="comma-separated brands to drop, e.g. gymshark. "
                         "Gymshark is 71%% of the pooled corpus and is a "
                         "training brand, so it dominates any pooled result; "
                         "excluding it isolates the lifestyle segment.")
    args = ap.parse_args()

    recs = load_all()
    if args.exclude:
        drop = {b.strip() for b in args.exclude.split(",")}
        recs = [r for r in recs if r["brand"] not in drop]
        global TRUSTWORTHY_NEG
        TRUSTWORTHY_NEG = TRUSTWORTHY_NEG - drop
    out = analyse(recs)

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    print("corpus: %d reviews | %d from brands that surface negatives | "
          "%d of those are 1-2 star"
          % (out["total_reviews"], out["trustworthy_reviews"],
             out["trustworthy_negatives"]))
    by_brand = {}
    for r in recs:
        by_brand[r["label"]] = by_brand.get(r["label"], 0) + 1
    print("brands: " + ", ".join("%s %d" % (k, v) for k, v in
                                 sorted(by_brand.items(), key=lambda kv: -kv[1])))
    print()
    print("%-38s %7s %7s %7s %7s %6s" %
          ("MASS DESIRE", "mentions", "scope%", "urgen%", "stay%", "score"))
    print("-" * 80)
    for r in out["desires"]:
        print("%-38s %7d %6.1f%% %6.1f%% %6.1f%% %6.3f"
              % (r["label"], r["mentions"], r["scope_pct"],
                 r["urgency_pct"], r["staying_pct"], r["composite"]))
    print()
    print("%-38s %7s %7s" % ("OBJECTION (within real negatives)", "n", "share"))
    print("-" * 80)
    for o in out["objections"]:
        print("%-38s %7d %6.1f%%" % (o["label"], o["n"], o["pct"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
