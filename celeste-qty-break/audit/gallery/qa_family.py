"""QA for the "Shop the family" row (snippets/clx-pack-family.liquid) on both pack pages.

    python audit/gallery/qa_family.py              # dev theme 146164154419
    python audit/gallery/qa_family.py --live       # published theme, read-only
    python audit/gallery/qa_family.py --sync       # rewrite the snippet's GENERATED block from config/family.json
    python audit/gallery/qa_family.py --sync-check # just report whether they are in sync (no browser)

What it proves, and why each check exists:

  the row renders on BOTH pack pages          - the snippet only runs when pk_features contains 'family'
  every card links to the right handle        - a navigation row whose href is wrong is worse than no row
  the current card is NOT a link              - a self-link reads as a toggle; this row carries no state
  each price is that product's real price     - three different base prices, so no number may be hardcoded
  each offer label comes from offer_family    - custom.offer_primary_label is STALE on bootcut
  bootcut shows NO buy-2-get-1 label          - bootcut is a flat volume break and never gives a free unit
  bootcut is NOT marked sold out              - totalInventory -4 but policy CONTINUE, so it is still buyable
  no donor brand reaches the alt text         - all 140 bootcut alts contain "Halara"
  the row reflows at 390                      - 4 columns in the 584px desktop column, 2 in the 358px one
  the row sits under the buy box              - below .clx-pk, not beside it
  the snippet matches config/family.json      - the line-ups in clx-pack.liquid went stale exactly this way

Truth source: the Admin API, queried live in this run. The page is never allowed to be its own witness.
"""
import celeste_qa_ua  # noqa: F401  (CelesteQAbot on every store request - untagged runs count as shoppers)
import asyncio, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
ROOT = os.path.dirname(AUDIT)
sys.path.insert(0, AUDIT)
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))

CONFIG = os.path.join(ROOT, "config", "family.json")
SNIPPET = os.path.join(ROOT, "theme", "snippets", "clx-pack-family.liquid")
DATA = os.path.join(AUDIT, "data", "gallery")

BEGIN = "{%- comment -%} BEGIN GENERATED - source config/family.json - resync: python audit/gallery/qa_family.py --sync {%- endcomment -%}"
END = "{%- comment -%} END GENERATED {%- endcomment -%}"

LIVE = "--live" in sys.argv
SYNC = "--sync" in sys.argv
SYNC_CHECK = "--sync-check" in sys.argv
PAGES = [("pk_live" if LIVE else "pk", "ultrasculpt-high-rise-pocket-legging-packs"),
         ("pkp_live" if LIVE else "pkp", "ultrasculpt-plus-pocket-legging-packs")]


# --------------------------------------------------------------------------- config -> Liquid
def load_cfg():
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)


def _lq(s):
    """A value going into a single-quoted Liquid string. Liquid has no escape for ' inside '...',
    so an apostrophe becomes &rsquo; (the only field that has one is here_label)."""
    s = str(s).replace("'", "&rsquo;")
    for bad, why in (("~", "row delimiter"), ("|", "field delimiter"),
                     ("{%", "Liquid tag"), ("{{", "Liquid output")):
        if bad in s:
            raise SystemExit("config/family.json: %r contains %r (%s) - choose other wording" % (s, bad, why))
    return s


def offer_keys(cfg):
    return [k for k in cfg["offer_labels"] if not k.startswith("_")]


def gen_block(cfg):
    """The GENERATED block, byte for byte. Liquid cannot parse JSON, so the card list travels as a
    '~'-delimited string of '|'-delimited fields and the offer map as 'family=label' pairs."""
    cards = "~".join("|".join(_lq(c[k]) for k in ("key", "handle", "name", "length_note", "colour"))
                     for c in cfg["cards"])
    ks = offer_keys(cfg)
    for k in ks:
        for which in ("card", "full"):
            if "=" in cfg["offer_labels"][k][which]:
                raise SystemExit("offer_labels.%s.%s contains '=' - it is the map's own delimiter" % (k, which))
    lab_card = "~".join("%s=%s" % (k, _lq(cfg["offer_labels"][k]["card"])) for k in ks)
    lab_full = "~".join("%s=%s" % (k, _lq(cfg["offer_labels"][k]["full"])) for k in ks)
    L = [BEGIN,
         "{%%- assign fam_heading = '%s' -%%}" % _lq(cfg["heading"]),
         "{%%- assign fam_sub = '%s' -%%}" % _lq(cfg["sub"]),
         "{%%- assign fam_here = '%s' -%%}" % _lq(cfg["here_label"]),
         "{%%- assign fam_soldout = '%s' -%%}" % _lq(cfg["soldout_label"]),
         "{%%- assign fam_cards = '%s' | split: '~' -%%}" % cards,
         "{%%- assign fam_lab_card = '%s' | split: '~' -%%}" % lab_card,
         "{%%- assign fam_lab_full = '%s' | split: '~' -%%}" % lab_full,
         END]
    return "\n".join(L)


