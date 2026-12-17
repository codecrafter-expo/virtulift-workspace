"""
price_classify.py - merge speech + on-screen hits, time-stamp every price mention, sort videos into
the four buckets, and write the report.

Buckets (a "price" is a money amount, see price_rules.py):
  none         - no price in speech or on screen
  audio_only   - price spoken, never written on screen
  screen_only  - price written on screen, never spoken
  both         - spoken and written (a burned-in caption of the spoken price counts as written,
                 and is flagged `caption` so the two can be told apart)

Inputs (all produced by the earlier stages):
  --manifest MANIFEST.json   kalo_verify.py
  --asr <dir>                price_asr.py
  --ocr <dir>                price_ocr.py scan
  --ocr-dense <dir>          price_ocr.py dense (optional; refines on/off times, catches captions)
  --review review.json       optional {"<id>|screen|$579": "yes:79", "<id>|audio|$20": "no", ...}
                             human decisions on low-confidence hits ("yes", "yes:<corrected amount>",
                             "no"); undecided low hits do NOT count. "no" also vetoes a high hit.
Outputs into --out:
  price_study.json / price_study.csv / price_study.xlsx (Summary + one tab per bucket + All)
  review_candidates.json      undecided low-confidence hits, for the review step
  dense_windows.json          the windows the dense OCR pass should look at

  python -I price_classify.py --manifest ... --asr ... --ocr ... [--ocr-dense ...] \
      [--review review.json] --out <report dir> [--top 700]
"""
import argparse, csv, json, os, re, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price_rules as PR  # noqa: E402

BUCKETS = ["none", "audio_only", "screen_only", "both"]
BUCKET_LABEL = {"none": "No price", "audio_only": "Price in audio only",
                "screen_only": "Price on screen only", "both": "Price in audio AND on screen"}
OCR_MIN_CONF = 0.6          # a box below this is too unsure to count on one frame alone
GROUP_GAP = 1.6             # seconds between sightings of the same amount before it is a new mention


def money(s):
    if s is None:
        return 0.0
    s = str(s).replace("$", "").replace(",", "").strip().lower()
    mult = 1.0
    if s.endswith("k"):
        mult, s = 1e3, s[:-1]
    elif s.endswith("m"):
        mult, s = 1e6, s[:-1]
    elif s.endswith("b"):
        mult, s = 1e9, s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return 0.0


def fmt_money(v):
    return ("$%.2f" % v).rstrip("0").rstrip(".") if v != int(v) else "$%d" % v


# ---------------------------------------------------------------- audio ----------
def audio_hits(asr):
    words = [w for s in asr.get("segments", []) for w in s.get("words", []) if w["w"].strip()]
    # Single spaces and stripped tokens, so PR.norm() (lowercase, squeeze spaces) keeps every
    # character offset - the hit spans index straight back into the word list.
    text, spans = "", []
    for w in words:
        tok = re.sub(r"\s+", " ", w["w"].strip())
        # Whisper can split "$9.99" into "$9" + ".99": glue a decimal tail back onto its number.
        if text and not (re.match(r"[.,]\d", tok) and text[-1].isdigit()):
            text += " "
        a = len(text)
        text += tok
        spans.append((a, len(text), w))
    assert len(PR.norm(text)) == len(text)
    out = []
    for h in PR.scan(text, "audio"):
        a, b = h["span"]
        ws = [w for x, y, w in spans if x < b and a < y]
        if not ws:
            continue
        ctx_ws = [w for x, y, w in spans if x < b + 80 and a - 80 < y]
        ctx = "".join(w["w"] for w in ctx_ws).strip()
        out.append({"src": "audio", "value": h["value"], "kind": h["kind"], "conf": h["conf"],
                    "why": h["why"], "t0": ws[0]["s"], "t1": ws[-1]["e"], "label": h["label"],
                    "context": ctx, "word_prob": round(min(w["p"] for w in ws), 3),
                    "lulu_near": PR.lulu_in(ctx)})
    full = " ".join(s["text"] for s in asr.get("segments", []))
    return out, full


