"""
price_verify.py - independent per-video check of the price study. Every video must pass every test.

The study's labels come from ONE transcript (Whisper medium, with VAD) and ONE on-screen read
(RapidOCR at 1 fps from t=0, plus 4 fps around hits). This script checks each label against
evidence the label was NOT built from:

  ASR-B  a second transcript by a different model (large-v3-turbo) with no VAD, so speech that
         VAD drops under music is still heard            (price_asr.py --model <turbo> --no-vad)
  OCR-B  a second on-screen read at the half-seconds the first pass skipped (1 fps from t=0.5),
         every frame read fresh                           (price_ocr.py scan --offset 0.5 --no-reuse)
  OCR-C  for videos with no on-screen price: about ten frames read by Windows' own OCR, an engine
         unrelated to RapidOCR, plus RapidOCR's low-confidence lines   (price_ocr_check.py)
  ASR-C  large-v3, beam 5, on a short window, only to break a tie between the first two models
  ASR-EN large-v3 translating to English, for videos either model heard in another language: the
         rules read only English and Spanish         (price_asr.py --translate-from <asr> <asr2>)
  a broad net that flags any number standing next to a currency word or "$" that no rule counted

Tests, per video (all must pass):
  T1 media             the file decodes, has a picture, and its length matches the list
  T2 speech coverage   both transcripts exist and span the whole audio track (or there is none)
  T3 screen coverage   on-screen text was read at least every 0.6 s, start to end (both passes)
  T4 label             the bucket follows from the counted mentions; nothing awaits review
  T5 spoken confirmed  every counted spoken price is heard again by ASR-B (or ASR-C breaks a tie)
  T6 no missed speech  if no price is counted in speech: ASR-B hears none, and no number sits
                       next to a currency word uncounted, in either transcript
  T7 screen confirmed  every counted on-screen price is read again: by OCR-B, or in 2+ frames
  T8 no missed screen  if no price is counted on screen: OCR-B and OCR-C read none, and no "$"+digit
                       text in any pass goes uncounted
  T9 timestamps        every mention lies inside the video; the first-price time is the earliest

A disagreement that a tiebreak cannot settle is "open" and fails its test until a person looks
and records a verdict in verify_review.json:
  {"<item key>": {"verdict": "ok", "note": "why the label stands"}}
  {"<item key>": {"verdict": "wrong", "note": "..."}}   -> fix the label (review.json "no" /
                                                          "_add"), re-classify, re-verify
Exit code 0 only when all videos pass.

Run with the video-edit venv (faster-whisper for the tiebreak, openpyxl for the workbook):
  python price_verify.py --media <media dir> [--report <dir>] [--tiebreak]
"""
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price_rules as PR      # noqa: E402
import price_classify as PC   # noqa: E402

TESTS = [
    ("T1", "media", "the file decodes, has a picture, and its length matches the list"),
    ("T2", "speech coverage", "both transcripts exist and span the whole audio track"),
    ("T3", "screen coverage", "on-screen text read at least every 0.6 s, start to end"),
    ("T4", "label", "the bucket follows from the counted mentions; nothing awaits review"),
    ("T5", "spoken confirmed", "every counted spoken price is heard again by a second model"),
    ("T6", "no missed speech", "no-spoken-price videos: a second model hears no price either"),
    ("T7", "screen confirmed", "every counted on-screen price is read again independently"),
    ("T8", "no missed screen", "no-on-screen-price videos: a second read finds no price either"),
    ("T9", "timestamps", "every mention lies inside the video; first price is the earliest"),
]
MAX_GAP = 0.6           # s between on-screen reads, both passes combined
DUR_TOL = 1.0           # s between probed length, list length and transcript length
ASR_WIN = 4.0           # s either side of a spoken mention to look for the same amount in ASR-B
SCR_WIN = 1.5           # s either side of a screen mention to look for it in OCR-B