def snippet_block():
    src = open(SNIPPET, encoding="utf-8").read().replace("\r\n", "\n")
    i, j = src.find(BEGIN), src.find(END)
    if i < 0 or j < 0:
        raise SystemExit("clx-pack-family.liquid: the GENERATED markers are missing")
    return src, src[i:j + len(END)]


def do_sync(write):
    cfg = load_cfg()
    want = gen_block(cfg)
    src, have = snippet_block()
    if have == want:
        print("  sync: snippet GENERATED block already matches config/family.json")
        return True
    print("  sync: OUT OF DATE")
    for tag, blob in (("have", have), ("want", want)):
        for ln in blob.split("\n"):
            print("    %s | %s" % (tag, ln[:170]))
    if not write:
        return False
    open(SNIPPET, "w", encoding="utf-8", newline="\n").write(src.replace(have, want))
    print("  sync: rewrote %s - now push it:  python tools/push_one.py 146164154419 snippets/clx-pack-family.liquid --write" % SNIPPET)
    return True


# --------------------------------------------------------------------------- truth from the Admin API
PRODUCT_Q = """query($h:String!){ products(first:1, query:$h){ nodes{
  id handle title status totalInventory
  priceRangeV2{ minVariantPrice{amount} maxVariantPrice{amount} }
  options{ name values }
  metafield(namespace:"custom", key:"offer_family"){ value }
  variants(first:250){ nodes{ availableForSale } }
} } }"""


def admin_truth(cfg):
    """Per handle: price_min/max, any-variant-available, offer_family, the size ladder and the length
    values. Queried by handle, with offer_family fetched as a SINGLE metafield - a metafields(first:30)
    page silently drops it on flare and bootcut, which carry more than 30 custom metafields."""
    from shopify_api import gql
    out = {}
    for c in cfg["cards"]:
        nodes = gql(PRODUCT_Q, {"h": "handle:" + c["handle"]})["products"]["nodes"]
        if not nodes:
            out[c["handle"]] = None
            continue
        p = nodes[0]
        vs = p["variants"]["nodes"]
        opts = {o["name"].lower(): o["values"] for o in p["options"]}
        size = next((v for k, v in opts.items() if "size" in k), [])
        length = next((v for k, v in opts.items() if "length" in k or "inseam" in k), [])
        out[c["handle"]] = {
            "id": p["id"], "title": p["title"], "status": p["status"],
            "total_inventory": p["totalInventory"],
            "price_min": round(float(p["priceRangeV2"]["minVariantPrice"]["amount"]), 2),
            "price_max": round(float(p["priceRangeV2"]["maxVariantPrice"]["amount"]), 2),
            "available": any(v["availableForSale"] for v in vs),
            "variants_seen": len(vs),
            "offer_family": ((p.get("metafield") or {}).get("value") or "").strip(),
            "sizes": size, "lengths": length,
        }
    return out


def money(x):
    return "$%s" % format(x, ",.2f")


def expect_spec(t):
    """The spec line the snippet must print: size ladder, then the real Length values, or - when the
    product has no Length axis - the config's fit_features phrase."""
    sz = ""
    if t["sizes"]:
        sz = t["sizes"][0] if t["sizes"][0] == t["sizes"][-1] else "%s–%s" % (t["sizes"][0], t["sizes"][-1])
    ln = " or ".join(v.replace(" Length", "") for v in t["lengths"]) if t["lengths"] else None
    return sz, ln