# ---------------------------------------------------------------- screen ---------
def frame_hits(frame):
    """Price hits in one OCR'd frame: each box alone, plus each visual line joined (a price can be
    split across boxes, e.g. "$" and "25")."""
    items = frame["items"] or []
    hits = []
    for x0, y0, x1, y1, text, conf in items:
        for h in PR.scan(text, "screen"):
            hits.append(dict(h, ocr_conf=conf, box=[x0, y0, x1, y1], text=text))
    # join boxes that sit on the same line
    rows = sorted(items, key=lambda it: ((it[1] + it[3]) / 2, it[0]))
    lines, cur = [], []
    for it in rows:
        if cur and abs((it[1] + it[3]) / 2 - (cur[-1][1] + cur[-1][3]) / 2) > max(12, 0.5 * (it[3] - it[1])):
            lines.append(cur)
            cur = []
        cur.append(it)
    if cur:
        lines.append(cur)
    have = {h["value"] for h in hits}
    whole = " ".join(it[4] for it in rows)
    for c in PR.screen_bare_numbers(whole):
        if c["value"] in have:
            continue
        tok = "%d" % c["value"]
        own = [it for it in rows if tok in it[4]] or rows
        it = own[0]
        hits.append(dict(c, ocr_conf=it[5], box=[it[0], it[1], it[2], it[3]], text=whole[:160]))
        have.add(c["value"])
    for ln in lines:
        if len(ln) < 2:
            continue
        ln = sorted(ln, key=lambda it: it[0])
        text = " ".join(it[4] for it in ln)
        for h in PR.scan(text, "screen"):
            if h["value"] in have:
                continue
            box = [min(i[0] for i in ln), min(i[1] for i in ln), max(i[2] for i in ln), max(i[3] for i in ln)]
            hits.append(dict(h, ocr_conf=min(i[5] for i in ln), box=box, text=text))
            have.add(h["value"])
    # a caption wrapped onto two lines: "I don't know, 11 or 12" / "dollars,"
    for a in items:
        for b in items:
            tall = min(a[3] - a[1], b[3] - b[1])
            if not (-0.5 * tall <= b[1] - a[3] <= 0.9 * tall and min(a[2], b[2]) - max(a[0], b[0]) > 0.5 * min(a[2] - a[0], b[2] - b[0])):
                continue
            text, cut = a[4] + " " + b[4], len(PR.norm(a[4]))
            for h in PR.scan(text, "screen"):
                if h["conf"] == "high" and h["span"][0] < cut < h["span"][1] and h["value"] not in have:
                    hits.append(dict(h, ocr_conf=min(a[5], b[5]), text=text,
                                     box=[min(a[0], b[0]), a[1], max(a[2], b[2]), b[3]]))
                    have.add(h["value"])
    return hits


def screen_hits(ocr_docs):
    frames = {}
    for doc in ocr_docs:
        step = 1.0 / float(doc.get("fps") or 1.0)
        for f in doc["frames"]:
            key = round(f["t"], 2)
            if key not in frames or step < frames[key][1]:
                frames[key] = (f, step)
    seq = sorted(frames.items())
    all_text = []
    sightings = {}                       # value -> list of (t, step, hit)
    for t, (f, step) in seq:
        all_text.append(" ".join(it[4] for it in (f["items"] or [])))
        for h in frame_hits(f):
            sightings.setdefault(h["value"], []).append((t, step, h))
    out = []
    for value, sg in sightings.items():
        sg.sort(key=lambda x: x[0])
        groups, cur = [], [sg[0]]
        for s in sg[1:]:
            if s[0] - cur[-1][0] <= GROUP_GAP:
                cur.append(s)
            else:
                groups.append(cur)
                cur = [s]
        groups.append(cur)
        for g in groups:
            best = max(g, key=lambda s: (s[2]["conf"] == "high", s[2]["ocr_conf"]))[2]
            n = len(g)
            conf = "high" if best["conf"] == "high" and (best["ocr_conf"] >= OCR_MIN_CONF or n >= 2) else "low"
            out.append({"src": "screen", "value": value, "kind": best["kind"], "conf": conf,
                        "why": best["why"], "t0": round(g[0][0], 2), "t1": round(g[-1][0] + g[-1][1], 2),
                        "label": best["label"], "context": best["text"], "frames": n,
                        "ocr_conf": best["ocr_conf"], "box": best.get("box"), "frame_t": g[0][0],
                        "lulu_near": PR.lulu_in(best["text"])})
    # OCR misread: an overlay "$11" followed by an emoji or sparkle is read as "$114" / "$110" on
    # some frames.
    seen_n = {}
    for h in out:                       # only real dollar readings compete; a stray bare "2" must not
        if h["why"] != "screen_bare_number":
            seen_n[h["value"]] = seen_n.get(h["value"], 0) + h["frames"]
    # The reverse happens too: "$1o0" read as "$1", "$24.29" clipped to "$24.2". Whichever of two
    # prefix-related amounts is seen LESS often is the suspect one - unless both are on screen in
    # the same frame: "$10 leggings better than the $100 brand" is two real prices.
    at = {v: {t for t, _, x in sg if x["why"] != "screen_bare_number"} for v, sg in sightings.items()}
    for h in out:
        sv = "%g" % h["value"]
        for u, nu in seen_n.items():
            su = "%g" % u
            if h["conf"] != "high" or u == h["value"] or nu <= seen_n.get(h["value"], 0):
                continue
            if at.get(u, set()) & at.get(h["value"], set()):
                continue
            if (sv.startswith(su) or su.startswith(sv)) and sv != su:
                h["conf"], h["why"] = "low", "ocr_misread_of_%s" % su
    out.sort(key=lambda h: h["t0"])
    return out, " | ".join(dict.fromkeys(x for x in all_text if x))


