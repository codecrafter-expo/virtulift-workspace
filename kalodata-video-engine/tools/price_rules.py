"""
price_rules.py - what counts as "mentioning a price", shared by speech and on-screen text.

A price mention is a MONEY AMOUNT: "$25", "25 dollars", "twenty bucks", "10 dollas", "$19.99",
"19.99". Percentages ("70% off", "100% recommend") are not prices; they are recorded separately
as percent-off offers when followed by "off".

Each hit carries a confidence:
  high - currency marker present ($, dollars, bucks, dollas, usd, cents) or an x.99-style decimal
  low  - plausible but needs a human look: OCR "S25" (a misread $), a bare "$1".."$4" from speech
         (Whisper's habit with "a dollar"/a truncated "$19.95"), or a number right after a price
         word with no currency ("they were only 20").
Only high hits, plus low hits a reviewer confirmed (review.json), count toward the buckets.

Each hit is also typed, because "says the price" and "says Lululemon's price" are different
tactics:
  discount   - followed by "off" ("$10 off")
  comparison - >= $60, the name-brand price being compared against (Align is $98-$128)
  own        - everything else (the dupe's price, "under $30", "$12")

  python price_rules.py     # runs the self-test
"""
import re

# --- spelled-out numbers -------------------------------------------------------------------
UNITS = {"zero": 0, "one": 1, "a": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60,
        "seventy": 70, "eighty": 80, "ninety": 90}
NUM_WORD = r"(?:%s)" % "|".join(sorted(list(UNITS) + list(TENS) + ["hundred", "and"], key=len, reverse=True))

CUR_WORD = r"(?:dollars?|dollas?|dollaz|dolla|dollhairs?|bucks?|bones|usd|d[oó]lares|cents?)"   # "10 bones" = $10
PRICE_CTX = (r"(?:under|only|just|less\s+than|cost(?:s|ing)?|priced?|paid|pay|for\s+like|for\s+only|retail(?:s)?|was|were|"
             r"as\s+low\s+as|marked\s+down\s+to|"
             r"por\s+menos\s+de|menos\s+de|por\s+solo|a\s+solo|cuestan?|costaron|valen?)")   # es: "estan por menos de 10"
LULU = re.compile(r"\b(?:lulu\w*|lulul\w*|lululemon|lemon|aligns?|name[\s-]?brand|designer|expensive)\b")

NUM = r"\d{1,4}(?:[.,]\d{2})?"
RE_DOLLAR = re.compile(r"(?<![$.,])\$\s?(\d{1,4}(?:[.,]\d{1,2})?)(?!\d|[.,]\d|\s?%|\s?(?:lbs?|libras|pounds)\b)(?:\s?(k)\b)?")   # "$4.200" is a misread, not $4.20
# "100 y pico de dolares" / "100 and something dollars" = $100-odd
RE_SUFFIX = re.compile(r"(?<![\w.])(" + NUM + r")\s?(?:(?:y\s+pico\s+de|and\s+(?:something|change)|something|odd|ish|plus)\s+)?" + CUR_WORD + r"\b")
# "100 $" / "100$": sign after the number (non-US habit, and Whisper on Hindi/Nepali speech)
RE_SIGN_AFTER = re.compile(r"(?<![\w.$])(\d{1,4}(?:[.,]\d{2})?)\s?\$(?!\s?\d)")
RE_USD = re.compile(r"\busd\s?(" + NUM + r")\b")
# "an extra Benjamin" = a $100 bill. Only the singular with an article: "Benjamins" is vague.
RE_BENJAMIN = re.compile(r"\b(?:a|an|one|extra|single)\s+(?:extra\s+)?benjamin\b(?!s)")
# Spanish amounts spoken as words: "ciento y pico de dolares", "treinta y cinco dolares".
ES_NUM = {"uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
          "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15,
          "dieciseis": 16, "dieciséis": 16, "diecisiete": 17, "dieciocho": 18, "diecinueve": 19,
          "veinte": 20, "veintiuno": 21, "veintidos": 22, "veintidós": 22, "veintitres": 23, "veintitrés": 23,
          "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26, "veintiséis": 26, "veintisiete": 27,
          "veintiocho": 28, "veintinueve": 29, "treinta": 30, "cuarenta": 40, "cincuenta": 50,
          "sesenta": 60, "setenta": 70, "ochenta": 80, "noventa": 90, "cien": 100, "ciento": 100}
