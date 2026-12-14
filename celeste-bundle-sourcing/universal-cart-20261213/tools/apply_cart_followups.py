# -*- coding: utf-8 -*-
"""
Four follow-ups to the universal-cart cutover, applied to one theme.

1. THE BAG ICON OPENS THE BAG AGAIN.  assets/theme.js binds [data-cart-toggle] on
   document and, because the theme's cart type is 'drawer', calls preventDefault()
   and dispatches `cart-drawer:open` rather than letting the <a href="/cart">
   navigate.  The cutover disabled <cart-drawer>, so nothing answered the event and
   the header bag went dead - no drawer, no navigation, no console error.
   snippets/sb-cart-router.liquid now answers it.

2. PER-PRODUCT LINE NAME.  The clean cart name was one hard-coded product id.  It is
   a setting now, so a second product does not mean a second edit here.

3. PER-PRODUCT OFFER BADGE.  A line can say which offer it is on, next to its own
   remove control.  Per product, because the discount behind it is per product.

4. THE FREE-SHIPPING THRESHOLD IS SCOPED, AND VISIBLE BEFORE IT IS EARNED.  The bag
   claimed FREE over $75 on every product, including products whose rate card ships
   free at any amount (the V10 is on AutoDS Free Shipping) and products with no free
   tier at all.  The threshold now applies to a named list - the products that really
   do have it - and those bags get a countdown instead of silence.

5. THE SPORTS BRA CARD IN EVERY BAG.  It was gated on the bag holding one of the two
   leggings ids.  Every other product in the store got no upsell at all.

Backs every file up byte-for-byte before writing, refuses a MAIN theme without
--i-know-this-is-live, aborts if any anchor is not found exactly once, and checks
userErrors on every write (themeFilesUpsert reports HTTP 200 for a file it refused).
"""
import argparse, datetime, io, json, os, sys

sys.path.insert(0, os.environ.get("MR_LIB_DIR", ""))
import mr_lib as M

JS   = "assets/sb-cart.js"
CSS  = "assets/sb-cart.css"
SEC  = "sections/sb-cart.liquid"
RTR  = "snippets/sb-cart-router.liquid"

# --------------------------------------------------------------- sb-cart.js