# A currency word or "$" with a number near it that no rule counted is a possible miss.
CUR = re.compile(r"[$＄]|\b(?:dollars?|dollas?|dollaz|dolla|dollhairs?|bucks?|bones|cents?|usd|"
                 r"d[oó]lar(?:es)?|benjamins?)\b")
NUM = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
                 r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|"
                 r"forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|uno|dos|tres|cuatro|"
                 r"cinco|seis|siete|ocho|nueve|diez|veinte|treinta|cuarenta|cincuenta|cien|ciento)\b")
# Phrases with a currency word and a number-ish word that are not an amount.
EXPLAINED = re.compile(r"\b(?:hundreds|thousands) of (?:dollars|bucks)|\b(?:a|one) (?:million|thousand|"
                       r"hundred) dollars? (?:on|for) (?:one|a|some)|cents on the dollar|dollar (?:store|"
                       r"tree|general|sign)s?|\$\$+")


# Speech only: an amount with no currency word right after a price verb ("I paid 30 for these").
NUMW = (r"(?:\d{1,3}(?:[.,]\d{2})?|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|"
        r"three|four|five|six|seven|eight|nine))?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
        r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|a hundred|one hundred|diez|once|doce|"
        r"quince|veinte|treinta|cuarenta|cincuenta|cien)")
BARE = re.compile(r"\b(?:costs?|costing|cost me|paid|pay|paying|spent|spend|spending|priced at|price is|price was|"
                  r"on sale for|for only|for just|only|just|under|less than|as low as|marked down to|"
                  r"cuestan?|pagu[eé]|por solo|por menos de)"
                  r"\s+(?:like\s+|about\s+|around\s+|maybe\s+|literally\s+|over\s+)?(" + NUMW + r")\b"
                  r"(?!\s*(?:pairs?|colou?rs?|percent|%|times|years?|months?|days?|weeks?|hours?|minutes?|"
                  r"seconds?|pounds?|lbs?|inch|inches|feet|ft|foot|reviews?|people|of|items?|pieces?|sets?|"
                  r"packs?|leggings|sizes?|orders?|k\b|thousand|million|followers|views|likes|"
                  r"o'?clock|am|pm|a\.m|p\.m|more|left|['′]))")


def same_value(a, b):
    return abs(a - b) < 0.011 or (int(a) == int(b) and min(a, b) >= 1)


def spoken_numbers(asr):
    """(time, value) for every number token in a transcript, with or without a currency word.
    Turbo often writes "these are 12 right now" where medium writes "$12": same amount, same moment."""
    out = []
    for s in asr.get("segments") or []:
        for w in s.get("words") or []:
            tok = PR.norm(w["w"]).strip(" .,!?;:")
            m = re.fullmatch(r"\$?(\d{1,4}(?:[.,]\d{1,2})?)\$?", tok)
            v = PR._val(m.group(1)) if m else PR.spelled_to_int(tok) if re.fullmatch(r"[a-z]+", tok or "-") else None
            if v is None and tok in PR.ES_NUM:
                v = float(PR.ES_NUM[tok])
            if v:
                out.append((w["s"], float(v)))
    return out


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


# ---------------------------------------------------------------- media probe ----
def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                        "-of", "json", path], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return {"ok": False, "err": r.stderr.strip()[:200]}
    d = json.loads(r.stdout or "{}")
    kinds = [s.get("codec_type") for s in d.get("streams", [])]
    return {"ok": True, "duration": float(d.get("format", {}).get("duration") or 0),
            "video": "video" in kinds, "audio": "audio" in kinds}