ES_WORD = r"(?:%s)" % "|".join(sorted(ES_NUM, key=len, reverse=True))
RE_ES_SPELLED = re.compile(r"\b(" + ES_WORD + r"(?:\s+(?:y\s+)?" + ES_WORD + r")*)\s+"
                           r"(?:y\s+(?:pico|algo)\s+(?:de\s+)?)?d[oó]lar(?:es)?\b")
RE_DECIMAL = re.compile(r"(?<![\w.$])(\d{1,3}\.(?:99|98|97|95|49))(?![\d%])")
RE_SPELLED = re.compile(r"\b((?:" + NUM_WORD + r")(?:[\s-]+(?:" + NUM_WORD + r"))*)\s+" + CUR_WORD + r"\b")
RE_OCR_S = re.compile(r"(?<![\w$])[sS](\d{2,3}(?:\.\d{2})?)(?![\d%a-z])")
# Decorative fonts: "under $10" read as "under S1o" or "under $i2". Letters stand in for digits.
RE_OCR_FONT = re.compile(r"\b(?:under|only|just|than|for)\s*[$s]\s?([1-9il|][\dilo|]{1,2})(?![a-z\d%])")
# TikTok Shop card "-61% $9.53 $24.29": the sale price's "$" is read as "s" but it sits right before
# another dollar amount, so it is unambiguous.
RE_OCR_S_CARD = re.compile(r"(?<![\w$])[sS](\d{1,3}\.\d{2})(?=\s*\$\d)")
RE_CTX_NUM = re.compile(r"\b" + PRICE_CTX + r"\s+(?:like\s+|about\s+|around\s+)?(\d{2,3}(?:\.\d{2})?)(?!\s?(?:%|percent|lbs?|pounds|k\b|\d|'|\"|inch|in\b|min|sec|hours?|days?|years?|times|x\b|pairs?|pack))")
RE_LULU_NUM = re.compile(r"\b(?:lulu\w*|lululemon|aligns?)\b(?:\s+\w+){0,3}?\s+(?:are|is|were|was|cost|costs)\s+(?:like\s+|about\s+)?(\d{2,3})\b(?!\s?(?:%|percent|\d))")
RE_PCT_OFF = re.compile(r"(\d{1,3})\s?(?:%|percent)\s*off\b")
RE_OFF_AFTER = re.compile(r"^\s*(?:off|discount)\b")
RE_SHIPPING = re.compile(r"(?:shipping|\w*ders?\s+(?:over|above)|free\s+ship|to\s+get\s+free)")   # "oders over": OCR
# Only a minimum spend is a shipping amount. "Under $12 + shipping" and "with shipping it's under $24" are prices.
RE_THRESHOLD = re.compile(r"(?:over|above|spend|m[aá]s\s+de)\s*$")
# Price talk with NO number: relative-price and value language. Not a price mention, but the
# report counts it, because a "no price" video can still be selling on price.
RE_PRICE_TALK = re.compile(r"\b(?:price[ds]?|pricey|cheap(?:er|est)?|affordable|expensive|overpriced|"
                           r"fraction of the (?:price|cost)|half the (?:price|cost)|cost(?:s|ing)?|"
                           r"budget|save (?:money|so much)|spending (?:way )?too much|paying for (?:a|the) logo|"
                           r"for less|look for less|a steal|steal of a|price drop|on sale|how much|"
                           r"(?:hundreds|thousands) of dollars|(?:a |one )?(?:million|thousand|hundred) dollars|"
                           r"cents on the dollar|buckaroos|precios?|barat[oa]s?|econ[oó]mic[oa]s?|cuestan?|ofertas?)\b|\${2,}")
# A bare number on screen next to price words: OCR often reads "$79" as "579" or drops the "$".
RE_SCREEN_BARE = re.compile(r"(?<![\w.$'/:])(\d{2,3})(?:\.\d{2})?(?![\w%'\"/:]|\.\d|\s?(?:lbs?|ibs|pounds|k\b|inch|in\b|x\b|pack|pairs?|colou?rs?|sold|reviews?|stars?|of\b|%))")
# "5'3 155" / "5'4″ 112": a number right after a height is a weight, not a price.
RE_AFTER_HEIGHT = re.compile(r"\d\s?['′]\s?\d{1,2}\s?[\"″]?\s*$")
RE_SCREEN_PRICE_WORDS = re.compile(r"\b(?:lulu\w*|lululemon|aligns?|price|priced|pant|legging|dupe|sale|cost|retail|was|now|only|for)\b")