# --------------------------------------------------------------------------- the page
READ_JS = r"""() => {
  const root = document.querySelector('[data-clx-family]');
  if (!root) return {present: false, html: document.documentElement.innerHTML.indexOf('clx-fam:') >= 0};
  const box = e => { const b = e.getBoundingClientRect();
    return {x: Math.round(b.x), y: Math.round(b.y + scrollY), w: Math.round(b.width), h: Math.round(b.height)}; };
  const cs = (e, props) => { const s = getComputedStyle(e); const o = {}; for (const p of props) o[p] = s[p]; return o; };
  const txt = e => e ? (e.innerText || e.textContent || '').replace(/\s+/g, ' ').trim() : null;
  const pk = document.querySelector('.clx-pk');
  const col = document.querySelector('.m-product-info--wrapper');
  const atcBlock = document.querySelector('[data-hl-block="add_to_bag"]');
  return {
    present: true,
    comment: (document.documentElement.innerHTML.match(/<!--\s*clx-fam:[^>]*-->/) || [null])[0],
    root: {box: box(root), count: root.dataset.famCount, unresolved: root.dataset.famUnresolved || '',
           current: root.dataset.currentHandle,
           css: cs(root, ['display', 'borderTopWidth', 'borderTopColor', 'backgroundColor', 'marginTop', 'paddingTop'])},
    title: (() => { const e = root.querySelector('.clx-fam__title'); if (!e) return null;
      const st = e.querySelector('strong');
      return {txt: txt(e), css: cs(e, ['fontSize', 'fontWeight', 'color', 'lineHeight', 'fontFamily']),
              strong: st ? {txt: txt(st), css: cs(st, ['fontWeight'])} : null, box: box(e)}; })(),
    sub: (() => { const e = root.querySelector('.clx-fam__sub'); if (!e) return null;
      return {txt: txt(e), css: cs(e, ['fontSize', 'color'])}; })(),
    grid: (() => { const g = root.querySelector('.clx-fam__grid'); if (!g) return null;
      return {box: box(g), css: cs(g, ['display', 'gridTemplateColumns', 'gap', 'listStyleType'])}; })(),
    cards: [...root.querySelectorAll('.clx-fam__card')].map(c => {
      const img = c.querySelector('.clx-fam__img');
      const name = c.querySelector('.clx-fam__name');
      const price = c.querySelector('.clx-fam__price');
      const offer = c.querySelector('.clx-fam__offer');
      const spec = c.querySelector('.clx-fam__spec');
      const sr = c.querySelector('.clx-fam__sr');
      const here = c.querySelector('.clx-fam__here');
      const flag = c.querySelector('.clx-fam__flag');
      return {
        tag: c.tagName, href: c.getAttribute('href'), ariaCurrent: c.getAttribute('aria-current'),
        aria: c.getAttribute('aria-label'),
        key: c.dataset.famKey, handle: c.dataset.famHandle, price_cents: c.dataset.famPrice,
        offer_family: c.dataset.famOfferFamily, available: c.dataset.famAvailable,
        current: c.dataset.famCurrent, photo_matched: c.dataset.famPhotoMatched,
        cls: c.className, box: box(c),
        css: cs(c, ['borderTopWidth', 'borderTopColor', 'borderRadius', 'backgroundColor', 'cursor', 'display', 'flexDirection', 'textAlign']),
        text: txt(c),
        img: img ? {alt: img.getAttribute('alt'), src: (img.getAttribute('src') || '').split('?')[0],
                    box: box(img), css: cs(img, ['objectFit', 'display'])} : null,
        name: name ? {txt: txt(name), box: box(name), css: cs(name, ['fontSize', 'fontWeight', 'color', 'fontFamily'])} : null,
        here_on_photo: here ? !!here.closest('.clx-fam__pic') : null,
        flag_on_photo: flag ? !!flag.closest('.clx-fam__pic') : null,
        spec: spec ? {txt: txt(spec), css: cs(spec, ['fontSize', 'color'])} : null,
        price: price ? {txt: txt(price), css: cs(price, ['fontSize', 'fontWeight', 'color'])} : null,
        offer: offer ? {txt: txt(offer), own: (offer.childNodes[0] || {}).nodeValue, css: cs(offer, ['fontSize', 'fontWeight', 'color'])} : null,
        sr: sr ? txt(sr) : null, here: here ? txt(here) : null, flag: flag ? txt(flag) : null,
      }; }),
    anchors: {pk: pk ? box(pk) : null, col: col ? box(col) : null, atc: atcBlock ? box(atcBlock) : null},
    overflow: {docW: document.documentElement.scrollWidth, vw: innerWidth},
  };
}"""