# ---------------------------------------------------------------- tiebreak (ASR-C) --
class Tiebreak:
    """large-v3, beam 5, on a short window. Lazy: only loaded when a disagreement needs it."""

    def __init__(self, media, enabled):
        self.enabled, self.media, self.model = enabled, media, None
        self.dir = os.path.join(media, "asr3")
        os.makedirs(self.dir, exist_ok=True)

    def hits(self, vid, t0, t1):
        """-> (list of price hits in the window, text) or (None, reason)."""
        p = os.path.join(self.dir, vid + ".json")
        cache = load(p) or {}
        k = "%.2f-%.2f" % (t0, t1)
        if k not in cache:
            if not self.enabled:
                return None, "tiebreak not run (pass --tiebreak)"
            if self.model is None:
                import price_asr                     # sets the CUDA DLL path
                import torch  # noqa: F401
                from faster_whisper import WhisperModel
                self._load_audio = price_asr.load_audio
                self.model = WhisperModel("large-v3", device="cuda", compute_type="int8_float16")
            audio = self._load_audio(os.path.join(self.media, "videos", vid + ".mp4"))
            a, b = int(max(0, t0) * 16000), int(t1 * 16000)
            segs, _ = self.model.transcribe(audio[a:b], beam_size=5, vad_filter=False,
                                            condition_on_previous_text=False)
            cache[k] = " ".join(s.text.strip() for s in segs)
            json.dump(cache, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        text = cache[k]
        return [h for h in PR.scan(text, "audio") if h["kind"] != "shipping"], text


# ---------------------------------------------------------------- broad net -------
def net_text(text, src):
    """Currency tokens with a number within 25 chars that no rule turned into a hit."""
    t = PR.norm(text)
    t = EXPLAINED.sub(lambda m: " " * len(m.group(0)), t)
    covered = [h["span"] for h in PR.scan(t, src)]
    out = []
    for m in CUR.finditer(t):
        a, b = m.span()
        if any(x - 3 <= a and b <= y + 3 for x, y in covered):
            continue
        near = m.group(0).startswith("benjamin") or bool(NUM.search(t[max(0, a - 25):b + 25]))
        if near:
            out.append((m.group(0), t[max(0, a - 70):b + 70].strip()))
    if src == "audio":
        for m in BARE.finditer(t):
            a, b = m.span(1)
            if any(x - 3 <= a and b <= y + 3 for x, y in covered):
                continue
            if CUR.search(t[b:b + 12]):
                continue                      # a currency word follows: the currency net above sees it
            if m.group(1) in ("one", "1"):
                continue                      # "only one thing" is a count; a spoken $1 carries a currency word
            out.append(("bare:" + m.group(1), t[max(0, a - 70):b + 70].strip()))
    return out


def net_speech(asr):
    """Broad net over a transcript, segment pairs so a phrase split across segments is seen."""
    segs = asr.get("segments") or []
    out, seen = [], set()
    for i in range(len(segs)):
        pair = segs[i:i + 2]
        text = " ".join(s["text"] for s in pair)
        for tok, ctx in net_text(text, "audio"):
            k = ctx[:60]
            if k not in seen:
                seen.add(k)
                out.append({"t": pair[0]["start"], "token": tok, "context": ctx})
    return out


def net_screen(docs, review, vid):
    """'$' next to a digit on any frame where no rule produced a hit at all."""
    out, seen = [], set()
    for doc in docs:
        for f in doc["frames"]:
            items = f.get("items") or []
            txt = " ".join(it[4] for it in items)
            if not re.search(r"[$＄]\s?\S{0,1}\d|\d\s?[$＄]|\b(?:usd|d[oó]lar(?:es)?|dollars?)\b", txt, re.I):
                continue
            if PC.frame_hits(f):
                continue
            for tok, ctx in net_text(txt, "screen"):
                k = ctx[:50]
                if k not in seen:
                    seen.add(k)
                    out.append({"t": f["t"], "token": tok, "context": ctx})
    return out


# "$10" in a decorative font comes back as "SIO", "S1o", "$IO": only checked in OCR-C, where a hit is
# looked at rather than counted.
RE_C_FONT = re.compile(r"(?<![A-Za-z0-9])[S$]\s?([1IlO0oQ\d]{2,3})(?![A-Za-z0-9%])")


def ocr_c_hits(doc):
    """Every price-like reading in the third on-screen pass, one per amount: {value, t, text, how}."""
    best = {}
    for f in doc["frames"]:
        weak = [x[0] for x in f.get("weak") or []]
        for how, lines in (("win", f.get("win") or []), ("weak", weak)):
            for text, whole in [(x, True) for x in lines] + [(" ".join(p), False) for p in zip(lines, lines[1:])]:
                hits = PR.scan(text, "screen")
                shipping = {h["value"] for h in hits if h["kind"] == "shipping"}
                found = [h["value"] for h in hits if h["kind"] != "shipping"]
                for m in (RE_C_FONT.finditer(text) if whole else ()):
                    d = re.sub("[IlO0oQ]", lambda c: "1" if c.group(0) in "Il" else "0", m.group(1))
                    if d[0] != "0" and float(d) not in shipping:
                        found.append(float(d))
                for v in found:
                    best.setdefault(v, {"value": v, "t": f["t"], "text": text, "how": how, "n": 0})["n"] += 1
    return sorted(best.values(), key=lambda h: h["t"])


# ---------------------------------------------------------------- per video -------
def verify_video(v, media, rep_dir, review, adjud, tb, probes):
    vid, pos, bucket = v["id"], v["pos"], v["bucket"]
    dur = float(v["seconds"] or 0)
    res, items = {}, []
    vetoed = lambda src, value: PC.ruling(review, vid, src, value) == "no"

    def item(test, src, value, t, evidence, extra=None, tie=None):
        key = "%s|%s|%s|%s|%d" % (vid, test, src, PC.fmt_money(value) if value is not None else "-",
                                  int(round(t or 0)))
        it = {"key": key, "test": test, "id": vid, "pos": pos, "bucket": bucket, "src": src,
              "value": value, "t": round(t or 0, 2), "evidence": evidence}
        if extra:
            it.update(extra)
        if key in adjud:
            it["resolution"] = "adjudicated_" + adjud[key]["verdict"]
            it["note"] = adjud[key].get("note", "")
        elif tie is not None:
            it["resolution"], it["note"] = tie
        else:
            it["resolution"] = "open"
        items.append(it)
        return it

    def settle(test, ok, detail):
        bad = [i for i in items if i["test"] == test and i["resolution"] in ("open", "adjudicated_wrong")]
        if ok and not bad:
            res[test] = {"pass": True, "detail": detail}
        else:
            res[test] = {"pass": False, "detail": detail if not ok else
                         "%d unresolved: %s" % (len(bad), "; ".join(i["evidence"][:80] for i in bad[:3]))}

    # T1 media
    pr = probes.get(vid) or {}
    ok = pr.get("ok") and pr.get("video") and abs(pr.get("duration", 0) - dur) <= DUR_TOL and dur > 0
    settle("T1", bool(ok), "%.1fs, %s" % (pr.get("duration", 0), "audio" if pr.get("audio") else "no audio track")
           if pr.get("ok") else "ffprobe failed: %s" % pr.get("err"))

    # T2 speech coverage
    asr = load(os.path.join(media, "asr", vid + ".json"))
    asr2 = load(os.path.join(media, "asr2", vid + ".json"))
    other = sorted({d["language"] for d in (asr, asr2) if d and d.get("segments") and d.get("language") not in ("en", "es")})
    asr_en = load(os.path.join(media, "asr_en", vid + ".json")) if other else None
    if asr is None or asr2 is None:
        settle("T2", False, "missing %s" % ("ASR-A" if asr is None else "ASR-B"))
    elif other and asr_en is None:
        settle("T2", False, "heard as %s: needs the English translation pass" % ", ".join(other))
    elif not pr.get("audio"):
        settle("T2", True, "no audio track: nothing can be spoken")
    else:
        la, lb = asr.get("audio_seconds", 0), asr2.get("audio_seconds", 0)
        ok = abs(la - dur) <= DUR_TOL and abs(lb - dur) <= DUR_TOL and asr2.get("vad") is False
        settle("T2", ok, "audio %.1fs / %.1fs of %.1fs, ASR-B without VAD" % (la, lb, dur))

    # T3 screen coverage
    ocr = load(os.path.join(media, "ocr", vid + ".json"))
    ocr2 = load(os.path.join(media, "ocr2", vid + ".json"))
    dense = load(os.path.join(media, "ocr_dense", vid + ".json"))
    if ocr is None or ocr2 is None:
        settle("T3", False, "missing %s" % ("OCR-A" if ocr is None else "OCR-B"))
    else:
        ts = sorted({round(f["t"], 3) for d in (ocr, ocr2, dense) if d for f in d["frames"]})
        if not ts:
            settle("T3", False, "no frames read")
        else:
            gaps = [b - a for a, b in zip(ts, ts[1:])] + [ts[0], max(0.0, dur - ts[-1])]
            g = max(gaps)
            settle("T3", g <= MAX_GAP + 0.05, "%d frames read, longest gap %.2fs" % (len(ts), g))

    # T4 label
    am, sm = v["audio_mentions"], v["screen_mentions"]
    want = "both" if am and sm else "audio_only" if am else "screen_only" if sm else "none"
    settle("T4", want == bucket and not v.get("pending_review"),
           "%d spoken, %d on screen -> %s; %d pending" % (len(am), len(sm), want, v.get("pending_review") or 0))

    # ASR-B price hits (all confidences; shipping is never a price)
    b_hits = []
    if asr2 is not None:
        try:
            b_hits = [h for h in PC.audio_hits(asr2)[0] if h["kind"] != "shipping"]
        except AssertionError:
            b_hits = [dict(h, t0=0.0, t1=dur) for h in PR.scan(" ".join(s["text"] for s in asr2["segments"]), "audio")
                      if h["kind"] != "shipping"]

    # T5 spoken confirmed
    conf_n, bare_n = 0, 0
    b_nums = spoken_numbers(asr2) if asr2 is not None else []
    for m in (am if asr2 is not None else []):
        if m.get("conf") == "reviewed":
            conf_n += 1
            continue
        if any(same_value(h["value"], m["value"]) and abs(h["t0"] - m["t0"]) <= ASR_WIN for h in b_hits):
            conf_n += 1
            continue
        if any(same_value(v, m["value"]) and abs(t - m["t0"]) <= ASR_WIN for t, v in b_nums):
            conf_n += 1                    # same amount, same moment; ASR-B just wrote no currency word
            bare_n += 1
            continue
        c_hits, c_text = tb.hits(vid, m["t0"] - 5, m["t1"] + 5)
        tie = None
        if c_hits is not None and any(same_value(h["value"], m["value"]) for h in c_hits):
            tie = ("tiebreak", "ASR-C (large-v3) also hears %s: %s" % (PC.fmt_money(m["value"]), c_text[:120]))
        item("T5", "audio", m["value"], m["t0"], "ASR-A hears %s at %.1fs, ASR-B does not. A: \"%s\"" % (
            PC.fmt_money(m["value"]), m["t0"], m["context"][:140]),
            {"asr_c": c_text if c_hits is not None else None}, tie)
    if am and asr2 is None:
        settle("T5", False, "ASR-B not run yet")
    else:
        settle("T5", True, ("%d of %d spoken mentions heard by both models%s" % (
            conf_n, len(am), " (%d of them written without a currency word by ASR-B)" % bare_n if bare_n else ""))
            if am else "no spoken mention")

    # T6 no missed speech (only when the label says nothing priced was spoken)
    if not am and asr2 is None:
        settle("T6", False, "ASR-B not run yet")
    elif not am:
        for h in b_hits:
            if vetoed("audio", h["value"]):
                continue                              # the same amount was already judged not a price
            c_hits, c_text = tb.hits(vid, h["t0"] - 5, h["t1"] + 5)
            tie = None
            if c_hits is not None and not c_hits:
                tie = ("tiebreak", "only ASR-B hears it; ASR-C (large-v3) hears no price: %s" % c_text[:120])
            item("T6", "audio", h["value"], h["t0"], "ASR-B hears %s (%s) at %.1fs: \"%s\"" % (
                PC.fmt_money(h["value"]), h["conf"], h["t0"], h["context"][:140]),
                {"asr_c": c_text if c_hits is not None else None}, tie)
        for h in (PC.audio_hits(asr_en)[0] if asr_en else []):
            if h["kind"] != "shipping" and not vetoed("audio", h["value"]):
                item("T6", "audio", h["value"], h["t0"], "English translation (%s) has %s at %.1fs: \"%s\"" % (
                    ", ".join(other), PC.fmt_money(h["value"]), h["t0"], h["context"][:140]))
        for name, doc in (("A", asr), ("B", asr2), ("EN", asr_en)):
            for n in (net_speech(doc) if doc else []):
                item("T6", "audio", None, n["t"], "net (ASR-%s): '%s' next to a number, uncounted: \"%s\"" % (
                    name, n["token"], n["context"][:140]))
        settle("T6", asr2 is not None, "ASR-B and the broad net find no uncounted spoken price")
    else:
        res["T6"] = {"pass": True, "detail": "n/a: a spoken price is counted"}

    # OCR-B price hits
    o_hits = []
    if ocr2 is not None:
        o_hits = [h for h in PC.screen_hits([ocr2])[0] if h["kind"] != "shipping"]

    # T7 screen confirmed
    conf_n = 0
    for m in (sm if ocr2 is not None else []):
        if m.get("conf") == "reviewed" or m.get("frames", 1) >= 2:
            conf_n += 1
            continue
        if any(same_value(h["value"], m["value"]) and h["t0"] - SCR_WIN <= m["t1"] and m["t0"] <= h["t1"] + SCR_WIN
               for h in o_hits):
            conf_n += 1
            continue
        item("T7", "screen", m["value"], m["t0"], "read once at %.2fs, not by OCR-B: \"%s\"" % (
            m.get("frame_t", m["t0"]), m["context"][:140]),
            {"frame_t": m.get("frame_t", m["t0"]), "box": m.get("box"), "context": m["context"], "t0": m["t0"]})
    if sm and ocr2 is None:
        settle("T7", False, "OCR-B not run yet")
    else:
        settle("T7", True, "%d of %d on-screen mentions read twice" % (conf_n, len(sm)) if sm else "no on-screen mention")

    # T8 no missed screen
    ocr3 = load(os.path.join(media, "ocr3", vid + ".json"))
    if not sm and (ocr2 is None or ocr3 is None):
        settle("T8", False, "%s not run yet" % ("OCR-B" if ocr2 is None else "OCR-C"))
    elif not sm:
        for h in ocr_c_hits(ocr3):
            if not vetoed("screen", h["value"]):
                item("T8", "screen", h["value"], h["t"], "OCR-C (%s) reads %s at %.2fs: \"%s\"" % (
                    h["how"], PC.fmt_money(h["value"]), h["t"], h["text"][:140]),
                    {"frame_t": h["t"], "context": h["text"], "t0": h["t"]})
        for h in o_hits:
            if vetoed("screen", h["value"]):
                continue
            item("T8", "screen", h["value"], h["t0"], "OCR-B reads %s (%s, %s) at %.2fs: \"%s\"" % (
                PC.fmt_money(h["value"]), h["conf"], h["why"], h.get("frame_t", h["t0"]), h["context"][:140]),
                {"frame_t": h.get("frame_t", h["t0"]), "box": h.get("box"), "context": h["context"], "t0": h["t0"]})
        off_topic = review.get(vid + "|screen|*") == "no"
        for n in ([] if off_topic else net_screen([d for d in (ocr, ocr2, dense) if d], review, vid)):
            item("T8", "screen", None, n["t"], "net: '%s' next to a digit, no rule hit: \"%s\"" % (
                n["token"], n["context"][:140]), {"frame_t": n["t"], "context": n["context"], "t0": n["t"]})
        settle("T8", True, "OCR-B, OCR-C and the broad net find no uncounted on-screen price")
    else:
        res["T8"] = {"pass": True, "detail": "n/a: an on-screen price is counted"}

    # T9 timestamps
    allm = am + sm
    bad = [m for m in allm if not (0 <= m["t0"] <= m["t1"] + 0.01 and m["t0"] <= dur + 0.5)]
    first = min((m["t0"] for m in allm), default=None)
    ok = not bad and ((first is None and v["first_price_s"] is None) or
                      (first is not None and v["first_price_s"] is not None and abs(first - v["first_price_s"]) < 0.01))
    settle("T9", ok, "first price %s" % ("%.2fs" % first if first is not None else "none"))

    return {"pos": pos, "id": vid, "bucket": bucket, "revenue_usd": v.get("revenue_usd"), "url": v.get("url"),
            "tests": res, "pass": all(r["pass"] for r in res.values()), "items": items}


# ---------------------------------------------------------------- outputs ---------
def write_xlsx(results, path):
    from openpyxl import Workbook
    from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
    from openpyxl.styles import Font, PatternFill
    clean = lambda s: ILLEGAL_CHARACTERS_RE.sub("", s or "")     # Whisper can emit control characters
    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    bold, head = Font(bold=True), PatternFill("solid", fgColor="EEEEEE")
    red, green = PatternFill("solid", fgColor="F8D7DA"), PatternFill("solid", fgColor="D4EDDA")
    n_ok = sum(r["pass"] for r in results)
    ws.append(["Price study verification: %d of %d videos pass every test" % (n_ok, len(results))])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([])
    ws.append(["Test", "What it checks"] + PC.BUCKETS + ["All"])
    for c in ws[3]:
        c.font, c.fill = bold, head
    for t, name, what in TESTS:
        row = ["%s %s" % (t, name), what]
        for b in PC.BUCKETS + [None]:
            grp = [r for r in results if b is None or r["bucket"] == b]
            row.append("%d / %d" % (sum(r["tests"][t]["pass"] for r in grp), len(grp)))
        ws.append(row)
    ws.append([])
    items = [i for r in results for i in r["items"]]
    ws.append(["Disagreements between the passes", len(items)])
    for k in ("tiebreak", "adjudicated_ok", "adjudicated_wrong", "open"):
        ws.append(["  " + k.replace("_", " "), sum(1 for i in items if i["resolution"] == k)])
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 26, 70

    ws = wb.create_sheet("Per video")
    hdr = ["GMV rank", "Bucket", "GMV", "Verdict"] + [t for t, _, _ in TESTS] + ["Failed test detail", "TikTok link", "Video id"]
    ws.append(hdr)
    for c in ws[1]:
        c.font, c.fill = bold, head
    for r in results:
        fails = ["%s: %s" % (t, r["tests"][t]["detail"]) for t, _, _ in TESTS if not r["tests"][t]["pass"]]
        ws.append([r["pos"], PC.BUCKET_LABEL[r["bucket"]], r["revenue_usd"], "PASS" if r["pass"] else "FAIL"] +
                  ["pass" if r["tests"][t]["pass"] else "FAIL" for t, _, _ in TESTS] +
                  [clean(" | ".join(fails)), r["url"], r["id"]])
        ws.cell(ws.max_row, 4).fill = green if r["pass"] else red
        ws.cell(ws.max_row, 3 + len(TESTS) + 3).hyperlink = r["url"]

    ws = wb.create_sheet("Disagreements")
    ws.append(["GMV rank", "Bucket", "Test", "Source", "Amount", "Time (s)", "What the second check saw",
               "Resolution", "Note", "Video id", "Key"])
    for c in ws[1]:
        c.font, c.fill = bold, head
    for i in sorted(items, key=lambda i: (i["pos"], i["t"])):
        ws.append([i["pos"], PC.BUCKET_LABEL[i["bucket"]], i["test"], i["src"],
                   PC.fmt_money(i["value"]) if i["value"] is not None else "", i["t"], clean(i["evidence"]),
                   i["resolution"].replace("_", " "), clean(i.get("note")), i["id"], i["key"]])
    ws.column_dimensions["G"].width, ws.column_dimensions["I"].width = 90, 70
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media", required=True, help="media dir: videos/ asr/ asr2/ ocr/ ocr2/ ocr_dense/ report/")
    ap.add_argument("--report", default=None, help="classifier output dir (default <media>/report)")
    ap.add_argument("--review", default=None, help="default <media>/review.json")
    ap.add_argument("--adjudications", default=None, help="default <media>/verify_review.json")
    ap.add_argument("--out", default=None, help="default <report>/verify")
    ap.add_argument("--tiebreak", action="store_true", help="run large-v3 on disputed windows (GPU)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rep = a.report or os.path.join(a.media, "report")
    out = a.out or os.path.join(rep, "verify")
    os.makedirs(out, exist_ok=True)
    vids = load(os.path.join(rep, "price_study.json"))
    review = load(a.review or os.path.join(a.media, "review.json")) or {}
    adjud = load(a.adjudications or os.path.join(a.media, "verify_review.json")) or {}

    pcache = os.path.join(a.media, "verify_probe.json")
    probes = load(pcache) or {}
    todo = [v["id"] for v in vids if v["id"] not in probes]
    if todo:
        with ThreadPoolExecutor(8) as ex:
            for vid, p in zip(todo, ex.map(lambda i: probe(os.path.join(a.media, "videos", i + ".mp4")), todo)):
                probes[vid] = p
        json.dump(probes, open(pcache, "w", encoding="utf-8"))

    tb = Tiebreak(a.media, a.tiebreak)
    results = [verify_video(v, a.media, rep, review, adjud, tb, probes) for v in vids]

    items = [i for r in results for i in r["items"]]
    json.dump(results, open(os.path.join(out, "verify_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    openi = [i for i in items if i["resolution"] in ("open", "adjudicated_wrong")]
    json.dump(openi, open(os.path.join(out, "open_items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # open on-screen items in the shape price_review_sheets.py draws
    sheets = [dict(i, rank=i["pos"], t0=i.get("t0", i["t"]), value=i["value"] if i["value"] is not None else 0,
                   context=i.get("context") or i["evidence"]) for i in openi if i["src"] == "screen"]
    json.dump(sheets, open(os.path.join(out, "open_screen_items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    try:
        write_xlsx(results, os.path.join(out, "verification.xlsx"))
    except ImportError:
        print("openpyxl missing: skipped verification.xlsx")

    n_ok = sum(r["pass"] for r in results)
    print("=== verification: %d of %d videos pass every test ===" % (n_ok, len(results)))
    print("%-22s %s" % ("test", "  ".join("%-12s" % b for b in PC.BUCKETS + ["all"])))
    for t, name, _ in TESTS:
        cells = []
        for b in PC.BUCKETS + [None]:
            grp = [r for r in results if b is None or r["bucket"] == b]
            cells.append("%-12s" % ("%d/%d" % (sum(r["tests"][t]["pass"] for r in grp), len(grp))))
        print("%-22s %s" % ("%s %s" % (t, name), "  ".join(cells)))
    print("disagreements: %d  (tiebreak %d, adjudicated ok %d, adjudicated wrong %d, open %d)" % (
        len(items), *[sum(1 for i in items if i["resolution"] == k)
                      for k in ("tiebreak", "adjudicated_ok", "adjudicated_wrong", "open")]))
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