def spelled_to_int(phrase):
    """'twenty five' -> 25, 'a hundred and twenty' -> 120, 'nineteen ninety nine' -> 19.99.

    Price speech says x.99 as two numbers, so a second group (a tens word after a complete
    number, or a unit after a unit) is read as cents rather than added on.
    """
    toks = [t for t in re.split(r"[\s-]+", phrase.strip()) if t and t != "and"]
    if not toks:
        return None
    groups, cur, last = [], 0, None
    for t in toks:
        if t in UNITS:
            if last in ("unit",) or (last == "tens" and cur % 10):
                groups.append(cur)
                cur = 0
            cur += UNITS[t]
            last = "unit"
        elif t in TENS:
            if last in ("unit", "tens") and cur:
                groups.append(cur)
                cur = 0
            cur += TENS[t]
            last = "tens"
        elif t == "hundred":
            cur = (cur or 1) * 100
            last = "hundred"
        else:
            return None
    groups.append(cur)
    if len(groups) == 1:
        return groups[0] or None
    if len(groups) == 2 and groups[1] < 100:
        return groups[0] + groups[1] / 100.0
    return None


def spanish_to_num(phrase):
    """'ciento treinta y cinco' -> 135; 'nueve noventa y nueve' -> 9.99 (a unit, then cents)."""
    vals = [ES_NUM[w] for w in re.split(r"\s+", phrase.strip()) if w in ES_NUM]
    if not vals:
        return None
    if len(vals) >= 2 and vals[0] < 10 and vals[1] >= 10 and sum(vals[1:]) < 100:
        return vals[0] + sum(vals[1:]) / 100.0
    return float(sum(vals))


def _val(s):
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def norm(text):
    t = text.lower().replace("’", "'").replace("‘", "'").replace("＄", "$")
    t = t.replace("“", '"').replace("”", '"')        # OCR gives curly quotes on heights: 5'2"
    t = re.sub(r"\$\d[\do]{1,3}(?![a-z\d])", lambda m: m.group(0).replace("o", "0"), t)   # OCR: "$1o0" = "$100"
    return re.sub(r"\s+", " ", t)


def scan(text, source):
    """source: 'audio' or 'screen'. -> list of hits {value, label, conf, why, kind, span}."""
    t = norm(text)
    hits, taken = [], []

    def add(m, grp, value, conf, why):
        a, b = m.span(grp)
        if value is None or any(a < y and x < b for x, y in taken):
            return
        if value <= 0 or value > 2000:
            return
        if "cent" in t[m.start():m.end()] and re.match(r"\s*on the dollar", t[m.end():]):
            return                             # "four cents on the dollar": a ratio idiom, not an amount
        taken.append((m.start(), m.end()))
        tail = t[m.end():m.end() + 12]
        head = t[max(0, m.start() - 28):m.start()]
        if RE_THRESHOLD.search(head) and (RE_SHIPPING.search(head) or RE_SHIPPING.search(tail)):
            kind = "shipping"                  # "free shipping on orders over $45": not a price
        elif RE_OFF_AFTER.match(tail):
            kind = "discount"
        else:
            kind = "comparison" if value >= 60 else "own"
        hits.append({"value": round(value, 2), "label": t[m.start():m.end()].strip(),
                     "conf": conf, "why": why, "kind": kind, "span": (m.start(), m.end())})

    for m in RE_DOLLAR.finditer(t):
        v = _val(m.group(1))
        if v is not None and m.group(2):
            v *= 1000
        conf = "high"
        if v is not None and v < 5 and not re.search(r"[.,]\d\d$", m.group(1)):
            conf = "low"     # speech: Whisper's "a dollar" / a clipped "$19.95"; screen: "$1o0" read as "$1"
        add(m, 0, v, conf, "dollar_sign")
    for m in RE_SUFFIX.finditer(t):
        v = _val(m.group(1))
        if "cent" in m.group(0) and v is not None:
            v = v / 100.0
        add(m, 0, v, "high", "currency_word")
    for m in RE_SIGN_AFTER.finditer(t):
        add(m, 0, _val(m.group(1)), "high" if source == "audio" else "low", "dollar_sign_after")
    for m in RE_BENJAMIN.finditer(t):
        add(m, 0, 100.0, "high", "slang_benjamin")
    for m in RE_USD.finditer(t):
        add(m, 0, _val(m.group(1)), "high", "usd")
    for m in RE_SPELLED.finditer(t):
        v = spelled_to_int(m.group(1))
        if v is not None and "cent" in m.group(0):
            v = v / 100.0
        if v is not None and m.group(1).strip() in ("a", "one") and source == "audio":
            add(m, 0, v, "low", "spelled_one")   # "a dollar", "one buck" - usually idiom
        else:
            add(m, 0, v, "high", "spelled")
    for m in RE_ES_SPELLED.finditer(t):
        add(m, 0, spanish_to_num(m.group(1)), "high", "spelled_es")
    for m in RE_DECIMAL.finditer(t):
        add(m, 0, _val(m.group(1)), "high", "x99_decimal")
    if source == "screen":
        for m in RE_OCR_S_CARD.finditer(t):
            add(m, 0, _val(m.group(1)), "high", "ocr_S_shop_card")
        for m in RE_OCR_FONT.finditer(t):
            add(m, 0, _val(m.group(1).translate(str.maketrans("ilo|", "1101"))), "low", "ocr_font")
        for m in RE_OCR_S.finditer(t):
            add(m, 0, _val(m.group(1)), "low", "ocr_S_for_$")
    for m in RE_CTX_NUM.finditer(t):
        add(m, 0, _val(m.group(1)), "low", "price_word_number")
    for m in RE_LULU_NUM.finditer(t):
        add(m, 1, _val(m.group(1)), "low", "lulu_number")
    return hits