class Checks:
    def __init__(self):
        self.ok = 0
        self.fail = []
        self.skip = []

    def t(self, label, cond, got=None):
        if cond:
            self.ok += 1
            print("  ok   %s" % label)
        else:
            self.fail.append((label, got))
            print("  FAIL %s%s" % (label, "" if got is None else "   got=%r" % (got,)))

    def s(self, label, why):
        self.skip.append((label, why))
        print("  skip %s   (%s)" % (label, why))


RGB = {"#333333": "rgb(51, 51, 51)", "#DDDDDD": "rgb(221, 221, 221)", "#747474": "rgb(116, 116, 116)",
       "#244317": "rgb(36, 67, 23)", "#FFFFFF": "rgb(255, 255, 255)"}
DONOR = re.compile(r"halara|daystretch|socinched", re.I)
B2G1 = re.compile(r"buy\s*\d+\s*,?\s*get|get\s*1\s*free|b2g1|free\s+legging|free\s+item", re.I)


def check_page(C, cfg, truth, site, page_handle, vp, r):
    tag = "%s/%s" % (site, vp)
    if not r["present"]:
        if LIVE:
            C.s("%s  row renders" % tag, "not on the published theme - owner approval pending; nothing else can be measured")
            return
        C.t("%s  row renders" % tag, False, r)
        return
    C.t("%s  row renders" % tag, r["root"]["box"]["h"] > 0 and r["root"]["css"]["display"] == "block",
        r["root"]["box"])
    C.t("%s  all %d handles resolved in Liquid (all_products reaches the UNLISTED copies)" % (tag, len(cfg["cards"])),
        r["root"]["unresolved"] == "" and int(r["root"]["count"]) == len(cfg["cards"]),
        {"count": r["root"]["count"], "unresolved": r["root"]["unresolved"], "comment": r["comment"]})

    cards = r["cards"]
    C.t("%s  one card per config row, in config order" % tag,
        [c["key"] for c in cards] == [c["key"] for c in cfg["cards"]],
        [c["key"] for c in cards])

    # ---- current card
    cur = [c for c in cards if c["current"] == "true"]
    C.t("%s  exactly one current card, and it is this page's product" % tag,
        len(cur) == 1 and cur[0]["handle"] == page_handle,
        [c["handle"] for c in cur])
    if len(cur) == 1:
        c = cur[0]
        C.t("%s  current card is NOT a link (no <a>, no href)" % tag,
            c["tag"] != "A" and not c["href"], {"tag": c["tag"], "href": c["href"]})
        # the eyebrow is text-transform: uppercase, which Chromium folds into innerText, so compare
        # case-insensitively and normalise the curly apostrophe the &rsquo; in the config becomes.
        here = (c["here"] or "").replace("’", "'").lower()
        C.t("%s  current card is announced (aria-current=page) and labelled %r" % (tag, cfg["here_label"]),
            c["ariaCurrent"] == "page" and here == cfg["here_label"].lower(),
            {"aria": c["ariaCurrent"], "here": c["here"]})
        C.t("%s  current card does not look clickable (cursor default, no chevron)" % tag,
            c["css"]["cursor"] == "default" and "›" not in (c["text"] or ""), c["css"]["cursor"])
        C.t("%s  the 'here' badge is on the photo, not a body line that would misalign the row" % tag,
            c["here_on_photo"] is True, c["here_on_photo"])

    # every card body starts on the same line - the row reads as one comparison, not four captions
    rows = {}
    for c in cards:
        rows.setdefault(c["box"]["y"], []).append((c["name"] or {}).get("box", {}).get("y"))
    C.t("%s  every card's name sits on the same baseline within its grid row" % tag,
        all(len(set(v)) == 1 and None not in v for v in rows.values()),
        {k: v for k, v in rows.items()})

    by_handle = {c["handle"]: c for c in cards}
    for cc in cfg["cards"]:
        h, key = cc["handle"], cc["key"]
        t = truth[h]
        c = by_handle.get(h)
        if t is None or c is None:
            C.t("%s  %s card present" % (tag, key), False, {"admin": t is not None, "card": c is not None})
            continue
        is_cur = h == page_handle

        # ---- link target
        if is_cur:
            C.s("%s  %s links to /products/%s" % (tag, key, h), "current card, correctly not a link")
        else:
            C.t("%s  %s links to /products/%s" % (tag, key, h),
                c["tag"] == "A" and c["href"] == "/products/" + h, {"tag": c["tag"], "href": c["href"]})

        # ---- price, against the Admin API
        want = ("From " if t["price_min"] < t["price_max"] else "") + money(t["price_min"])
        C.t("%s  %s price is the product's own real price %s" % (tag, key, want),
            (c["price"] or {}).get("txt") == want and c["price_cents"] == str(int(round(t["price_min"] * 100))),
            {"shown": (c["price"] or {}).get("txt"), "cents": c["price_cents"], "admin": t["price_min"]})

        # ---- offer label, from offer_family only
        fam = t["offer_family"]
        C.t("%s  %s offer_family read from the product (%r), not hardcoded" % (tag, key, fam),
            c["offer_family"] == fam, c["offer_family"])
        spec = cfg["offer_labels"].get(fam)
        want_lab = (spec or {}).get("card", "")
        if want_lab:
            C.t("%s  %s offer label is the mapped copy %r" % (tag, key, want_lab),
                c["offer"] is not None and (c["offer"]["own"] or "").strip() == want_lab,
                None if c["offer"] is None else c["offer"]["own"])
            C.t("%s  %s full offer is in the accessible name" % (tag, key),
                c["sr"] == (spec or {}).get("full", "") and (spec or {}).get("full", "") in (c["aria"] or c["text"] or ""),
                {"sr": c["sr"], "aria": c["aria"]})
        else:
            C.t("%s  %s has no offer label (offer_family %r maps to nothing - the row never guesses)" % (tag, key, fam),
                c["offer"] is None, None if c["offer"] is None else c["offer"]["txt"])

        # ---- availability
        C.t("%s  %s availability matches Shopify (available=%s)" % (tag, key, t["available"]),
            c["available"] == ("true" if t["available"] else "false"),
            {"card": c["available"], "admin": t["available"], "variants_seen": t["variants_seen"]})
        C.t("%s  %s %s" % (tag, key, "shows the sold-out flag" if not t["available"] else "is not marked sold out"),
            (c["flag"] is not None) == (not t["available"]) and ("is-soldout" in c["cls"]) == (not t["available"]),
            {"flag": c["flag"], "cls": c["cls"]})

        # ---- spec line from the product's own options
        sz, ln = expect_spec(t)
        want_spec = "%s · %s" % (sz, ln if ln else cc["length_note"])
        C.t("%s  %s spec line is its own ladder and length (%s)" % (tag, key, want_spec),
            (c["spec"] or {}).get("txt") == want_spec, (c["spec"] or {}).get("txt"))

        # ---- photo
        C.t("%s  %s photo matched colour %r exactly and is rendered" % (tag, key, cc["colour"]),
            c["photo_matched"] == "true" and c["img"] is not None and c["img"]["box"]["h"] > 0,
            {"matched": c["photo_matched"], "img": None if not c["img"] else c["img"]["box"]})
        C.t("%s  %s alt text is written by the snippet, with no donor brand" % (tag, key),
            c["img"] is not None and c["img"]["alt"] == "%s %s legging" % (cc["colour"], cc["name"]),
            None if not c["img"] else c["img"]["alt"])

    # ---- the bootcut-specific lies this row exists to avoid
    boot = by_handle.get("celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642")
    if boot:
        blob = " ".join(x for x in [boot["text"], boot["aria"], boot["sr"],
                                    None if not boot["img"] else boot["img"]["alt"]] if x)
        C.t("%s  bootcut shows NO buy-x-get-y wording anywhere on its card" % tag,
            not B2G1.search(blob), B2G1.search(blob).group(0) if B2G1.search(blob) else None)
        C.t("%s  bootcut is NOT marked sold out despite totalInventory %s (policy CONTINUE)" % (tag, truth[boot["handle"]]["total_inventory"]),
            boot["available"] == "true" and "is-soldout" not in boot["cls"], boot["cls"])

    # ---- no donor brand anywhere in the row
    blob = " ".join(x for x in [r["title"]["txt"] if r["title"] else "", r["sub"]["txt"] if r["sub"] else ""]
                    + [c["text"] or "" for c in cards] + [c["aria"] or "" for c in cards]
                    + [(c["img"] or {}).get("alt") or "" for c in cards] if x)
    C.t("%s  no donor brand name anywhere in the row" % tag,
        not DONOR.search(blob), DONOR.search(blob).group(0) if DONOR.search(blob) else None)

    # ---- placement: under the buy box
    a = r["anchors"]
    if a["pk"]:
        C.t("%s  row sits under the buy box (below .clx-pk, same column)" % tag,
            r["root"]["box"]["y"] >= a["pk"]["y"] + a["pk"]["h"] - 2 and abs(r["root"]["box"]["x"] - a["pk"]["x"]) <= 2,
            {"row": r["root"]["box"], "pk": a["pk"]})
    if a["col"]:
        C.t("%s  row fits its column - no horizontal overflow" % tag,
            r["root"]["box"]["w"] <= a["col"]["w"] + 1
            and r["grid"]["box"]["x"] + r["grid"]["box"]["w"] <= a["col"]["x"] + a["col"]["w"] + 1
            and r["overflow"]["docW"] <= r["overflow"]["vw"] + 1,
            {"row_w": r["root"]["box"]["w"], "col_w": a["col"]["w"], "overflow": r["overflow"]})

    # ---- reflow
    xs = sorted({c["box"]["x"] for c in cards})
    ys = sorted({c["box"]["y"] for c in cards})
    want_cols = 4 if vp == "d" else 2
    C.t("%s  the row reflows: %d columns x %d rows at %s" % (tag, want_cols, len(cards) // want_cols,
                                                             "1440" if vp == "d" else "390"),
        len(xs) == want_cols and len(ys) == len(cards) // want_cols,
        {"cols": len(xs), "rows": len(ys), "grid": r["grid"]["css"]["gridTemplateColumns"]})
    C.t("%s  cards are equal width in one grid, 12px gap, no list bullets" % tag,
        len({c["box"]["w"] for c in cards}) == 1 and r["grid"]["css"]["gap"] == "12px"
        and r["grid"]["css"]["display"] == "grid",
        {"widths": sorted({c["box"]["w"] for c in cards}), "gap": r["grid"]["css"]["gap"]})

    # ---- these are cards, not the option chips
    C.t("%s  cards are photo-led columns, not 40px chips (taller than 150px, photo flush at the top)" % tag,
        all(c["box"]["h"] > 150 and c["css"]["flexDirection"] == "column" and c["css"]["textAlign"] == "left"
            and c["img"] is not None and c["img"]["box"]["y"] <= c["box"]["y"] + 2 for c in cards),
        [(c["key"], c["box"]["h"], c["css"]["flexDirection"], c["css"]["textAlign"]) for c in cards])
    C.t("%s  no card is filled black / pill-shaped the way an active Size chip is" % tag,
        all(c["css"]["backgroundColor"] == RGB["#FFFFFF"] and c["css"]["borderRadius"] == "5px" for c in cards),
        [(c["key"], c["css"]["backgroundColor"], c["css"]["borderRadius"]) for c in cards])

    # ---- Celeste design system + the two CSS traps
    ti = r["title"]
    C.t("%s  heading follows TC's grammar: label 16px/400, value in <strong> 700" % tag,
        ti and ti["css"]["fontSize"] == "16px" and ti["css"]["fontWeight"] == "400"
        and ti["strong"] and ti["strong"]["css"]["fontWeight"] == "700",
        None if not ti else {"css": ti["css"], "strong": ti["strong"]})
    C.t("%s  the 11.5px .pdp-info-panel p/span trap did not reach the row (name 14px/700, spec 11px, price 13px, offer 11px)" % tag,
        all((c["name"] or {}).get("css", {}).get("fontSize") == "14px"
            and (c["name"] or {}).get("css", {}).get("fontWeight") == "700"
            and (c["spec"] or {}).get("css", {}).get("fontSize") == "11px"
            and (c["price"] or {}).get("css", {}).get("fontSize") == "13px"
            and (c["offer"] is None or c["offer"]["css"]["fontSize"] == "11px") for c in cards),
        [(c["key"], (c["name"] or {}).get("css"), (c["spec"] or {}).get("css")) for c in cards])
    C.t("%s  Celeste palette: #333 text, #DDD rules, #747474 secondary, #244317 offer" % tag,
        r["root"]["css"]["borderTopColor"] == RGB["#DDDDDD"]
        and r["sub"]["css"]["color"] == RGB["#747474"]
        and all((c["name"] or {}).get("css", {}).get("color") == RGB["#333333"] for c in cards)
        and all(c["offer"] is None or c["offer"]["css"]["color"] == RGB["#244317"] for c in cards),
        {"rule": r["root"]["css"]["borderTopColor"], "sub": r["sub"]["css"]["color"],
         "names": [(c["name"] or {}).get("css", {}).get("color") for c in cards],
         "offers": [None if not c["offer"] else c["offer"]["css"]["color"] for c in cards]})
    C.t("%s  the widget font token reached every node (the theme sets font-family on .shopdev *)" % tag,
        ti and "Clx Pk Sans" in ti["css"]["fontFamily"]
        and all("Clx Pk Sans" in (c["name"] or {}).get("css", {}).get("fontFamily", "") for c in cards),
        None if not ti else ti["css"]["fontFamily"])