JS_EDITS = [
("J1 per-product copy maps + threshold scope",
 """  function isLeggings(item) {
    return !!item && LEGGINGS.indexOf(String(item.product_id)) !== -1;
  }""",
 """  function isLeggings(item) {
    return !!item && LEGGINGS.indexOf(String(item.product_id)) !== -1;
  }

  /* PER-PRODUCT CART COPY.

     The clean line name used to be one product id written into this file, and the
     offer a line is on could not be said at all. Both are per-product facts, and
     the bag now carries two small tables for them rather than a branch each:

       8057659490355|UltraSculpt(tm) Leggings
       7844806524979|Buy 2, Get 1 Free

     one per line, id before the pipe. A product that is not listed renders exactly
     as it did before. */
  function pairMap(raw) {
    var out = {};
    String(raw || '').split(/[\\r\\n]+/).forEach(function (line) {
      var cut = line.indexOf('|');
      if (cut < 1) return;
      var id = line.slice(0, cut).trim(), text = line.slice(cut + 1).trim();
      if (id && text) out[id] = text;
    });
    return out;
  }
  var LINE_NAMES = pairMap(CFG.lineNames);
  var OFFER_LABELS = pairMap(CFG.offerLabels);

  /* WHICH PRODUCTS ACTUALLY HAVE A FREE-SHIPPING THRESHOLD.

     The threshold was applied to every bag, which made it wrong twice over. The
     V10 sits on the AutoDS Free Shipping profile and ships free at any amount, so
     a countdown on a V10 bag would be an invented hurdle. The scrunch legging sits
     on its own profile, which until today had no free tier at all, so "FREE over
     $75" there was a promise the rate table did not keep.

     So the threshold is a list of the products whose OWN rate card has it. A bag
     with none of them is judged exactly as before. Add a product here when its
     delivery profile gains the tier, not before. */
  var THRESHOLD_IDS = String(CFG.thresholdProductIds || '')
    .split(',').map(function (id) { return String(id).trim(); }).filter(Boolean);

  function thresholdApplies(rows) {
    if (!THRESHOLD_IDS.length) return false;
    return rows.some(function (r) {
      return THRESHOLD_IDS.indexOf(String(r.item.product_id)) !== -1;
    });
  }"""),

("J2 line name from the table",
 """      name: String(item.product_id) === '8057659490355' ? 'UltraSculpt\u2122 Leggings' : (prop(item, '_sb_name') || item.product_title || '')""",
 """      name: LINE_NAMES[String(item.product_id)] ||
        (String(item.product_id) === '8057659490355' ? 'UltraSculpt\u2122 Leggings' : (prop(item, '_sb_name') || item.product_title || ''))"""),

("J3 free shipping judged per product",
 """  function qualifiesForFreeShipping(rows, total) {
    if (rows.some(function (r) { return r.set && !tankTrioLine(r.item) && !braSingleLine(r.item); })) return true;
    var t = CFG.freeShippingThreshold || 0;
    return t > 0 && total >= t;
  }""",
 """  function qualifiesForFreeShipping(rows, total) {
    var t = CFG.freeShippingThreshold || 0;
    /* A bag holding a product that really has the threshold is judged by the
       threshold and nothing else: that product does not ship free because an offer
       line happens to be in the bag, and the rate table is what charges. */
    if (thresholdApplies(rows)) return t > 0 && total >= t;
    if (rows.some(function (r) { return r.set && !tankTrioLine(r.item) && !braSingleLine(r.item); })) return true;
    return t > 0 && total >= t;
  }

  /* THE BAR, BEFORE IT IS EARNED AS WELL AS AFTER.

     The unlocked banner only ever appeared once the bag had already qualified, so
     a shopper under the threshold was told nothing at all - the one moment the
     number is worth saying. The countdown is the same component with a different
     sentence, and it is shown ONLY where the threshold is real, so no bag ever
     invents a hurdle its rate card does not have. */
  var SHIP_ICON = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 5h11v12H3V5Zm11 5h4l3 4v3h-7V10Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/><circle cx="18" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/></svg>';

  function shippingBannerHtml(freeShip, rows, total) {
    if (freeShip) {
      return '<div class="sb-cart__shipping-unlocked" role="status">' +
        '<div class="sb-cart__shipping-unlocked-title">' + SHIP_ICON +
        '<span>You&#39;ve unlocked <strong>FREE SHIPPING!</strong></span></div>' +
        '<div class="sb-cart__shipping-track" aria-hidden="true"><span></span></div></div>';
    }
    var t = CFG.freeShippingThreshold || 0;
    if (!(t > 0) || !thresholdApplies(rows)) return '';
    var short = Math.max(0, t - Math.max(0, total));
    if (!short) return '';
    var pct = Math.max(2, Math.min(100, Math.round((Math.max(0, total) / t) * 100)));
    return '<div class="sb-cart__shipping-unlocked sb-cart__shipping-unlocked--progress" role="status">' +
      '<div class="sb-cart__shipping-unlocked-title">' + SHIP_ICON +
      '<span>You&#39;re <strong>' + money(short) + '</strong> away from <strong>FREE SHIPPING</strong></span></div>' +
      '<div class="sb-cart__shipping-track" aria-hidden="true"><span style="width:' + pct + '%"></span></div></div>';
  }"""),

("J4 paint uses the banner builder",
 """    var html = freeShip ? '<div class="sb-cart__shipping-unlocked" role="status">' +
      '<div class="sb-cart__shipping-unlocked-title"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M3 5h11v12H3V5Zm11 5h4l3 4v3h-7V10Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="7" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/><circle cx="18" cy="18" r="2" fill="#edf7f4" stroke="currentColor" stroke-width="1.6"/></svg>' +
      '<span>You&#39;ve unlocked <strong>FREE SHIPPING!</strong></span></div>' +
      '<div class="sb-cart__shipping-track" aria-hidden="true"><span></span></div></div>' : '';""",
 """    var html = shippingBannerHtml(freeShip, rows, t.total - protectionCharge(cart));"""),

("J5 offer badge on a plain line",
 """    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }""",
 """    } else if (OFFER_LABELS[String(it.product_id)]) {
      /* The offer this product is on, said on the line itself, because a shopper
         who cannot see it has no reason to add the second pair. Its own chip, not
         the red sb-line__tag: in this bag red means "this line costs nothing", and
         a paid line wearing it would be the bag contradicting its own prices. */
      under = '<div class="sb-line__meta">' +
        '<span class="sb-line__pair sb-line__pair--offer">' + esc(OFFER_LABELS[String(it.product_id)]) + '</span>' +
        '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
          esc(S.remove || 'Remove') + '</button></div>';
    } else {
      under = '<button type="button" class="sb-line__rm" data-sb-remove="' + esc(it.key) + '">' +
        esc(S.remove || 'Remove') + '</button>';
    }"""),

("J5b the free line wears the product's own offer",
 """    } else if (r.free) {
      under = '<span class="sb-line__tag">' + esc(S.offer_tag || 'BUY 1, GET 1 FREE') + '</span>';""",
 """    } else if (r.free) {
      /* The free line says the offer the PRODUCT is on, not the panel's generic one. A
         Buy 2 Get 1 Free product showed a free pair tagged "BUY 1, GET 1 FREE" directly
         under a paid line reading "Buy 2, Get 1 Free" - the bag disagreeing with itself
         about the offer the shopper had just earned. */
      var freeOffer = OFFER_LABELS[String(it.product_id)];
      under = '<span class="sb-line__tag">' +
        esc(freeOffer ? freeOffer.toUpperCase() : (S.offer_tag || 'BUY 1, GET 1 FREE')) + '</span>';"""),

("J6 bra card is offered in every bag",
 """    if (BRA.enabled === true && rows.some(function (r) { return isLeggings(r.item); })) return pickBraPack(rows);""",
 """    /* The bras used to be offered only to a bag holding one of the two leggings
       ids, so every other product in the store got no upsell at all. The card is
       catalogue data, not legging data - the pack ranking just falls back to the
       catalogue order when it has no colour to match. */
    if (BRA.enabled === true) {
      var bras = pickBraPack(rows);
      if (bras) return bras;
    }"""),

("J7 bra pack ranks against whatever is in the bag",
 """    var legs = rows.filter(function (r) { return isLeggings(r.item) && !r.addon; });
    if (!legs.length) return null;
    var lead = legs[0], source = lead.set || lead.item.key;""",
 """    var legs = rows.filter(function (r) { return isLeggings(r.item) && !r.addon; });
    /* No leggings in the bag is no longer a reason to show nothing: rank the packs
       against whatever IS in it, which still matches on colour where it can. */
    if (!legs.length) {
      legs = rows.filter(function (r) {
        return !r.addon && !braInfo(r.item) && !braSingleLine(r.item);
      });
    }
    if (!legs.length) return null;
    var lead = legs[0], source = lead.set || lead.item.key;"""),
]