def price_talk(text):
    return sorted({m.group(0) for m in RE_PRICE_TALK.finditer(norm(text))})


def screen_bare_numbers(text):
    """Low-confidence screen candidates: bare 2-3 digit numbers in a frame that also carries
    price words. Each needs a look at the frame before it can count."""
    t = norm(text)
    if not RE_SCREEN_PRICE_WORDS.search(t):
        return []
    return [{"value": float(m.group(1)), "label": t[max(0, m.start() - 12):m.end() + 6].strip(),
             "span": m.span(), "conf": "low", "why": "screen_bare_number",
             "kind": "comparison" if float(m.group(1)) >= 60 else "own"}
            for m in RE_SCREEN_BARE.finditer(t)
            if not m.group(1).startswith("0")
            and not RE_AFTER_HEIGHT.search(t[max(0, m.start() - 8):m.start()])]


def percent_off(text):
    return [int(m.group(1)) for m in RE_PCT_OFF.finditer(norm(text))]


def lulu_in(text):
    return bool(LULU.search(norm(text)))


def _selftest():
    cases = [
        ("stop buying the $100 ones", "screen", [(100, "high", "comparison")]),
        ("lulu for 10 dollas", "screen", [(10, "high", "own")]),
        ("I've seen them go as low as like $12.", "audio", [(12, "high", "own")]),
        ("they're twenty-five bucks", "audio", [(25, "high", "own")]),
        ("a hundred and twenty eight dollars for lulus", "audio", [(128, "high", "comparison")]),
        ("only $19.99 right now", "audio", [(19.99, "high", "own")]),
        ("get $10 off with my code", "audio", [(10, "high", "discount")]),
        ("100% recommend", "audio", []),
        ("talla S$135 libras", "audio", []),                  # "S, 135 libras": her weight
        ("stop buying $1o0 ones", "screen", [(100, "high", "comparison")]),
        ("LuLu for $1o??", "screen", [(10, "high", "own")]),
        ("$15off", "screen", [(15, "high", "discount")]),
        ("Under $12 + shipping", "screen", [(12, "high", "own")]),
        ("even with the shipping, it's under $24 total", "audio", [(24, "high", "own")]),
        ("They are uNDER S1o!!", "screen", [(10, "low", "own")]),
        ("They are uNDER Sio!!", "screen", [(10, "low", "own")]),
        ("und$i2 + shipping", "screen", []),                  # too damaged: the verifier's net flags it
        ("only soil for sale", "screen", []),
        ("Size L | 160lbs |5'11\"", "screen", []),
        ("70% off today", "screen", []),
        ("S25 only", "screen", [(25, "low", "own")]),
        ("it was like a dollar more", "audio", [(1, "low", "own")]),
        ("these were only 20 and lulus are 98", "audio", [(20, "low", "own"), (98, "low", "comparison")]),
        ("I paid 30 for two pairs", "audio", [(30, "low", "own")]),
        ("I wore them for 10 hours", "audio", []),
        ("$5", "audio", [(5, "high", "own")]),
        ("$3", "audio", [(3, "low", "own")]),
        ("Size S 25 inseam", "screen", []),
        ("4.9 stars 10k sold", "screen", []),
        ("nineteen ninety nine dollars", "audio", [(19.99, "high", "own")]),
        ("ninety eight dollars", "audio", [(98, "high", "comparison")]),
        ("lulu for 10 dollas", "screen", [(10, "high", "own")]),
        ("$1.5k worth of leggings", "screen", [(1500, "high", "comparison")]),
        ("they're 15 bucks", "audio", [(15, "high", "own")]),
        ("less than 10 bones, check them out", "audio", [(10, "high", "own")]),
        ("lulu doop... for 10 dollhairs", "screen", [(10, "high", "own")]),
        ("the $128 aligns", "audio", [(128, "high", "comparison")]),
        ("Inder$12", "screen", [(12, "high", "own")]),                       # OCR dropped the space
        ("$9.76$24.29", "screen", [(9.76, "high", "own"), (24.29, "high", "own")]),
        ("me costaron 100 y pico de dólares", "audio", [(100, "high", "comparison")]),
        ("maile 100 $ samalai", "audio", [(100, "high", "comparison")]),
        ("size 12 $", "screen", [(12, "low", "own")]),
        ("5'3 155 Large", "screen", []),
        ("who has an extra Benjamin laying around", "audio", [(100, "high", "comparison")]),
        ("it's all about the Benjamins", "audio", []),
        ("me costaron ciento y pico de dólares", "audio", [(100, "high", "comparison")]),
        ("estan a treinta y cinco dólares", "audio", [(35, "high", "own")]),
        ("cuestan nueve noventa y nueve dólares", "audio", [(9.99, "high", "own")]),
        ("I get these four cents on the dollar", "audio", []),
        ("para el gimnasio están perfectas, están por menos de 10.", "audio", [(10, "low", "own")]),
        ("i've seen these leggings go as low as 12 and they literally", "audio", [(12, "low", "own")]),
    ]
    bad = 0
    for text, src, want in cases:
        got = sorted([(h["value"], h["conf"], h["kind"]) for h in scan(text, src)])
        ok = got == sorted([(float(v), c, k) for v, c, k in want])
        if not ok:
            bad += 1
        print("%s %-48s %s" % ("ok " if ok else "BAD", text[:48], got))
    assert percent_off("70% off today") == [70]
    assert [h["kind"] for h in scan("I will not spend $100 on a pair of leggings", "audio")] == ["comparison"]
    assert [h["kind"] for h in scan("you have to order over $45 to get free shipping", "audio")] == ["shipping"]
    assert [h["kind"] for h in scan("oders over $45.00)", "screen")] == ["shipping"]
    assert [h["kind"] for h in scan("over $45 to get free", "screen")] == ["shipping"]
    assert sorted(h["value"] for h in scan("-61% s9.53 $24.29", "screen")) == [9.53, 24.29]
    assert [(h["value"], h["conf"]) for h in scan("you're paying $1o0 for a tiny logo", "screen")] == [(100, "high")]
    assert [h["value"] for h in scan("60%$9.76 $4.200", "screen")] == [9.76]
    sh = scan("Free shipping on orders over $45.00 >", "screen")
    assert [h["kind"] for h in sh] == ["shipping"], sh
    assert price_talk("I'm confused because look at the price rn") == ["price"]
    assert price_talk("a fraction of the cost") == ["fraction of the cost"]
    assert [c["value"] for c in screen_bare_numbers('lululemon Align High-Rise Pant 28" 579 609')] == [579.0, 609.0]
    assert screen_bare_numbers("Size L | 160lbs |5'11") == []
    assert screen_bare_numbers("LEGGINGS VIRAL Pinned Lulu dup 10.9M") == []
    assert screen_bare_numbers("Can buy 10 of these for the price of 1 lulu") == []
    assert screen_bare_numbers("SMALL 5’2” 120LBS legit lulu dooparoo") == []
    assert screen_bare_numbers("better than lulu and 1/10 the price") == []
    print("%d/%d passed" % (len(cases) - bad, len(cases)))
    return bad


if __name__ == "__main__":
    raise SystemExit(1 if _selftest() else 0)