# ---------------------------------------------------------------- per video ------
def review_key(vid, h):
    return "%s|%s|%s" % (vid, h["src"], fmt_money(h["value"]))


def ruling(review, vid, src, value):
    """A reviewer's verdict on one amount, else on every amount from that source ("<id>|screen|*": "no",
    for a shopping vlog whose shelf tags are prices of something else)."""
    return review.get("%s|%s|%s" % (vid, src, fmt_money(value))) or review.get("%s|%s|*" % (vid, src))


def decide(vid, hits, review):
    """-> (counted hits, undecided low hits)."""
    keep, pending = [], []
    for h in hits:
        if h["kind"] == "shipping":            # "free shipping over $45" is not a price
            continue
        if h["conf"] == "high":
            d = ruling(review, vid, h["src"], h["value"])
            if d == "no":                      # a reviewer can veto a high hit too (song lyric, etc.)
                continue
            if d and d.startswith("yes:"):     # a caption split over two frames: "twenty" / "three dollars"
                v = float(d[4:])
                h = dict(h, conf="reviewed", value=v, kind="comparison" if v >= 60 else "own", read_as=h["value"])
            keep.append(h)
        else:
            d = ruling(review, vid, h["src"], h["value"])
            if d is None:
                pending.append(h)
            elif d == "yes" or d.startswith("yes:"):
                # "yes:79" = a real price, but OCR misread the amount (e.g. "$79" read as "579")
                v = float(d.split(":", 1)[1]) if ":" in d else h["value"]
                kind = h["kind"] if h["kind"] == "discount" else ("comparison" if v >= 60 else "own")
                keep.append(dict(h, conf="reviewed", value=v, kind=kind, read_as=h["value"]))
    return keep, pending