# ----------------------------------------------------------- sb-cart.liquid

SEC_EDITS = [
("S1 publish the new tables into the config",
 """      "leggingsProductIds": {{ section.settings.leggings_product_ids | default: '8057659490355,8021469331507' | json }},""",
 """      "leggingsProductIds": {{ section.settings.leggings_product_ids | default: '8057659490355,8021469331507' | json }},
      "lineNames": {{ section.settings.line_names | default: '' | json }},
      "offerLabels": {{ section.settings.offer_labels | default: '' | json }},
      "thresholdProductIds": {{ section.settings.threshold_product_ids | default: '' | json }},"""),

("S2 three settings, with defaults that survive a static render",
 """    { "type": "checkbox", "id": "upsell_on", "label": "Offer the matching tank", "default": true },""",
 """    { "type": "header", "content": "Per product" },
    { "type": "textarea", "id": "line_names", "label": "Cart line names",
      "default": "8057659490355|UltraSculpt\u2122 Leggings\\n7844806524979|UltraSculpt\u2122 Tummy Control Leggings",
      "info": "One per line, product id then a pipe then the name the BAG should show. A product left out keeps its own title, which on some products runs to three lines." },
    { "type": "textarea", "id": "offer_labels", "label": "Offer badge on the line",
      "default": "7844806524979|Buy 2, Get 1 Free",
      "info": "One per line, product id then a pipe then the badge. Only list a product whose discount is actually ACTIVE - this is a promise the bag makes on the line, and the checkout is what keeps it." },
    { "type": "text", "id": "threshold_product_ids", "label": "Free shipping threshold applies to",
      "default": "7844806524979",
      "info": "Comma-separated product ids. ONLY the products whose own delivery profile really has the free-over-X tier. A bag holding one of them gets the countdown and the unlock; every other bag is judged as before. The V10 ships free at any amount, so it must NOT be listed." },

    { "type": "checkbox", "id": "upsell_on", "label": "Offer the matching tank", "default": true },"""),
]

# --------------------------------------------------------------- sb-cart.css