async def main():
    cfg = load_cfg()
    C = Checks()
    print("== config/family.json -> snippet GENERATED block")
    C.t("snippet GENERATED block matches config/family.json", do_sync(False))

    print("== Shopify (Admin API) - the truth every page claim is measured against")
    truth = admin_truth(cfg)
    for h, t in truth.items():
        print("   %-70s %s" % (h[:70], "MISSING" if t is None else
                               "$%.2f-%.2f  avail=%s  inv=%s  offer_family=%r  sizes=%s..%s  lengths=%s"
                               % (t["price_min"], t["price_max"], t["available"], t["total_inventory"],
                                  t["offer_family"], (t["sizes"] or [""])[0], (t["sizes"] or [""])[-1],
                                  t["lengths"] or "none")))
    C.t("all %d sibling products resolve in Shopify" % len(cfg["cards"]), all(t is not None for t in truth.values()))
    C.t("the row is worth having: the siblings do NOT share one price", len({t["price_min"] for t in truth.values() if t}) > 1)
    C.t("bootcut's offer_family is 'volume' while its offer_primary_label still says B2G1F - the map must key on offer_family",
        truth["celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-yoga-ultrasculpt-slight-flare-leggings-10-642"]["offer_family"] == "volume")

    out = {}
    async with H.session() as s:
        for site, handle in PAGES:
            for vp in ("d", "m"):
                print("== %s %s" % (site, vp))
                pg = await s.open(site, vp)
                r = await pg.evaluate(READ_JS)
                out["%s_%s" % (site, vp)] = r
                if r["present"]:
                    try:
                        await H.shot(pg, "[data-clx-family]", "family/%s_%s" % (site, vp))
                    except Exception as e:
                        print("   (shot failed: %s)" % e)
                check_page(C, cfg, truth, site, handle, vp, r)

    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, "qa_family%s.json" % ("_live" if LIVE else ""))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"truth": truth, "pages": out}, f, indent=1, ensure_ascii=False)
    print("\n%d/%d checks pass   (%d skipped)   %s" % (C.ok, C.ok + len(C.fail), len(C.skip), path))
    for label, got in C.fail:
        print("  FAIL %s   got=%r" % (label, got))
    return 1 if C.fail else 0


if __name__ == "__main__":
    if SYNC or SYNC_CHECK:
        raise SystemExit(0 if do_sync(SYNC) else 1)
    import harness as H  # noqa: E402  (imported late so --sync needs no browser)
    raise SystemExit(asyncio.run(main()))