def describe(h):
    span = "%.1f-%.1fs" % (h["t0"], h["t1"])
    tag = h["kind"] + (", caption" if h.get("caption") else "") + (", lulu" if h.get("lulu_near") else "")
    return "%s %s (%s) \"%s\"" % (span, fmt_money(h["value"]), tag, h["label"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--asr", required=True)
    ap.add_argument("--ocr", required=True)
    ap.add_argument("--ocr-dense", default=None)
    ap.add_argument("--review", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=700)
    ap.add_argument("--partial", action="store_true", help="skip videos whose ASR/OCR is not done yet")
    a = ap.parse_args()

    rows = [r for r in json.load(open(a.manifest, encoding="utf-8")) if r.get("have")][:a.top]
    review = json.load(open(a.review, encoding="utf-8")) if a.review and os.path.exists(a.review) else {}
    os.makedirs(a.out, exist_ok=True)

    vids, pend_all, windows = [], [], {}
    for pos, r in enumerate(rows, 1):
        vid = str(r["id"])
        pa, po = os.path.join(a.asr, vid + ".json"), os.path.join(a.ocr, vid + ".json")
        if not (os.path.exists(pa) and os.path.exists(po)):
            if a.partial:
                continue
            raise SystemExit("missing ASR or OCR for %s - run the earlier stages first" % vid)
        asr = json.load(open(pa, encoding="utf-8"))
        docs = [json.load(open(po, encoding="utf-8"))]
        pd = os.path.join(a.ocr_dense, vid + ".json") if a.ocr_dense else None
        if pd and os.path.exists(pd):
            docs.append(json.load(open(pd, encoding="utf-8")))
        dur = float(r.get("seconds") or asr.get("audio_seconds") or 0)

        ah, transcript = audio_hits(asr)
        sh, screen_text = screen_hits(docs)
        a_keep, a_pend = decide(vid, ah, review)
        s_keep, s_pend = decide(vid, sh, review)
        # review.json "_add": prices the first pass missed and a reviewer confirmed (price_verify.py
        # surfaces them from the second-opinion passes). Each carries its evidence in "note".
        for x in (review.get("_add") or []):
            if str(x.get("id")) != vid:
                continue
            v = float(x["value"])
            h = {"src": x["src"], "value": v, "conf": "reviewed", "why": "manual_add",
                 "kind": x.get("kind") or ("comparison" if v >= 60 else "own"),
                 "t0": float(x["t0"]), "t1": float(x.get("t1", x["t0"])),
                 "label": x.get("label") or fmt_money(v), "context": x.get("context", ""),
                 "note": x.get("note", ""), "lulu_near": PR.lulu_in(x.get("context", ""))}
            (a_keep if x["src"] == "audio" else s_keep).append(h)
        for h in s_keep:                       # written while the same amount is being said = caption
            h["caption"] = any(abs(x["value"] - h["value"]) < 0.01 and x["t0"] - 1.5 <= h["t1"] and h["t0"] <= x["t1"] + 1.5
                               for x in a_keep)
        has_a, has_s = bool(a_keep), bool(s_keep)
        bucket = "both" if has_a and has_s else "audio_only" if has_a else "screen_only" if has_s else "none"
        counted = sorted(a_keep + s_keep, key=lambda h: h["t0"])
        first = counted[0]["t0"] if counted else None
        kinds = sorted({h["kind"] for h in counted})

        # dense OCR windows: around every screen sighting (exact on/off) and every spoken amount
        # (fast captions), including the undecided low ones
        w = [[max(0, h["t0"] - 1.25), h["t1"] + 1.25] for h in sh] + \
            [[max(0, h["t0"] - 0.75), h["t1"] + 1.5] for h in ah]
        if w:
            w.sort()
            merged = [w[0]]
            for x, y in w[1:]:
                if x <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], y)
                else:
                    merged.append([x, y])
            windows[vid] = [[round(x, 2), round(min(y, dur + 0.1) if dur else y, 2)] for x, y in merged]

        for h in a_pend + s_pend:
            pend_all.append(dict(h, id=vid, rank=pos, key=review_key(vid, h)))

        vids.append({
            "pos": pos, "rank": r["rank"], "kalo_rank": r.get("kalo_rank"), "batch": r.get("batch"), "id": vid,
            "url": "https://www.tiktok.com/@x/video/%s" % vid,
            "revenue": r.get("revenue"), "revenue_usd": money(r.get("revenue")),
            "sales": money(r.get("sale")), "views": money(r.get("views")),
            "seconds": round(dur, 1), "created": r.get("create_time"), "is_ad": r.get("ad"),
            "description": r.get("description") or "",
            "bucket": bucket,
            "audio_mentions": a_keep, "screen_mentions": s_keep,
            "first_price_s": first, "first_price_pct": round(100 * first / dur, 1) if (first is not None and dur) else None,
            "price_kinds": kinds,
            "says_lulu": PR.lulu_in(transcript), "shows_lulu": PR.lulu_in(screen_text),
            "percent_off": sorted(set(PR.percent_off(transcript) + PR.percent_off(screen_text))),
            "price_talk": sorted(set(PR.price_talk(transcript) + PR.price_talk(screen_text))),
            "pending_review": len(a_pend) + len(s_pend),
            "language": asr.get("language"),
            "transcript": transcript.strip(),
            "screen_text": screen_text[:1500],
        })

    json.dump(vids, open(os.path.join(a.out, "price_study.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(pend_all, open(os.path.join(a.out, "review_candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(windows, open(os.path.join(a.out, "dense_windows.json"), "w", encoding="utf-8"), indent=0)
    write_csv(vids, os.path.join(a.out, "price_study.csv"))
    summ = summarize(vids)
    summ["window"] = rows[0].get("window") if rows else None      # stamped by kalo_list.js
    json.dump(summ, open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8"), indent=1)
    write_xlsx(vids, summ, os.path.join(a.out, "price_study.xlsx"))
    print_summary(summ, len(pend_all))
    return 0


# ---------------------------------------------------------------- outputs --------
COLS = ["pos", "rank", "bucket", "revenue", "revenue_usd", "sales", "views", "seconds", "first_price_s",
        "first_price_pct", "price_kinds", "audio", "screen", "says_lulu", "shows_lulu", "percent_off", "price_talk",
        "pending_review", "url", "id", "created", "batch", "is_ad", "language", "description", "transcript"]


def flat(v):
    d = dict(v)
    d["audio"] = " ; ".join(describe(h) for h in v["audio_mentions"])
    d["screen"] = " ; ".join(describe(h) for h in v["screen_mentions"])
    d["price_kinds"] = ",".join(v["price_kinds"])
    d["percent_off"] = ",".join("%d%%" % p for p in v["percent_off"])
    d["price_talk"] = ", ".join(v["price_talk"])
    return d


def write_csv(vids, path):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        for v in vids:
            w.writerow(flat(v))


def stats(group, total_gmv):
    gm = [v["revenue_usd"] for v in group]
    vw = [v["views"] for v in group]
    return {"videos": len(group), "gmv": round(sum(gm), 2),
            "gmv_share": round(100 * sum(gm) / total_gmv, 1) if total_gmv else 0,
            "median_gmv": round(statistics.median(gm), 2) if gm else 0,
            "mean_gmv": round(sum(gm) / len(gm), 2) if gm else 0,
            "median_views": int(statistics.median(vw)) if vw else 0,
            "gmv_per_1k_views": round(1000 * sum(gm) / sum(vw), 2) if sum(vw) else 0}


def summarize(vids):
    out = {"n": len(vids), "tiers": {}}
    for label, n in (("top_100", 100), ("top_400", 400), ("top_700", 700), ("all", len(vids))):
        if label != "all" and n >= len(vids):
            continue
        grp = [v for v in vids if v["pos"] <= n]
        tot = sum(v["revenue_usd"] for v in grp)
        tier = {"videos": len(grp), "gmv": round(tot, 2), "buckets": {}}
        for b in BUCKETS:
            g = [v for v in grp if v["bucket"] == b]
            tier["buckets"][b] = dict(stats(g, tot), share=round(100 * len(g) / len(grp), 1) if grp else 0)
        out["tiers"][label] = tier
    # GMV is so concentrated that the tiers hide the head: the top 10 alone can be half of it.
    allg = sum(v["revenue_usd"] for v in vids)
    out["bands"] = []
    for lo, hi in ((1, 10), (11, 25), (26, 50), (51, 100), (101, 400), (401, 700), (701, len(vids))):
        grp = [v for v in vids if lo <= v["pos"] <= hi]
        if not grp:
            continue
        cnt = {bk: sum(1 for v in grp if v["bucket"] == bk) for bk in BUCKETS}
        out["bands"].append({"ranks": "%d-%d" % (lo, min(hi, len(vids))), "videos": len(grp),
                             "gmv_share": round(100 * sum(v["revenue_usd"] for v in grp) / allg, 1) if allg else 0,
                             "with_price": len(grp) - cnt["none"],
                             "with_price_share": round(100 * (len(grp) - cnt["none"]) / len(grp), 1),
                             "buckets": cnt})
    priced = [v for v in vids if v["bucket"] != "none"]
    tot = sum(v["revenue_usd"] for v in vids)
    kinds = {}
    for k in ("own", "comparison", "discount"):
        g = [v for v in priced if k in v["price_kinds"]]
        kinds[k] = stats(g, tot)
    out["price_kinds"] = kinds
    timing = {"0-3s (hook)": 0, "3-10s": 0, "10s+": 0}
    for v in priced:
        t = v["first_price_s"]
        timing["0-3s (hook)" if t < 3 else "3-10s" if t < 10 else "10s+"] += 1
    out["first_price_timing"] = timing
    cap = [v for v in vids if v["bucket"] == "both"]
    out["both_caption_only"] = sum(1 for v in cap if v["screen_mentions"] and all(h.get("caption") for h in v["screen_mentions"]))
    lulu = [v for v in vids if v["says_lulu"] or v["shows_lulu"]]
    out["lulu_named"] = stats(lulu, tot)
    out["lulu_named_by_bucket"] = {b: sum(1 for v in lulu if v["bucket"] == b) for b in BUCKETS}
    nn = [v for v in vids if v["bucket"] == "none"]
    talk = [v for v in nn if v["price_talk"]]
    out["none_with_price_talk"] = dict(stats(talk, tot), of_none=len(nn))
    return out


def print_summary(s, pending):
    print("\n=== price study: %d videos ===" % s["n"])
    for tier, d in s["tiers"].items():
        print("\n%s  (%d videos, GMV $%s)" % (tier, d["videos"], format(int(d["gmv"]), ",")))
        for b in BUCKETS:
            x = d["buckets"][b]
            print("  %-12s %4d  %5.1f%% of videos  %5.1f%% of GMV  median $%-9s  $/1k views %s" % (
                b, x["videos"], x["share"], x["gmv_share"], x["median_gmv"], x["gmv_per_1k_views"]))
    print("\nby rank band:")
    for x in s["bands"]:
        print("  %-8s %4d videos  %5.1f%% of GMV  states a price: %3d (%2.0f%%)  %s" % (
            x["ranks"], x["videos"], x["gmv_share"], x["with_price"], x["with_price_share"], x["buckets"]))
    print("\nprice kinds:", {k: v["videos"] for k, v in s["price_kinds"].items()})
    print("first price at:", s["first_price_timing"])
    print("'both' where the on-screen price is only a caption of speech:", s["both_caption_only"])
    print("'none' videos that still talk price without a number: %d of %d" % (
        s["none_with_price_talk"]["videos"], s["none_with_price_talk"]["of_none"]))
    print("pending low-confidence hits awaiting review:", pending)


def write_xlsx(vids, summ, path):
    try:
        from openpyxl import Workbook
        from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl not available - skipped xlsx (run with the video-edit venv)")
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    bold = Font(bold=True)
    head = PatternFill("solid", fgColor="EEEEEE")
    r = 1
    ws.cell(r, 1, "Price mentions in the top %d videos for this product (Kalodata, %s)" % (summ["n"], summ.get("window") or "window not recorded")).font = Font(bold=True, size=13)
    r += 2
    for tier, d in summ["tiers"].items():
        ws.cell(r, 1, "%s - %d videos, GMV $%s" % (tier.replace("_", " "), d["videos"], format(int(d["gmv"]), ","))).font = bold
        r += 1
        hdr = ["Bucket", "Videos", "% of videos", "GMV", "% of GMV", "Median GMV", "Mean GMV", "Median views", "GMV per 1k views"]
        for c, h in enumerate(hdr, 1):
            x = ws.cell(r, c, h)
            x.font, x.fill = bold, head
        r += 1
        for b in BUCKETS:
            x = d["buckets"][b]
            for c, val in enumerate([BUCKET_LABEL[b], x["videos"], x["share"] / 100, x["gmv"], x["gmv_share"] / 100,
                                     x["median_gmv"], x["mean_gmv"], x["median_views"], x["gmv_per_1k_views"]], 1):
                cell = ws.cell(r, c, val)
                if c in (3, 5):
                    cell.number_format = "0.0%"
                if c in (4, 6, 7, 9):
                    cell.number_format = "$#,##0.00"
                if c == 8:
                    cell.number_format = "#,##0"
            r += 1
        r += 1
    ws.cell(r, 1, "By GMV rank band (GMV is concentrated: read the top rows first)").font = bold
    r += 1
    hdr = ["Ranks", "Videos", "% of all GMV", "States a price", "% that state a price"] + [BUCKET_LABEL[b] for b in BUCKETS]
    for c, h in enumerate(hdr, 1):
        x = ws.cell(r, c, h)
        x.font, x.fill = bold, head
    r += 1
    for x in summ["bands"]:
        vals = [x["ranks"], x["videos"], x["gmv_share"] / 100, x["with_price"], x["with_price_share"] / 100] + [x["buckets"][b] for b in BUCKETS]
        for c, val in enumerate(vals, 1):
            cell = ws.cell(r, c, val)
            if c in (3, 5):
                cell.number_format = "0.0%"
        r += 1
    r += 1
    ws.cell(r, 1, "Which price is said (a video can do several)").font = bold
    r += 1
    for k, lab in (("own", "This product's price (under $60)"), ("comparison", "The name-brand price ($60+, e.g. Lululemon)"), ("discount", "A dollar discount ($X off)")):
        x = summ["price_kinds"][k]
        ws.cell(r, 1, lab)
        ws.cell(r, 2, x["videos"])
        ws.cell(r, 4, x["gmv"]).number_format = "$#,##0.00"
        r += 1
    r += 1
    ws.cell(r, 1, "When the first price appears").font = bold
    r += 1
    for k, n in summ["first_price_timing"].items():
        ws.cell(r, 1, k)
        ws.cell(r, 2, n)
        r += 1
    r += 1
    ws.cell(r, 1, "'Both' videos whose on-screen price is only a caption of the spoken one")
    ws.cell(r, 2, summ["both_caption_only"])
    r += 1
    ws.cell(r, 1, "Videos that name Lululemon / 'lulu' / Align (speech or screen)")
    ws.cell(r, 2, summ["lulu_named"]["videos"])
    r += 1
    ws.cell(r, 1, "'No price' videos that still sell on price without a number")
    ws.cell(r, 2, "%d of %d" % (summ["none_with_price_talk"]["videos"], summ["none_with_price_talk"]["of_none"]))
    r += 2
    notes = [
        "A price = a money amount ($25, 25 dollars, twenty bucks, 10 dollas, $19.99). '70% off' is listed separately, not counted as a price.",
        "Speech: Whisper medium, word-level timestamps. Screen: PP-OCRv4 at 1 frame/s, then 4 frames/s around every hit and every spoken price.",
        "Times are seconds from the start of the video. Screen times run from the first to the last frame the amount was read on.",
        "'caption' = the amount is written on screen while it is being said (burned-in subtitles), so it counts as on-screen text.",
        "Not counted as a price: shipping thresholds ('free shipping over $45'), percentages ('70% off'), and price talk with no number ('a fraction of the price') - the last is its own column.",
        "GMV / views / sales are Kalodata's attribution to this one product, %s." % (summ.get("window") or "window not recorded"),
    ]
    for n in notes:
        ws.cell(r, 1, n).alignment = Alignment(wrap_text=False)
        r += 1
    ws.column_dimensions["A"].width = 58
    for c in range(2, 10):
        ws.column_dimensions[get_column_letter(c)].width = 15

    hdr = ["GMV rank", "Bucket", "GMV", "Views", "Sales", "Length (s)", "First price at (s)", "Price types",
           "Spoken price mentions (time, amount, words)", "On-screen price mentions (time, amount, text)",
           "Names lulu", "% off", "Price talk, no number", "TikTok link", "Video id", "Posted", "Transcript", "Batch"]
    widths = [9, 22, 12, 12, 9, 10, 12, 16, 60, 60, 10, 9, 30, 12, 21, 18, 90, 8]

    def sheet(name, group):
        s = wb.create_sheet(name)
        for c, h in enumerate(hdr, 1):
            x = s.cell(1, c, h)
            x.font, x.fill = bold, head
            s.column_dimensions[get_column_letter(c)].width = widths[c - 1]
        for i, v in enumerate(group, 2):
            f = flat(v)
            vals = [v["pos"], BUCKET_LABEL[v["bucket"]], v["revenue_usd"], v["views"], v["sales"], v["seconds"],
                    v["first_price_s"], f["price_kinds"], f["audio"], f["screen"],
                    "yes" if (v["says_lulu"] or v["shows_lulu"]) else "", f["percent_off"], f["price_talk"], "open",
                    v["id"], v["created"], v["transcript"][:3000], v.get("batch")]
            for c, val in enumerate(vals, 1):
                # Whisper can emit control characters on speech it cannot follow; xlsx rejects them
                cell = s.cell(i, c, ILLEGAL_CHARACTERS_RE.sub("", val) if isinstance(val, str) else val)
                if c == 3:
                    cell.number_format = "$#,##0.00"
                if c in (4, 5):
                    cell.number_format = "#,##0"
            s.cell(i, 14).hyperlink = v["url"]
            s.cell(i, 14).font = Font(color="0563C1", underline="single")
        s.freeze_panes = "B2"
        s.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(hdr)), len(group) + 1)

    for b in BUCKETS:
        sheet(BUCKET_LABEL[b][:31], [v for v in vids if v["bucket"] == b])
    sheet("All videos", vids)
    wb.save(path)


if __name__ == "__main__":
    sys.exit(main())