CSS_EDITS = [
("C1 countdown + offer chip",
 """.sb-cart .sb-cart__shipping-track span { display: block; width: 100%; height: 100%; background: #08715d; }""",
 """.sb-cart .sb-cart__shipping-track span { display: block; width: 100%; height: 100%; background: #08715d; }
/* The countdown is the unlocked banner before it is earned. Deliberately quieter -
   the green belongs to the moment the shipping actually becomes free, and spending
   it on the hurdle leaves nothing to mark the reward with. */
.sb-cart .sb-cart__shipping-unlocked--progress { border-color: #ddd; background: #f6f6f6; color: #333; }
.sb-cart .sb-cart__shipping-unlocked--progress .sb-cart__shipping-track { background: #e4e4e4; }
.sb-cart .sb-cart__shipping-unlocked--progress .sb-cart__shipping-track span { background: #244317; transition: width .2s ease; }
.sb-cart .sb-cart__shipping-unlocked--progress svg circle { fill: #f6f6f6; }
/* The offer a paid line is on. Not the red tag: red is "this line is free". */
.sb-cart .sb-line__pair--offer { display: inline-block; padding: 2px 7px; border-radius: 3px; background: #244317; color: #fff; font-size: 11px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase; }"""),
]

EDITS = {JS: JS_EDITS, SEC: SEC_EDITS, CSS: CSS_EDITS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", type=int, required=True)
    ap.add_argument("--router", required=True, help="path to the new sb-cart-router.liquid")
    ap.add_argument("--only", default="",
                    help="comma-separated edit-label prefixes, e.g. J5b. This script is "
                         "one-shot - its anchors are the PRE-change text - so a later fix "
                         "runs on its own rather than re-running the whole set.")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--i-know-this-is-live", action="store_true")
    a = ap.parse_args()

    role = ""
    for t in M.themes():
        if int(t["id"]) == a.theme:
            role = t["role"].upper()
            print("theme : %d  %s  [%s]" % (a.theme, t["name"][:46], role))
    if role == "MAIN" and a.apply and not getattr(a, "i_know_this_is_live"):
        sys.exit("REFUSED: that is the LIVE theme. Pass --i-know-this-is-live.")

    names = [JS, SEC, CSS, RTR]
    live = M.read_files(a.theme, names)["files"]
    writes = {}

    only = [x.strip() for x in a.only.split(",") if x.strip()]

    for name in (JS, SEC, CSS):
        raw = live[name]["content"]
        # These three files are CRLF on the theme; the anchors below are written
        # with plain newlines. Normalise, edit, and put the line endings back
        # exactly as they were - a file that changes ending halfway is a diff
        # nobody can read and a merge nobody can land.
        crlf = "\r\n" in raw
        body = raw.replace("\r\n", "\n")
        for label, old, new_text in EDITS[name]:
            if only and not any(label.startswith(x) for x in only):
                continue
            n = body.count(old)
            print("  %-48s found %d" % (label, n))
            if n != 1:
                sys.exit("ABORT: anchor not unique (%d) - %s" % (n, label))
            body = body.replace(old, new_text)
        if body != raw.replace("\r\n", "\n"):
            writes[name] = body.replace("\n", "\r\n") if crlf else body

    router = io.open(a.router, encoding="utf-8", newline="").read()
    if not only and router != live[RTR]["content"]:
        writes[RTR] = router
        print("  %-48s %d -> %d bytes" % ("R1 router answers cart-drawer:open",
                                          len(live[RTR]["content"]), len(router)))

    if not a.apply:
        print("\nDRY RUN - nothing written.")
        return

    stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    bdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                        "backup-followups-%d-%s" % (a.theme, stamp))
    bdir = os.path.normpath(bdir)
    os.makedirs(bdir)
    for name in writes:
        io.open(os.path.join(bdir, name.replace("/", "__")), "w",
                encoding="utf-8", newline="").write(live[name]["content"])
    print("\nbackup -> %s" % bdir)

    failed = []
    for name, content in writes.items():
        res = M.upsert_text(a.theme, name, content)
        errs = res.get("userErrors") or []
        got = [f["filename"] for f in (res.get("upsertedThemeFiles") or [])]
        if errs or name not in got:
            failed.append(name)
            print("  !! REFUSED %s -> %s" % (name, json.dumps(errs)))
        else:
            print("  wrote %s (%d bytes)" % (name, len(content)))
    if failed:
        sys.exit("\nINCOMPLETE: %d file(s) refused. Restore from %s." % (len(failed), bdir))
    print("\nDONE")


if __name__ == "__main__":
    main()
