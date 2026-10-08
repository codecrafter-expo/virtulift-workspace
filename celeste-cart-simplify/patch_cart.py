"""
Celeste cart simplification - applies the agreed edits to a LOCAL copy of the
live theme's cart files. Nothing here touches Shopify; push_cart.py does that.

Base   : theme 146022301747 (MAIN, pulled 2026-10-05)
Target : theme 146156912691 "CART SIMPLIFY - from live Oct 5 (DO NOT PUBLISH)"

Every replacement asserts its expected occurrence count, so a drifted base
fails loudly instead of silently half-applying.
"""
import io, json, os, shutil, sys

ROOT = "C:/Users/keita/OneDrive/Desktop/celeste-cart-simplify"
NEW = ROOT + "/new"
ADDED = ROOT + "/added"   # files this change ADDS to the theme (no live counterpart)

changes = []

# True Classic's quick-add popup, as CSS. Appended to assets/hl-quick.css so it wins over
# the originals without editing them; deleting this block from the stylesheet reverts it.
TC_POPUP_CSS = r"""

/* ---------------------------------------------------------------------------
   TRUE CLASSIC QUICK-ADD POPUP - numbers measured from their <quick-modal>, in
   their own cart drawer at 375px, 2026-10-05.
   --------------------------------------------------------------------------- */
.hl-qk::backdrop { background: rgba(0, 0, 0, .5); }
.hl-qk[open] { position: fixed; inset: 0; width: 100%; max-width: 100%; height: 100%;
               max-height: 100%; margin: 0; padding: 0; border: 0; background: transparent; }
/* Their sheet sits 41px from the top of a 812px viewport - 771px tall - with only the
   top corners rounded. */
.hl-qk[open] > .hl-qk__inner { position: absolute; left: 0; right: 0; bottom: 0; top: 41px;
                               background: #FFF; border-radius: 10px 10px 0 0; overflow: hidden; }
.hl-qk__body { overflow-y: auto; -webkit-overflow-scrolling: touch; padding: 0 10px 16px; }
.hl-qk > .hl-qk__inner > .hl-qk__close { position: absolute; top: 12px; right: 12px; width: 32px;
  height: 32px; border-radius: 50%; background: #FFF; border: 1px solid #000; color: rgb(12, 10, 9);
  display: flex; align-items: center; justify-content: center; box-shadow: none; z-index: 2; }

/* Paired gallery: two 4/5 images side by side = their 188 x 234 at this width. */
.hl-qk__gallery { display: flex; gap: 0; margin: 0 -10px 10px; padding: 0; list-style: none;
                  overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; }
.hl-qk__gallery::-webkit-scrollbar { display: none; }
/* Their slide is a PAIR (grid 187.5px 187.5px), so one swipe moves TWO images. Snapping
   per image would advance one at a time, which is the thing that looked wrong. */
.hl-qk__g-slide { flex: 0 0 100%; display: grid; grid-template-columns: 1fr 1fr;
                  scroll-snap-align: start; scroll-snap-stop: always; }
.hl-qk__g-item { aspect-ratio: 4 / 5; background: rgb(219, 219, 219); overflow: hidden; display: block; }
.hl-qk__g-item img { width: 100%; height: 100%; object-fit: cover; display: block; }

.hl-qk__title { margin: 0 0 12px; font-size: 25px; line-height: 25px; font-weight: 600; color: #000; }
.hl-qk__promo { font-size: 14px; line-height: 21px; margin: 0 0 16px; }

/* Social-proof row, from their .pdp-review-stats:
   row flex gap 5px h24 14/16.8 w400; avatars 24px circles with a 2px white ring overlapping
   by -8.4px; items after the first separated by a 1px rgb(12,10,9) rule with 5px padding;
   the figures in <strong> at w700; one star, 15x15, fill rgb(255,191,91). */
.hl-qk__rv { display: flex; align-items: center; gap: 5px; min-height: 24px; margin: 0 0 16px;
             font-size: 14px; line-height: 16.8px; font-weight: 400; color: rgb(12, 10, 9); }
.hl-qk__rv-avatars { display: flex; align-items: center; flex: none; }
.hl-qk__rv-avatar { width: 24px; height: 24px; border-radius: 50%; border: 2px solid #FFF;
                    object-fit: cover; display: block; box-sizing: border-box; }
.hl-qk__rv-avatar + .hl-qk__rv-avatar { margin-left: -8.4px; }
.hl-qk__rv-list { display: flex; align-items: center; flex-wrap: wrap; min-width: 0; }
/* Their non-rating items are display:block - a flex item collapses the space between the
   bold figure and its label, printing "250k+Customers". Only the rating item is flex. */
.hl-qk__rv-item { display: block; padding: 0 5px; white-space: nowrap; }
.hl-qk__rv-item--rating { display: flex; align-items: center; gap: 4px; padding: 0 5px 0 0; }
.hl-qk__rv-value { display: inline; }
.hl-qk__rv-item + .hl-qk__rv-item { border-left: 1px solid rgb(12, 10, 9); }
.hl-qk__rv-value { font-weight: 700; display: inline; }
.hl-qk__rv-star { width: 15px; height: 15px; color: rgb(255, 191, 91); flex: none; }

/* Option groups sit 20px apart; the header is 20px tall, "Name:" then the choice in bold. */
.hl-qk__row { margin: 0 0 20px; }
.hl-qk__label { display: flex; align-items: center; justify-content: space-between; gap: 8px;
                min-height: 20px; margin: 0 0 8px; font-size: 14px; line-height: 20px; }
.hl-qk__label em { font-style: normal; font-weight: 700; color: rgb(12, 10, 9); }
.hl-qk__label .hl-qk__picked { font-weight: 700; }
.hl-qk__guide { font-size: 14px; line-height: 14px; text-decoration: underline;
                background: none; border: 0; padding: 0; color: rgb(12, 10, 9); cursor: pointer; }
.hl-qk__count { font-size: 14px; line-height: 14px; color: rgb(102, 102, 102); }

/* Their selector buttons: 40px tall, min 32 wide, 1px rgb(219,219,219), radius 5px. */
/* Their fieldset is flex-wrap: nowrap - every size sits on ONE line. Celeste's lists are
   longer than theirs (7 lengths, 8 sizes vs their 9 waists), so the row scrolls sideways
   instead of wrapping, which keeps the single line their layout depends on. */
.hl-qk__opts { display: flex; flex-wrap: nowrap; gap: 8px; overflow-x: auto;
               scrollbar-width: none; padding-bottom: 2px; }
.hl-qk__opts::-webkit-scrollbar { display: none; }
.hl-qk__opts > * { flex: none; }
.hl-qk__chip { min-width: 32px; height: 40px; padding: 6px 10px; display: inline-flex;
               align-items: center; justify-content: center; background: #FFF;
               border: 1px solid rgb(219, 219, 219); border-radius: 5px;
               font-size: 14px; line-height: 21px; font-weight: 400; color: rgb(12, 10, 9); }
.hl-qk__chip[aria-pressed="true"] { border-color: rgb(12, 10, 9);
                                    outline: 1px solid rgb(12, 10, 9); font-weight: 400; }

/* Colour swatches: 28px circles, selected ring 2px solid rgb(181,71,8). */
.hl-qk__opts--sw { gap: 8px; flex-wrap: wrap; overflow: visible; }
/* flex-basis beats width: the original rule is `flex: 0 0 34px`, so it has to be restated. */
.hl-qk__sw { flex: 0 0 28px; width: 28px; height: 28px; border-radius: 50%; border: 0; padding: 0;
             background: none; box-sizing: border-box; }
/* Their colour fill carries a 1px rgb(219,219,219) edge so a white swatch is still visible. */
.hl-qk__dot { width: 28px; height: 28px; border-radius: 50%; display: block; box-sizing: border-box;
              border: 1px solid rgb(219, 219, 219); box-shadow: none;
              background-size: cover; background-position: center; }
.hl-qk__sw[aria-pressed="true"] { outline: 2px solid rgb(181, 71, 8); outline-offset: 0; }

/* Price: their struck is 17/23.8 in rgb(102,112,133), the final 23/32.2 w700. */
.hl-qk__price { display: flex; align-items: baseline; gap: 8px; margin: 0 0 12px;
                font-size: 23px; line-height: 32.2px; font-weight: 700; color: rgb(12, 10, 9); }
.hl-qk__price s { margin: 0; font-size: 17px; line-height: 23.8px; font-weight: 400;
                  color: rgb(102, 112, 133); }

/* CTA inline, not a sticky footer: 44px tall, rgb(12,10,9), radius 5px, capitalized. */
.hl-qk__foot { position: static; margin: 0 0 12px; padding: 0; border: 0; background: none; }
/* min-height beats height: the original rule sets `min-height: 50px`. */
.hl-qk__add { width: 100%; height: 44px; min-height: 44px; padding: 10px 12px; box-sizing: border-box;
              background: rgb(12, 10, 9); color: #FFF; border: 0; border-radius: 5px;
              font-size: 16px; line-height: 24px; font-weight: 700; letter-spacing: normal;
              text-transform: capitalize; }
.hl-qk__add:disabled { background: #d5d5d8; color: #FFF; }

.hl-qk__full { display: block; margin: 0 0 20px 2px; padding: 0 0 16px;
               font-size: 14px; line-height: 21px; text-decoration: underline; color: rgb(12, 10, 9); }
"""

# Files that do not exist on the live theme are kept in added/ so a clean rebase
# (rm -rf new; cp live/* new/) followed by this script reproduces the build exactly.
for dirpath, _dirs, files in os.walk(ADDED):
    for fn in files:
        src = os.path.join(dirpath, fn)
        rel = os.path.relpath(src, ADDED).replace("\\", "/")
        dst = os.path.join(NEW, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        changes.append("  %-58s NEW FILE" % rel)


def read(p):
    return io.open(NEW + "/" + p, encoding="utf-8", newline="").read()


def write(p, s):
    io.open(NEW + "/" + p, "w", encoding="utf-8", newline="").write(s)


def nl(text, sample):
    """Match a multi-line anchor to the line endings the target file actually uses.

    These files are a mix: hl-bag.liquid is LF, hl-bag-pack.liquid is CRLF. A multi-line
    anchor written with \\n silently finds nothing in a CRLF file, which `sub` then reports
    as a drifted base. Normalising at the call site keeps the anchors readable here.
    """
    return text.replace("\n", "\r\n") if "\r\n" in sample else text


def sub(s, old, new, count, label):
    found = s.count(old)
    if found != count:
        sys.exit("FAIL [%s]: expected %d occurrence(s), found %d" % (label, count, found))
    changes.append("  %-58s x%d" % (label, count))
    return s.replace(old, new)


# ----------------------------------------------------------------------------
# 1. snippets/hl-bag-line.liquid
#    - cart line image + title stop being links out to the PDP
#    - the free-gift row loses its (already inert) +/- stepper
# ----------------------------------------------------------------------------
p = "snippets/hl-bag-line.liquid"
s = read(p)

s = sub(s,
        '<a class="hl-line__media" href="{{ item.url }}" tabindex="-1" aria-hidden="true">',
        '<div class="hl-line__media" aria-hidden="true">',
        2, "line image: <a> -> <div> (no PDP exit)")

# close the two media anchors (indentation differs between the two branches)
s = sub(s,
        """      {%- endif -%}
    </a>
    <div class="hl-line__info">""",
        """      {%- endif -%}
    </div>
    <div class="hl-line__info">""",
        1, "line image close (free/unavailable branch)")

s = sub(s,
        """    {%- endif -%}
  </a>
  <div class="hl-line__info">""",
        """    {%- endif -%}
  </div>
  <div class="hl-line__info">""",
        1, "line image close (normal branch)")

s = sub(s,
        '<a class="hl-line__title" href="{{ item.url }}" title="{{ line_name | escape }}">{{ line_name }}</a>',
        '<span class="hl-line__title" title="{{ line_name | escape }}">{{ line_name }}</span>',
        2, "line title: <a> -> <span> (no PDP exit)")

# free gift row: show the count, drop the dead stepper buttons
s = sub(s,
        """      {%- if unavailable -%}
        <button type="button" class="hl-line__remove-text" data-hl-remove-now>{{ s.remove_label | default: 'Remove' }}</button>
      {%- else -%}
        <div class="hl-stepper\"""",
        """      {%- if unavailable -%}
        <button type="button" class="hl-line__remove-text" data-hl-remove-now>{{ s.remove_label | default: 'Remove' }}</button>
      {%- elsif gift -%}
        {%- comment -%}
          Cart simplification 2026-10-05: both stepper buttons were already aria-disabled on a gift
          row, so they were decoration that read as broken. The count stays; the dead controls go.
        {%- endcomment -%}
        <span class="hl-stepper__val" aria-live="polite">{{ paid_units }}</span>
      {%- else -%}
        <div class="hl-stepper\"""",
        1, "free-gift row: drop the inert stepper")

write(p, s)

# ----------------------------------------------------------------------------
# 2. sections/hl-bag.liquid
# ----------------------------------------------------------------------------
p = "sections/hl-bag.liquid"
s = read(p)

# 2a. CHECKOUT (n) counts what the shopper chose, not the auto-added gift.
#     visible_count = paid_count + gift_qty (line 542/952), so paid_count is the honest number.
s = sub(s, "{{ s.checkout_label }} ({{ visible_count }})",
        "{{ s.checkout_label }} ({{ paid_count }})",
        2, "CHECKOUT count: visible_count -> paid_count")

# 2b. Payment icons: render only the curated list, not every enabled type.
#     The trailing loop is what pulled in bizum / mb_way on a US storefront.
s = sub(s,
        """  {%- for type in shop.enabled_payment_types -%}
    {%- unless pay_order_list contains type -%}<li>{{ type | payment_type_svg_tag: class: 'hl-pay__icon' }}</li>{%- endunless -%}
  {%- endfor -%}""",
        """  {%- comment -%}
    Cart simplification 2026-10-05: the catch-all loop appended every remaining enabled type,
    which on this shop meant bizum and mb_way (ES/PT rails) on a US bag - 12 badges over two
    rows. Only the curated pay_order list renders now; add a type to that list to show it.
  {%- endcomment -%}""",
        1, "payment icons: drop the catch-all loop")

s = sub(s,
        "assign pay_order = 'visa,master,american_express,discover,diners_club,paypal,google_pay,apple_pay,shopify_pay,amazon,venmo,klarna,afterpay,affirm'",
        "assign pay_order = 'visa,master,american_express,paypal,apple_pay,shopify_pay'",
        1, "payment icons: 14 -> 6 curated marks")

# 2c. The offer group header carries a link OUT of the bag, sitting directly above the
#     shopper's own items. Blanking settings does not kill it: b2g1_button has a
#     `| default: 'SHOP NOW'` fallback (Liquid's default treats "" as falsy), and in the
#     volume-ladder state the label is g_act - "Save More" / "Save Now!" - which comes from
#     a PRODUCT METAFIELD via hl-offer-copy, not from any theme setting at all.
#     The only change that holds for every offer state is to stop rendering the anchor.
s = sub(s,
        """                {%- if g_button != blank -%}
                  <a class="hl-group__link" href="{{ g_link }}" data-hl-offer-link>{{ g_button }}<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="m8.3 5.5 5.4 5.5-5.4 5.5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></a>
                {%- endif -%}""",
        """                {%- comment -%}
                  Cart simplification 2026-10-05: the group header link is not rendered. It read
                  "SHOP NOW" under Buy 2 Get 1 Free and "Save More" / "Save Now!" under the volume
                  ladder, and in every state it pointed at a collection page - an exit door above
                  the shopper's own items. g_button and g_link are still computed, so restoring it
                  is putting this anchor back.
                {%- endcomment -%}""",
        1, "offer group: header exit link removed (all states)")

# 2d. Remove the two bottom tip rows. They duplicated the top shipping bar and
#     linked out to /collections/bestsellers, and the gift row reported a LOSS
#     ("$164.10 away from a free Tote Bag") as the last line on the page.
start = s.index("      {%- comment -%} Free-shipping row {%- endcomment -%}")
end = s.index("  </div>\n\n  {%- comment -%} Change-variant sheet")
removed = s[start:end]
assert removed.count('class="hl-tip-row"') == 2, "expected exactly 2 tip rows, found %d" % removed.count('class="hl-tip-row"')
s = s[:start] + """      {%- comment -%}
        Cart simplification 2026-10-05: the two .hl-tip-row cards were removed.

        The first duplicated the free-shipping bar already rendered at the top of the bag.
        The second counted down to the next gift tier, which meant the LAST line on the page
        reported a failure ("You are $164.10 away from getting a free Tote Bag") even to a
        shopper who had just cleared both free shipping and the belt-bag tier.

        Both were <a> elements pointing at /collections/bestsellers, i.e. exit doors placed
        directly beneath the cart. The settings they read (tip_row_url, gift_row_url,
        gift_away_text, gift_met_text) are untouched, so restoring this block is a revert.
      {%- endcomment -%}

""" + s[end:]
changes.append("  %-58s x1" % "bottom tip rows: removed (2 rows, 350px)")

# 2e. Move the Free Gift group BELOW the shopper's own items.
#     It currently renders first, so an auto-added belt bag outranks the products they chose.
gift_start = s.index("          {%- if gift_keys != '' -%}\n            <section class=\"hl-group hl-group--gift\"")
gift_end = s.index("            </section>\n          {%- endif -%}\n", gift_start) + len("            </section>\n          {%- endif -%}\n")
gift_block = s[gift_start:gift_end]
assert gift_block.count("hl-group--gift") == 1
s = s[:gift_start] + s[gift_end:]

anchor = "          {%- comment -%} Round 7: no express checkout in the bag (Halara has none); the Secure Payment card follows the form. {%- endcomment -%}\n        </form>"
assert s.count(anchor) == 1, "form-close anchor not unique"
s = s.replace(anchor,
              """          {%- comment -%}
            Cart simplification 2026-10-05: the Free Gift group moved from FIRST to LAST inside
            the form. Rendered first, a 193px auto-added belt-bag card sat above the first product
            the shopper actually chose. The block itself is unchanged - same markup, same Liquid,
            same conditions - only its position in the form moved.
          {%- endcomment -%}
""" + gift_block + anchor, 1)
changes.append("  %-58s x1" % "Free Gift group: moved first -> last")

write(p, s)

# ----------------------------------------------------------------------------
# 3. templates/cart.json - settings only
# ----------------------------------------------------------------------------
p = "templates/cart.json"
d = json.loads(read(p))
main = d["sections"]["main"]
st = main["settings"]


def setting(k, v, why=""):
    old = st.get(k)
    st[k] = v
    changes.append("  %-58s %r -> %r" % ("cart.json: " + k, old, v))


# Owner's call 2026-10-05: the free gift is off entirely. True Classic's drawer has no gift
# group, and every tier reported a loss at this AOV. Blanking the product is what stops the
# sweep in hl-bag.js from awarding one; the group then has nothing to render.
setting("gift_tiers", "")
setting("gift_product", "")
setting("gift_variant_id", "")
setting("gift_threshold", 0)

# Shipping protection, on by default with an opt-out, as theirs is. Wired to the shop's own
# UNLISTED "Shipping protection" product (7920198287411 / variant 44745593192499, $4.90,
# requires_shipping false) - a real line the shop already sells, not an invented charge.
setting("protection_product", "kaching-cart-toggle")
setting("protection_default_on", True)
setting("protection_title", "Package Protection & Sustainability")

# the coupon-hunt line in the fixed footer, with no field anywhere in the bag
setting("coupon_note", "", "removed: no discount field exists in the bag")

# one offer sentence, in plain English
setting("offer_title", "Buy 2, Get 1 Free", "")
setting("b2g1_tip_unearned", "Add 3 items - the lowest-priced one is free.", "")

# recs: the rail is a CROSS-SELL, not more of what is already in the bag.
#
# Mory, 2026-10-06: "it feels a little repetitive to have leggings in the cart twice
# especially if they are basically the same product." Slot 1 was Sculpt Scrunch Lift
# Legging sitting beside the UltraSculpt legging the shopper already had - near-identical
# garments. All four slots were bottoms.
#
# Ranked from the shop's OWN orders (179 paid; diag_orders.py / diag_copurchase.py):
#   Sculpt Twist Crop Tank        8-10 units / 3-5 orders  <- #1 top AND #1 legging attach
# Caveat kept in the open: only 9% of paid orders contain 2+ distinct products and the
# best attach signal is 3 orders. That is directional, not significant. The ordering below
# therefore leans on category logic as much as on the counts.
#
# Slots 1-4 are tops, each a DIFFERENT silhouette so the rail cannot repeat itself:
#   1 strappy crop  2 flowy covering tank  3 built-in-bra tank  4 short-sleeve tee
# Bottoms move to 5-6, which is what raising the limit to 6 is for.
setting("recs_limit", 6, "4 -> 6 so the two bottoms still fit, at 5 and 6")
setting("rec_1", "ultrasculpt-twist-tank", "Sculpt Twist Crop Tank $19.95 - most-purchased top")
setting("rec_2", "celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743", "Ruched Cool-Touch Tank $19.95 - loose, covers the midsection")
setting("rec_3", "celeste-in-my-feels-tank-tops", "Everyday Padded Crop Tank $22.95 - built-in bra, A-D cups")
setting("rec_4", "celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134", "Cool-Touch Ruched Crew Top $22.95 - the only sleeved option")
setting("rec_5", "flex-wide-leg-jean", "bottoms move down to 5")
setting("rec_6", "atelier-flare-pant", "bottoms move down to 6")
for i in range(7, 11):
    setting("rec_%d" % i, "", "")
setting("recs_collection", "", "explicit slots only - no collection spillover")
setting("recs_label", "Buy 2, Get 1 Free", "every card now carries the same offer")

# totals: plain labels
# True Classic's rows read Subtotal / Discounts / Total - the collapsible row is the
# Subtotal and the always-visible one is the Total.
# Expected delivery. These are TRANSIT business days only: the section now derives the ship
# date itself (the same rule as Shopify's checkout estimate - ships today on a weekday before
# the 12:00 store-time cutoff, otherwise the next weekday) and then adds these days, skipping
# weekends. So they must equal the Standard rate's transit time of 3-5 business days, not the
# 4-8 calendar window the old three-line estimate needed.
# Their exact strings, verbatim.
setting("shipping_met_text", "Free Shipping unlocked.")
setting("recs_title", "Complete Your Fit")
setting("delivery_label", "Expected delivery")
setting("protection_title", "Package Protection & Sustainability")
setting("protection_sub", "Included in Protected Checkout")
setting("protection_optout", "Checkout without package protection")
setting("delivery_min_days", 3, "transit business days - matches the Standard rate and checkout")
setting("delivery_max_days", 5, "")
setting("totals_subtotal", "Subtotal", "their collapsible row label")
setting("totals_total", "Total", "their always-visible row label")

# trust strip: 3 stacked messages above the products -> 1
# Owner's call 2026-10-05: no trust strip at all. True Classic's drawer runs the shipping
# bar straight into "Your Items"; the 30-day line sat between them and has no counterpart.
main["block_order"] = []
main["blocks"] = {}
changes.append("  %-58s %s" % ("cart.json: block_order", "trust strip removed entirely"))

write(p, json.dumps(d, indent=2, ensure_ascii=False) + "\n")

# ============================================================================
# PHASE 2 - True Classic pack pattern.
# One product = one card. Several colours/sizes of that product collapse behind
# a "Show N items" disclosure, which is where the per-variant controls live.
# ============================================================================

# 4. hl-bag-line.liquid - drop "+ Add another"; name the colour inside a pack.
p = "snippets/hl-bag-line.liquid"
s = read(p)

a_start = s.index('  {%- comment -%}\n    "+ ADD ANOTHER"')
a_end = s.index("  {%- endunless -%}\n", s.index('class="hl-line__again"')) + len("  {%- endunless -%}\n")
block = s[a_start:a_end]
assert block.count('class="hl-line__again"') == 1 and block.count("{%- unless gift or free_line -%}") == 1, \
    "Add-another block boundaries drifted"
s = s[:a_start] + """  {%- comment -%}
    Cart simplification 2026-10-05: "+ ADD ANOTHER" removed at the owner's request.
    It was a second add surface on every row, opening the quick-view sheet, on top of
    the stepper's "+", the offer card's own prompt and the COMPLETE YOUR LOOK rail.
    assets/hl-quick.js and the [data-hl-quick] handler are untouched - the rail still
    uses them - so restoring this is a matter of putting the button back.
  {%- endcomment -%}
""" + s[a_end:]
changes.append("  %-58s x1" % '"+ Add another" removed from every line')

# NOTE: sub-rows no longer render through hl-bag-line - hl-bag-pack emits its own
# component markup to True Classic's spec - so the old in_pack chip branch is gone.

write(p, s)

# 5. hl-bag.liquid - both item groups render through hl-bag-pack.
p = "sections/hl-bag.liquid"
s = read(p)

# 28. ONE "Your Items (N)" group, as theirs. Their drawer has a single heading over every
#     line; ours split them across the offer group and an "Items" group, which is the last
#     structural difference. The offer is still named on each row by the red dashed chip,
#     which reads the discount Shopify actually applied, so nothing is lost by merging.
#     Verified first: nothing in hl-bag.js or hl-bag.css reads the data-hl-offer-* attributes.
s = sub(s,
        """              {%- assign keys = other_keys | split: ',' -%}
              {%- for item in cart.items reversed -%}
                {%- if keys contains item.key -%}
                  {%- assign stable_index = cart.items.size | minus: forloop.index0 -%}
                  {%- render 'hl-bag-line', item: item, s: s, in_offer: false, index: stable_index -%}
                {%- endif -%}
              {%- endfor -%}""",
        """              {%- comment -%}
                Cart simplification 2026-10-05: lines render through hl-bag-pack, which collapses a
                product occupying SEVERAL lines (colours / sizes) into one summary row with a
                "Show N items" disclosure. A product with a single line is unaffected.
                member_keys is comma-delimited at BOTH ends so a probe cannot match a key prefix.
              {%- endcomment -%}
              {%- comment -%}
                Every line the shopper chose - offer and non-offer alike - minus the awarded
                gift and anything unavailable, which keep their own groups below.
              {%- endcomment -%}
              {%- assign other_member_keys = ',' -%}
              {%- for item in cart.items -%}
                {%- unless gift_key_list contains item.key -%}
                  {%- unless unavailable_keys contains item.key -%}
                    {%- comment -%}
                      Shipping protection is a real cart line - that is how it charges - but it
                      is NOT one of the shopper's items. True Classic's never appears in the
                      list either; it lives only on the footer line. Skip it here.
                    {%- endcomment -%}
                    {%- assign is_protection = false -%}
                    {%- if protection != blank and item.product_id == protection.id -%}{%- assign is_protection = true -%}{%- endif -%}
                    {%- unless is_protection -%}
                      {%- assign other_member_keys = other_member_keys | append: item.key | append: ',' -%}
                    {%- endunless -%}
                  {%- endunless -%}
                {%- endunless -%}
              {%- endfor -%}
              {%- render 'hl-bag-pack', member_keys: other_member_keys, s: s, in_offer: false -%}""",
        1, "Items group -> hl-bag-pack")

s = sub(s,
        """              {%- for item in cart.items reversed -%}
                {%- assign g_probe = ',' | append: item.key | append: g_probe_tail -%}
                {%- if og_map contains g_probe -%}
                  {%- assign stable_index = cart.items.size | minus: forloop.index0 -%}
                  {%- render 'hl-bag-line', item: item, s: s, in_offer: true, offer_label: g_title, offer_link: g_link, index: stable_index -%}
                {%- endif -%}
              {%- endfor -%}""",
        """              {%- comment -%}
                Cart simplification 2026-10-05: membership is resolved here (og_map is this group's
                own probe table and only this scope can read it), then handed to hl-bag-pack as a
                flat key list so the pack logic is shared with the Items group.
              {%- endcomment -%}
              {%- assign g_member_keys = ',' -%}
              {%- for item in cart.items -%}
                {%- assign g_probe = ',' | append: item.key | append: g_probe_tail -%}
                {%- if og_map contains g_probe -%}
                  {%- assign g_member_keys = g_member_keys | append: item.key | append: ',' -%}
                {%- endif -%}
              {%- endfor -%}
              {%- render 'hl-bag-pack', member_keys: g_member_keys, s: s, in_offer: true, offer_label: g_title, offer_link: g_link -%}""",
        1, "Offer group -> hl-bag-pack")

write(p, s)

# 6. hl-bag.css - pack styles, in the theme's own idiom (white card, #333, #DDD rules).
p = "assets/hl-bag.css"
s = read(p)
assert ".hl-pack" not in s, "pack CSS already present"
s = s.rstrip() + """

/* ---------------------------------------------------------------------------
   TRUE CLASSIC CART ROW - built to numbers measured from trueclassictees.com's
   own cart (DOM + computed styles) at a 375px viewport, 2026-10-05:

     .cart-item                    padding 0 15px, gap 5px, margin 15px 0
     main image                    86 x 108, radius 10px, x=16
     info column                   x=109
     .cart-item__name              13.6px / 15.2px, w700, margin-bottom 2px
     .cart-item__variant-title     12px / 18px, w400
     .cart-item__price-wrapper     14px / 21px, right aligned
     .cart-item__quantity          margin-top 10px; qty-wrapper margin-right 10px
     summary h3                    14px / 21px, w400, margin-top 16px, h 21
     .cart-item__component-item    h 39px
     .cart-item__component-image   32 x 32, radius 4px
     .cart-item__component-body    x=147  (6px gap)
     .cart-item__component-title   13px / 19.5px, w400; colour span w700
     text colour                   rgb(12, 10, 9)
   --------------------------------------------------------------------------- */
/* NO horizontal padding here. Their .cart-item carries `padding: 0 15px` because it sits
   flush against the drawer edge; our card is already inside .hl-group, which supplies
   `padding: 12px 10px`. Adding both pushed the info column to x=126 against their x=109 and
   cost the product name 22px of width, which is what made a long title wrap to two lines. */
.hl-tc { display: flex; gap: 5px; margin: 15px 0; color: rgb(12, 10, 9); align-items: flex-start; }
.hl-tc__media { flex: none; width: 86px; }
.hl-tc__img { width: 86px; height: 108px; object-fit: cover; border-radius: 10px; display: block; background: #EBEBEB; }
.hl-tc__info { flex: 1; min-width: 0; padding-left: 2px; }

/* On their row the struck price sits level with the VARIANT line, not with the title - the
   two are on the same row. A fixed top padding reproduces that only while the title is one
   line, which is true of every True Classic name but not of Celeste's longer ones. A
   two-row grid anchors the prices to the variant whatever the title does; `display:contents`
   lifts the name and variant out of their wrapper so both become grid items. */
.hl-tc__head { display: grid; grid-template-columns: minmax(0, 1fr) auto; column-gap: 8px; }
.hl-tc__names { display: contents; }
.hl-tc__name { grid-column: 1; grid-row: 1; }
.hl-tc__variant { grid-column: 1; grid-row: 2; }
.hl-tc__prices { grid-column: 2; grid-row: 2; align-self: start; }
/* Row 3, spanning both columns and pinned right: keeps the chip's width off the price
   column, which is what was starving the product name. */
.hl-tc__discounts { grid-column: 1 / -1; grid-row: 3; justify-self: end; }
/* Owner's call 2026-10-05: the name is ALWAYS one line, as every True Classic name is.
   A title wider than the column is clipped with an ellipsis - that is the only CSS-only way
   to hold one line. The real fix for the few titles that overflow is a shorter title; the
   column is already slightly wider than theirs. */
.hl-tc__name { display: block; font-size: 13.6px; line-height: 15.2px; font-weight: 700;
               color: rgb(12, 10, 9); margin: 0 0 2px;
               white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hl-tc__variant { display: block; font-size: 12px; line-height: 18px; font-weight: 400; color: rgb(12, 10, 9); }
/* Measured on their row: struck 14/14 w400 rgb(55,55,55); final 14/14 w400 rgb(0,0,0) -
   the final price is NOT bold - and the two sit 5px apart, the struck one level with the
   variant line rather than with the title. */
.hl-tc__prices { text-align: right; font-size: 14px; line-height: 14px; }
.hl-tc__was { display: block; font-size: 14px; line-height: 14px; font-weight: 400;
              color: rgb(55, 55, 55); text-decoration: line-through; margin: 0 0 5px; }
.hl-tc__now { display: block; font-size: 14px; line-height: 14px; font-weight: 400; color: rgb(0, 0, 0); }
.hl-tc__now--free { color: #B63132; font-weight: 700; }

.hl-tc__qty { display: flex; align-items: center; margin-top: 10px; }
.hl-tc__qty-wrap { margin-right: 10px; }
/* Their select is 50 x 32 with a 1px rgb(230,230,230) edge at radius 5px, text 16/16. */
.hl-tc__select { height: 32px; width: 50px; min-width: 50px; padding: 0 21.6px 0 8px;
                 border: 1px solid rgb(230, 230, 230); border-radius: 5px; box-sizing: border-box;
                 font-size: 16px; line-height: 16px; color: rgb(12, 10, 9); background-color: #FFF; appearance: none;
                 background-image: url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath d='M1.5 4 6 8.4 10.5 4' fill='none' stroke='%230C0A09' stroke-width='1.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
                 background-repeat: no-repeat; background-position: right 8px center; }
/* Their Remove is small and grey: 12/12 w400 rgb(56,56,56), underlined, 10px right of the select. */
.hl-tc__remove { font-size: 12px; line-height: 12px; font-weight: 400; color: rgb(56, 56, 56);
                 text-decoration: underline; background: none; border: 0; padding: 0; cursor: pointer; }

.hl-tc__components-wrap { margin-top: 16px; }
.hl-tc__details > summary { list-style: none; cursor: pointer; }
.hl-tc__details > summary::-webkit-details-marker { display: none; }
.hl-tc__summary-text { display: flex; align-items: center; gap: 6px; height: 21px; margin: 0;
                       font-size: 14px; line-height: 21px; font-weight: 400; color: rgb(12, 10, 9); }
.hl-tc__chev { flex: none; transition: transform .18s ease; }
.hl-tc__details[open] .hl-tc__chev { transform: rotate(180deg); }
.hl-tc__details:not([open]) .hl-tc__t-hide { display: none; }
.hl-tc__details[open] .hl-tc__t-show { display: none; }

.hl-tc__components { list-style: none; margin: 6px 0 0; padding: 0; }
.hl-tc__component { display: flex; align-items: center; gap: 6px; height: 39px; }
.hl-tc__component-image { flex: none; width: 32px; height: 32px; border-radius: 4px; overflow: hidden; background: #EBEBEB; }
.hl-tc__component-image img { width: 100%; height: 100%; object-fit: cover; display: block; }
.hl-tc__component-body { min-width: 0; }
.hl-tc__component-title { font-size: 13px; line-height: 19.5px; font-weight: 400; color: rgb(12, 10, 9); }
.hl-tc__component-qty,
.hl-tc__component-color { font-weight: 700; }

@media (prefers-reduced-motion: reduce) { .hl-tc__chev { transition: none; } }

/* The red dashed discount chip, from their .discounts__discount:
   11px/11px w400, rgb(151,27,27), 1px dashed rgb(191,191,191), radius 2px, pad 3px 6px. */
.hl-tc__discounts { list-style: none; margin: 4px -2px 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 4px; }
.hl-tc__discount { display: inline-flex; align-items: center; font-size: 11px; line-height: 11px; font-weight: 400;
                   color: rgb(151, 27, 27); border: 1px dashed rgb(191, 191, 191); border-radius: 2px; padding: 3px 6px; }

/* ---------------------------------------------------------------------------
   COMPLETE YOUR FIT - True Classic's `cdcyf` component, measured from their cart
   drawer at 375px on 2026-10-05:

     .cdcyf                 flex column, gap 8px, padding 14px 18px 16px,
                            border-top 1px solid rgb(229,224,213)
     .cdcyf__header         flex, gap 8px, h 25   (heading left, arrows right)
     .cdcyf__title          16px / 17.6px w700
     .cdcyf__badge          bg rgb(224,83,31), #FFF, 10px/14px w700, pad 2px 7px, radius 4px
     .cdcyf__arrows         flex, gap 8px
     .cdcyf__arrow          60 x 25, bg rgba(255,255,255,.6), 1px solid rgb(219,219,219), radius 6px
     .cdcyf__list           flex, gap 8px, overflow auto
     .cdcyf__item           107 x 214, #FFF, 1px solid rgb(229,224,213), radius 10px
     .cdcyf__media-wrapper  aspect-ratio 4/5, bg rgb(237,237,235), relative
     quick add              36x36 box, inner button 28x28, bg rgb(65,65,65), radius 27px
     h4                     12px/15px w700, pad 8px 8px 0, -webkit-line-clamp 2
     .cdcyf__price          flex gap 4px, pad 2px 8px 8px, 12px/14.4px, rgb(102,102,102)
     .cdcyf__price-final    w600;  .cdcyf__price-discount  w600, rgb(151,27,27), own line
   --------------------------------------------------------------------------- */
.hl-cyf { display: flex; flex-direction: column; gap: 8px; padding: 14px 18px 16px;
          border-top: 1px solid rgb(229, 224, 213); color: rgb(12, 10, 9); }
.hl-cyf__header { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 25px; }
.hl-cyf__heading { display: flex; align-items: center; gap: 8px; }
.hl-cyf__title { font-size: 16px; line-height: 17.6px; font-weight: 700; margin: 0; text-align: left; color: rgb(12, 10, 9); }
.hl-cyf__badge { background: rgb(224, 83, 31); color: #FFF; font-size: 10px; line-height: 14px; font-weight: 700;
                 padding: 2px 7px; border-radius: 4px; }
.hl-cyf__arrows { display: flex; gap: 8px; flex: none; }
.hl-cyf__arrow { width: 60px; height: 25px; display: inline-flex; align-items: center; justify-content: center;
                 background: rgba(255, 255, 255, .6); border: 1px solid rgb(219, 219, 219); border-radius: 6px;
                 color: rgb(12, 10, 9); cursor: pointer; padding: 0; }
.hl-cyf__wrap { position: relative; }
.hl-cyf__list { display: flex; gap: 8px; overflow-x: auto; list-style: none; margin: 0; padding: 0;
                scroll-behavior: smooth; -webkit-overflow-scrolling: touch; scrollbar-width: none; }
.hl-cyf__list::-webkit-scrollbar { display: none; }
.hl-cyf__item { flex: none; width: 107px; background: #FFF; border: 1px solid rgb(229, 224, 213);
                border-radius: 10px; overflow: hidden; }
.hl-cyf__trigger { display: block; color: inherit; text-decoration: none; cursor: pointer; }
.hl-cyf__media-wrapper { position: relative; aspect-ratio: 4 / 5; background: rgb(237, 237, 235); overflow: hidden; }
.hl-cyf__media, .hl-cyf__media img { width: 100%; height: 100%; display: block; object-fit: cover; }
.hl-cyf__quick-add { position: absolute; right: 0; bottom: 0; width: 36px; height: 36px; padding: 4px;
                     display: flex; align-items: center; justify-content: center; }
.hl-cyf__add { width: 28px; height: 28px; border-radius: 27px; background: rgb(65, 65, 65); color: #FFF;
               display: flex; align-items: center; justify-content: center; }
.hl-cyf__title-card { }
/* Owner's call 2026-10-05: card titles are ONE line, never wrapping. True Classic clamp
   theirs to two, but their names are short enough that it rarely shows. */
h4.hl-cyf__title { font-size: 12px; line-height: 15px; font-weight: 700; margin: 0; padding: 8px 8px 0;
                   color: rgb(12, 10, 9); display: block;
                   white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
h4.hl-cyf__title span { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hl-cyf__price { display: flex; flex-wrap: wrap; gap: 4px; padding: 2px 8px 8px;
                 font-size: 12px; line-height: 14.4px; color: rgb(102, 102, 102); }
.hl-cyf__price s { font-weight: 400; color: rgb(102, 102, 102); text-decoration: line-through; }
.hl-cyf__price-final { font-weight: 600; color: rgb(102, 102, 102); }
/* The offer label stays on ONE line. The card's usable width is 89px (107 less the 1px
   borders and 8px of padding each side), and "Buy 2, Get 1 Free" needs ~95px at 12px - so
   this row drops to 10.5px, where it measures 86.4px and fits with room to spare. 11px was
   tried first and measured 90.5px - one pixel over, so it clipped.
   The volume-ladder label ("Buy 2, 10% Off | Buy 3, 20% Off") needs 155px even at 10px and
   cannot fit a 107px card at any readable size; it ellipsises rather than wrapping. The rail
   is restricted to Buy 2 Get 1 Free products, so it should never appear. */
.hl-cyf__price-discount { flex: 0 0 100%; min-width: 0; font-size: 10.5px; line-height: 14px;
                          font-weight: 600; color: rgb(151, 27, 27);
                          white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* ---------------------------------------------------------------------------
   THE SHELL - background, type scale and the shipping bar, measured from True
   Classic's cart drawer at 375px, 2026-10-05:

     body / drawer       Modernist, 16px/24px w400, colour rgb(12,10,9)
     .drawer__inner      background #FFF  (no grey page, no cards)
     cart-drawer-gwp     background #FFF, padding 15px
     .gwp-bar__heading   15px/22.5px w700, colour #000, text-align CENTER,
                         margin -25px 0 4px
     .gwp-bar__content   height 10, background rgb(217,217,217), radius 100px
     .gwp-bar__progress::after   background rgb(111,174,74)
     .cart__contents__heading    14px/21px w700, margin 10px 18px
     .cart-item          padding 0 15px, margin 15px 0

   TYPEFACE: theirs is SK Modernist, a licensed commercial webfont served from
   their own CDN - it cannot be copied here. Jost is the substitute: the same
   geometric-sans genre, already loaded by this theme (so no extra request), and
   it carries the 700 weight the headings need. Every size, weight, colour,
   line-height and spacing below is theirs exactly.
   --------------------------------------------------------------------------- */
/* SK Modernist - True Classic's typeface, by Sean Kane. The $0+ download on the designer's
   Gumroad is a DESKTOP/Regular-only licence; web embedding needs a paid Web License
   ($25 / $37.50 / $50 by monthly pageview tier). The files are therefore NOT in this theme.

   These @font-face rules are DELIBERATELY COMMENTED OUT. Live they produced 36 x 404 per
   cart view: a declared-but-missing @font-face is re-requested for every element that asks
   for that weight, and `font-display: swap` means the browser retries rather than giving up.
   The rules below are correct as written - to switch the cart to SK Modernist, buy the Web
   License, upload the three .woff2 files to the theme's assets, and delete the two comment
   markers wrapping this block. Nothing else changes: every rule already names
   "SK Modernist" first and falls through to Jost, the same geometric-sans genre, until then.
     sk-modernist-light.woff2    (300)
     sk-modernist-regular.woff2  (400)
     sk-modernist-bold.woff2     (700) */
/* --- uncomment from here once the files are uploaded ---
@font-face { font-family: "SK Modernist"; font-style: normal; font-weight: 300; font-display: swap;
             src: url("sk-modernist-light.woff2") format("woff2"); }
@font-face { font-family: "SK Modernist"; font-style: normal; font-weight: 400; font-display: swap;
             src: url("sk-modernist-regular.woff2") format("woff2"); }
@font-face { font-family: "SK Modernist"; font-style: normal; font-weight: 700; font-display: swap;
             src: url("sk-modernist-bold.woff2") format("woff2"); }
    --- to here --- */

.hl-bag, .hl-bag .hl-body {
  background: #FFF; color: rgb(12, 10, 9);
  font-family: "SK Modernist", Jost, "Helvetica Neue", Helvetica, Arial, sans-serif;
  font-size: 16px; line-height: 24px; font-weight: 400;
}
.hl-hdr--bag .hl-hdr__drawer, .hl-hdr--bag .hl-hdr__wordmark {
  font-family: "SK Modernist", Jost, "Helvetica Neue", Helvetica, Arial, sans-serif;
}
.hl-bag .hl-body { padding: 0; }

/* Their groups are flat on white - no card, no radius, no grey page behind. */
.hl-bag .hl-group { background: #FFF; border-radius: 0; padding: 0; margin: 0; box-shadow: none; }
.hl-bag .hl-group__head { padding: 0 18px; }
.hl-bag .hl-group__title { font-family: inherit; font-size: 14px; line-height: 21px; font-weight: 700;
                           color: rgb(12, 10, 9); margin: 10px 0; }
/* With the group's padding gone, the row carries their .cart-item padding itself. */
.hl-bag .hl-tc { padding: 0 15px; }
.hl-bag .hl-groups { background: #FFF; }

/* Free shipping bar. */
/* The original .hl-bsc-ship rule (and a longhand elsewhere) use !important, so padding and
   margin have to be stated the same way to reach their flat 15px / 0. */
.hl-bag .hl-bsc-ship { background: #FFF !important; border-radius: 0 !important;
                       padding: 15px !important; margin: 0 !important; }
.hl-bag .hl-bsc-ship, .hl-bag .hl-trust, .hl-bag .hl-group, .hl-bag .hl-groups { font-family: inherit; }
.hl-bag .hl-bsc-ship p { font-size: 15px; line-height: 22.5px; font-weight: 700;
                         color: #000; text-align: center; margin: 0 0 4px; }
.hl-bag .hl-bsc-ship__track { height: 10px; background: rgb(217, 217, 217); border-radius: 100px; }
.hl-bag .hl-bsc-ship__fill { background: rgb(111, 174, 74); border-radius: 100px; }

/* The surfaces that sat on the old grey page. */
.hl-bag .hl-trust { background: #FFF; }
.hl-bag .hl-recs, .hl-bag .hl-promos, .hl-bag .hl-payout { background: #FFF; }
.hl-bag .hl-foot { background: #FFF; }

/* ---------------------------------------------------------------------------
   DRAWER HEADER + FOOTER TOTALS - measured from True Classic's cart drawer, 375px.
     .drawer__header   h46, bg rgb(250,250,250), padding 15px,
                       border-bottom 1px solid rgb(219,219,219)
     wordmark          70 x 15 at x=15, rgb(12,10,9)
     .drawer__close    24 x 24, right
     .drawer__footer   padding 15px
     table             14px; th/td padding 2px 0; th left, td right
     toggle            11.2px, rgb(102,102,102), underlined, margin-left 3px
     red               rgb(151,27,27)
     checkout          345 x 50, rgb(12,10,9), radius 5px, padding 15px 24px,
                       uppercase, letter-spacing 0.64px
   --------------------------------------------------------------------------- */
.hl-hdr__drawer { display: flex; align-items: center; justify-content: space-between;
                  height: 46px; padding: 15px; box-sizing: border-box;
                  background: rgb(250, 250, 250); border-bottom: 1px solid rgb(219, 219, 219); }
.hl-hdr__wordmark { font-size: 17px; line-height: 15px; font-weight: 700; letter-spacing: .02em;
                    color: rgb(12, 10, 9); text-decoration: none; white-space: nowrap; }
.hl-hdr__drawer-close { width: 24px; height: 24px; display: inline-flex; align-items: center;
                        justify-content: center; background: none; border: 0; padding: 0;
                        color: rgb(12, 10, 9); cursor: pointer; }

.hl-sum { margin: 0 0 10px; }
.hl-sum__table { width: 100%; border-collapse: collapse; font-size: 14px; color: rgb(12, 10, 9); }
.hl-sum__table th { padding: 2px 0; text-align: left; font-weight: 400; }
.hl-sum__table td { padding: 2px 0; text-align: right; }
.hl-sum__table.is-collapsed [data-hl-sum-row] { display: none; }
.hl-sum__red { color: rgb(151, 27, 27); }
.hl-sum__now { padding-left: 5px; color: rgb(151, 27, 27); }
.hl-sum__table s { color: rgb(12, 10, 9); text-decoration: line-through; }
.hl-sum__toggle { margin-left: 3px; padding: 0; background: none; border: 0; cursor: pointer;
                  font-size: 11.2px; line-height: normal; color: rgb(102, 102, 102);
                  text-decoration: underline; }
/* Their `.cart-summary .expected-shipping__text` is colour rgb(69,133,30), weight 700. */
.hl-sum__ship { display: inline-flex; align-items: center; gap: 6px;
                color: rgb(69, 133, 30); font-weight: 700; }
.hl-sum__ship svg { flex: none; }
.hl-sum__ship-date { font-weight: 700; }

/* Shipping protection, to their footer line:
     name  13.6/13.6 w400 rgb(102,102,102);  price right, same;
     sub   9.6/9.6 w400 rgb(102,102,102);    block margin-top -5px
     optout 12.8/19.2 w400 rgb(102,102,102), underlined, CENTRED, margin-top 10px */
.hl-sum__protect { margin: -5px 0 0; }
.hl-sum__protect-row { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
.hl-sum__protect-name,
.hl-sum__protect-price { font-size: 13.6px; line-height: 13.6px; font-weight: 400; color: rgb(102, 102, 102); }
.hl-sum__protect-sub { display: block; margin-top: 8px; font-size: 9.6px; line-height: 9.6px;
                       font-weight: 400; color: rgb(102, 102, 102); }
/* The (i) button and its sheet. Banner / centred heading / headed blocks / policy footer,
   the shape of theirs; the words are settings. */
.hl-sum__protect-info { display: inline-flex; align-items: center; vertical-align: middle;
                        margin-left: 4px; padding: 0; background: none; border: 0;
                        color: rgb(102, 102, 102); cursor: pointer; }
.hl-pinfo { position: fixed; inset: 0; z-index: 60; display: flex; align-items: center; justify-content: center; }
.hl-pinfo[hidden] { display: none; }
.hl-pinfo__mask { position: absolute; inset: 0; background: rgba(0, 0, 0, .5); }
.hl-pinfo__panel { position: relative; width: calc(100% - 30px); max-width: 345px; max-height: 80vh;
                   display: flex; flex-direction: column; background: #FFF; border-radius: 8px; overflow: hidden; }
.hl-pinfo__banner { position: relative; display: flex; align-items: center; min-height: 64px;
                    padding: 14px 44px 14px 16px; background: rgb(34, 38, 45); color: #FFF; }
.hl-pinfo__banner-title { font-size: 20px; line-height: 22px; font-weight: 700; }
.hl-pinfo__close { position: absolute; top: 12px; right: 12px; width: 26px; height: 26px;
                   display: inline-flex; align-items: center; justify-content: center;
                   border-radius: 50%; background: rgb(12, 10, 9); color: #FFF; border: 0; cursor: pointer; }
.hl-pinfo__body { padding: 16px; overflow-y: auto; -webkit-overflow-scrolling: touch; }
.hl-pinfo__title { margin: 0 0 12px; font-size: 14px; line-height: 20px; font-weight: 700;
                   text-align: center; color: rgb(12, 10, 9); }
.hl-pinfo__intro { margin: 0 0 14px; font-size: 13.6px; line-height: 20px; color: rgb(12, 10, 9); }
.hl-pinfo__block { margin: 0 0 14px; }
.hl-pinfo__h { margin: 0 0 2px; font-size: 13.6px; line-height: 20px; font-weight: 700; color: rgb(12, 10, 9); }
.hl-pinfo__p { margin: 0; font-size: 13.6px; line-height: 20px; color: rgb(12, 10, 9); }
.hl-pinfo__foot { display: flex; align-items: center; justify-content: center; gap: 8px;
                  padding: 10px 16px 14px; font-size: 11px; line-height: 16px; color: rgb(102, 102, 102); }
.hl-pinfo__foot a { color: rgb(102, 102, 102); text-decoration: none; }

.hl-sum__optout { display: block; width: 100%; margin: 10px 0 0; padding: 0; background: none; border: 0;
                  font-size: 12.8px; line-height: 19.2px; font-weight: 400; color: rgb(102, 102, 102);
                  text-decoration: underline; text-align: center; cursor: pointer; }

.hl-foot__ctas { margin: 12px 0 0; }
/* Three classes deep on purpose: sections/hl-bag.liquid carries an inline <style> block that
   renders AFTER this stylesheet, so a two-class selector loses the tie and the button kept
   the theme's navy instead of their rgb(12,10,9). Same reason for the footer padding. */
.hl-bag .hl-foot { padding: 15px; }
.hl-bag .hl-foot__ctas .hl-foot__checkout { width: 100%; height: 50px; min-height: 50px; display: flex;
  align-items: center; justify-content: center; margin: 0; padding: 15px 24px; box-sizing: border-box;
  /* The original .hl-foot__checkout rule marks background, font-weight and letter-spacing
     !important, which beats any specificity - so these three have to match it. */
  background: rgb(12, 10, 9) !important; color: #FFF; border: 0; border-radius: 5px;
  font-size: 16px; line-height: 16px; font-weight: 400 !important; text-transform: uppercase;
  letter-spacing: 0.64px !important; text-decoration: none; }

/* Owner's call 2026-10-05: no Secure Payment block. True Classic's drawer carries no
   payment badges at all - not in the body and not in the desktop summary card. */
.hl-payout, .hl-bag .hl-pay { display: none !important; }
"""
write(p, s)
changes.append("  %-58s x1" % "hl-bag.css: pack styles appended")

# 7b. hl-bag.js - the True Classic row's own two controls.
#     Remove clears EVERY line of that product (their Remove clears the pack), and the
#     qty <select> binds to the single line that owns the card. Both go through the
#     existing post/enqueue path, so they inherit the busy lock and the rerender.
p = "assets/hl-bag.js"
s = read(p)

s = sub(s,
        "      if ((el = q('[data-hl-recs-nav]'))) return this.scrollRecs(Number(el.dataset.hlRecsNav));",
        """      if ((el = q('[data-hl-pack-remove]'))) return this.removePack(el);
      if ((el = q('[data-hl-recs-nav]'))) return this.scrollRecs(Number(el.dataset.hlRecsNav));""",
        1, "hl-bag.js: route the pack Remove")

s = sub(s,
        "    closeAll() {",
        """    /* Cart simplification 2026-10-05: True Classic's Remove clears the whole pack. A
       Celeste "pack" is several cart lines, so every key goes to zero in ONE
       /cart/update.js rather than N sequential /cart/change.js calls - one request, one
       re-render, and no intermediate state where half the product is gone. */
    removePack(el) {
      const keys = (el.getAttribute('data-hl-pack-remove') || '').split(',').filter(Boolean);
      if (!keys.length) return undefined;
      const updates = {};
      keys.forEach((k) => { updates[k] = 0; });
      return this.enqueue(() => this.post('/cart/update.js', { updates }));
    }

    /* The qty <select> only renders when ONE line owns the card, which is the shape their
       design was drawn for; data-key names that line. */
    changePackQty(sel) {
      const key = sel.getAttribute('data-key');
      const qty = Number(sel.value);
      if (!key || !(qty >= 0)) return undefined;
      return this.enqueue(() => this.post('/cart/change.js', { id: key, quantity: qty }));
    }

    closeAll() {""",
        1, "hl-bag.js: removePack + changePackQty")

# The qty control is a <select>, so it fires `change`, not `click`. The element already
# has a change listener for the shipping-protection toggle; the pack select joins it.
s = sub(s,
        "      this.addEventListener('change', (e) => { if (e.target.matches('[data-hl-protection]')) this.toggleProtection(e.target); });",
        """      this.addEventListener('change', (e) => {
        if (e.target.matches('[data-hl-protection]')) return this.toggleProtection(e.target);
        if (e.target.matches('[data-hl-pack-qty]')) return this.changePackQty(e.target);
        return undefined;
      });""",
        1, "hl-bag.js: bind the pack qty select to `change`")

write(p, s)

# 7. hl-bag.js - keep open packs open across a re-render.
#    rerender() replaces innerHTML wholesale, so <details open> is lost on every
#    quantity change. Captured and restored beside the existing detailsOpen handling.
p = "assets/hl-bag.js"
s = read(p)

s = sub(s,
        "      const detailsOpen = !desktop.matches && !!this.querySelector('[data-hl-details]') && !this.querySelector('[data-hl-details]').hidden;",
        """      const detailsOpen = !desktop.matches && !!this.querySelector('[data-hl-details]') && !this.querySelector('[data-hl-details]').hidden;
      // Cart simplification 2026-10-05: rerender() replaces innerHTML, so an expanded pack
      // would snap shut on every stepper tap - the one place a shopper is most likely to be
      // working. Capture which packs are open and re-open them below, as detailsOpen does.
      const packsOpen = Array.from(this.querySelectorAll('[data-hl-pack]'))
        .filter((d) => d.open)
        .map((d) => d.getAttribute('data-hl-pack'));""",
        1, "hl-bag.js: capture open packs before re-render")

s = sub(s,
        "      if (detailsOpen) this.toggleDetails(true);",
        """      if (detailsOpen) this.toggleDetails(true);
      packsOpen.forEach((id) => {
        const d = this.querySelector('[data-hl-pack="' + id + '"]');
        if (d) d.open = true;
      });""",
        1, "hl-bag.js: restore open packs after re-render")

write(p, s)

# ============================================================================
# PHASE 3 - closer to the True Classic reference.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)

# 8. Drop the offer tip line ("Add 3 more items, get one more free !").
#    Blanking the settings is not enough: b2g1_tip_* all carry `| default:` fallbacks
#    (the same trap as SHOP NOW), and g_tip is also fed by g_sub / g_nudge / qty_tip_next.
#    Removing the render is the only change that holds for every offer state.
s = sub(s,
        """              {%- if g_tip != blank -%}<p class="hl-group__tip">{{ g_tip }}</p>{%- endif -%}""",
        """              {%- comment -%}
                Cart simplification 2026-10-05: the offer tip line is not rendered. The group
                heading already names the offer; the tip restated it in a second voice and
                changed wording per state ("Add 3 items...", "Add 2 more items, get one more
                free !"). g_tip is still computed above and every b2g1_tip_* / qty_tip_* setting
                is untouched, so restoring this is putting the <p> back.
              {%- endcomment -%}""",
        1, "offer group: tip line removed")

# 9. COMPLETE YOUR LOOK moves ABOVE the payment badges, so the cross-sell is the first
#    thing under the items instead of sitting below a 12-badge trust block.
#    .hl-pay--body is the MOBILE copy (hidden >=990px, where .hl-pay--summary renders in
#    the sticky card), and it lived as the last child of .hl-body, which supplies its
#    0 10px side padding - hence the wrapper below.
pay_block = """      {%- comment -%} Secure payment (mobile; the desktop copy lives in the summary card) {%- endcomment -%}
      <section class="hl-pay hl-pay--body" aria-label="{{ s.payment_title | escape }}">
        <h2 class="hl-pay__title">{{ s.payment_title }}</h2>
        <ul class="hl-pay__list" role="list">{{ pay_items }}</ul>
      </section>
"""
assert s.count(pay_block) == 1, "pay--body block not found verbatim"
s = s.replace(pay_block, """      {%- comment -%}
        Cart simplification 2026-10-05: the mobile Secure Payment block moved BELOW the
        cross-sell rail (see .hl-payout further down). The shopper now reaches COMPLETE YOUR
        LOOK straight after their own items, as True Classic's "Complete Your Fit" does.
      {%- endcomment -%}
""", 1)

# Re-inserted immediately BEFORE the promos wrapper, i.e. straight after the recs rail closes.
promos_open = """  {%- endcomment -%}
  <div class="hl-promos">"""
assert s.count(promos_open) == 1, "promos wrapper anchor not unique"
s = s.replace(promos_open, """  {%- endcomment -%}

  {%- comment -%} Secure payment (mobile) - moved here from inside .hl-body, see above.
    .hl-payout restores the 0 10px side padding .hl-body used to supply. {%- endcomment -%}
  <div class="hl-payout">
    <section class="hl-pay hl-pay--body" aria-label="{{ s.payment_title | escape }}">
      <h2 class="hl-pay__title">{{ s.payment_title }}</h2>
      <ul class="hl-pay__list" role="list">{{ pay_items }}</ul>
    </section>
  </div>

  <div class="hl-promos">""", 1)
changes.append("  %-58s x1" % "COMPLETE YOUR LOOK moved above Secure Payment")

write(p, s)


# NOTE: hl-rec-card.liquid is now replaced wholesale from added/ (rebuilt to True
# Classic's card), and data-hl-quick is part of that file, so the old patch that added
# the attribute to the live card is gone.


# NOTE: the compact-sub-row CSS from the earlier round is gone. hl-bag-pack now emits
# its own .hl-tc markup to True Classic's measured spec, and all of that styling lives in
# the .hl-tc block appended to assets/hl-bag.css above.



# ============================================================================
# PHASE 5 - "Complete Your Fit" rebuilt to True Classic's cdcyf component, and the
# red dashed discount chip on the cart row. Both measured from their cart at 375px.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)

# 13. Section shell: header (title + badge on the left, the two arrows on the right)
#     over a horizontal <ul>. Their numbers: .cdcyf padding 14px 18px 16px, gap 8px,
#     border-top 1px solid rgb(229,224,213); header flex gap 8px h25; title
#     16px/17.6px w700; badge bg rgb(224,83,31) white 10px/14px w700 pad 2px 7px r4;
#     arrow 60x25, bg rgba(255,255,255,.6), border 1px rgb(219,219,219), radius 6px;
#     list flex gap 8px overflow auto.
s = sub(s,
        """    <section class="hl-recs" aria-labelledby="hl-recs-title-{{ section.id }}">
      <h2 class="hl-recs__title" id="hl-recs-title-{{ section.id }}">{{ s.recs_title }}</h2>
      <div class="hl-recs__wrap">
        <button type="button" class="hl-recs__nav hl-recs__nav--prev" data-hl-recs-nav="-1" aria-label="{{ s.recs_prev_label | default: 'Previous products' | escape }}"><svg width="12" height="20" viewBox="0 0 12 20" aria-hidden="true"><path d="M10 2 2 10l8 8" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
        <div class="hl-recs__track" data-hl-recs-track>""",
        """    <section class="hl-cyf" aria-labelledby="hl-recs-title-{{ section.id }}">
      {%- comment -%}
        Cart simplification 2026-10-05: rebuilt as True Classic's "Complete Your Fit".
        Heading and badge sit on ONE row with the arrows, not centred above the rail, and
        the rail is a <ul>. data-hl-recs-nav / data-hl-recs-track are unchanged, so the
        existing scrollRecs() handler in assets/hl-bag.js still drives it.
        s.recs_badge is blank by default - their orange "NEW" chip is a claim about the
        products, so it only renders if the setting is filled in.
      {%- endcomment -%}
      <div class="hl-cyf__header">
        <div class="hl-cyf__heading">
          <h2 class="hl-cyf__title" id="hl-recs-title-{{ section.id }}">{{ s.recs_title }}</h2>
          {%- if s.recs_badge != blank -%}<span class="hl-cyf__badge">{{ s.recs_badge }}</span>{%- endif -%}
        </div>
        <div class="hl-cyf__arrows">
          <button type="button" class="hl-cyf__arrow" data-hl-recs-nav="-1" aria-label="{{ s.recs_prev_label | default: 'Previous products' | escape }}"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M7.5 1.5 3 6l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <button type="button" class="hl-cyf__arrow" data-hl-recs-nav="1" aria-label="{{ s.recs_next_label | default: 'Next products' | escape }}"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4.5 1.5 9 6l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        </div>
      </div>
      <div class="hl-cyf__wrap">
        <ul class="hl-cyf__list" role="list" data-hl-recs-track>""",
        1, "Complete Your Fit: header + rail to the cdcyf shape")

s = sub(s,
        """        </div>
        <button type="button" class="hl-recs__nav hl-recs__nav--next" data-hl-recs-nav="1" aria-label="{{ s.recs_next_label | default: 'Next products' | escape }}"><svg width="12" height="20" viewBox="0 0 12 20" aria-hidden="true"><path d="m2 2 8 8-8 8" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>
      </div>
    </section>""",
        """        </ul>
      </div>
    </section>""",
        1, "Complete Your Fit: close the rail (arrows moved into the header)")

# 14. (The discount chip itself lives in snippets/hl-bag-pack.liquid - see added/.)

# 28b. The offer group no longer renders a section of its own - its rows are already in
#      "Your Items". The loop and every figure it computes stay, so restoring the group is
#      putting this markup back.
_a = s.index('            <section class="hl-group" aria-labelledby="{{ g_head_id }}" data-hl-offer-state=')
_CLOSE = "            </section>\n"
_b = s.index(_CLOSE + "          {%- endfor -%}", _a) + len(_CLOSE)
assert "hl-bag-pack" in s[_a:_b]
s = s[:_a] + """            {%- comment -%}
              Cart simplification 2026-10-05: no separate offer section. True Classic's drawer
              carries ONE heading over every line, and the offer is named per row by the red
              dashed chip. g_title / g_link / g_tip / g_state are still computed above.
            {%- endcomment -%}
""" + s[_b:]
changes.append("  %-58s x1" % "offer group: no separate section (merged into Your Items)")

# the single group shows whenever the bag holds anything the shopper chose
s = sub(s,
        """          {%- if other_keys != '' -%}
            <section class="hl-group" aria-labelledby="hl-group-other-{{ section.id }}">""",
        """          {%- if paid_count > 0 -%}
            <section class="hl-group" aria-labelledby="hl-group-other-{{ section.id }}">""",
        1, "Your Items group: show whenever the bag has items")

write(p, s)

# heading copy + count: theirs is "Your Items (N)" where N is the unit count
p = "templates/cart.json"
d = json.loads(read(p))
d["sections"]["main"]["settings"]["other_title"] = "Your Items ([n])"
write(p, json.dumps(d, indent=2, ensure_ascii=False) + "\n")
changes.append("  %-58s %s" % ("cart.json: other_title", "-> 'Your Items ([n])'"))

p = "sections/hl-bag.liquid"
s = read(p)
s = sub(s,
        """{{ s.other_title | default: 'Items ([n])' | replace: '[n]', other_rows }}""",
        """{{ s.other_title | default: 'Your Items ([n])' | replace: '[n]', paid_count }}""",
        1, "Your Items heading: count units, not rows")
write(p, s)

# 15. schema: the optional badge beside the heading.
s = read(p)
s = sub(s,
        """    {
      "type": "text",
      "id": "recs_title",
      "label": "Recommendations title",
      "default": "COMPLETE YOUR LOOK"
    },""",
        """    {
      "type": "text",
      "id": "recs_badge",
      "label": "Badge beside the cross-sell heading",
      "info": "True Classic show an orange NEW chip here. Blank by default - it is a claim about the products, so fill it in only when it is true."
    },
    {
      "type": "text",
      "id": "recs_title",
      "label": "Recommendations title",
      "default": "COMPLETE YOUR LOOK"
    },""",
        1, "schema: recs_badge setting")
write(p, s)

# ============================================================================
# PHASE 6 - the quick-add popup, rebuilt to True Classic's <quick-modal>.
# Measured from their cart drawer at 375px on 2026-10-05:
#   quick-modal                 fixed, full viewport, background rgba(0,0,0,.5)
#   .quick-modal-inner-wrapper  absolute, top 41px, height 771, radius 10px 10px 0 0
#   .quick-modal-close-button   32x32, radius 50%, #FFF, 1px solid #000
#   .liquid-pdp__gallery        h234; paired items 188x234, image aspect-ratio 4/5
#   .liquid-pdp__ui             flex column, padding 0 10px
#   .liquid-pdp__title          25px/25px w600, #000
#   .liquid-pdp__reviews        14px/16.8px, gap 5px
#   variant wrapper             margin-bottom 20px; header 20px tall
#   .liquid-pdp__size-chart-button  14px/14px, underlined
#   selector buttons            fieldset flex gap 8px; each min 32 x 40, 14px/21px w400,
#                               #FFF, 1px solid rgb(219,219,219), radius 5px
#   colour swatch               28x28, radius 50%; selected outline 2px solid rgb(181,71,8)
#   price row                   struck 17px/23.8px w400 rgb(102,112,133);
#                               final 23px/32.2px w700
#   Add To Cart                 355x44, rgb(12,10,9), #FFF, 16px/24px w700, radius 5px,
#                               padding 10px 12px, text-transform capitalize
#   View full details           14px/21px, underlined
# Their CTA sits INLINE after the price, not in a sticky footer - matched below.
# ============================================================================

p = "assets/hl-quick.js"
s = read(p)

s = sub(s,
        """    var imgs = gallery();
    var main = (state.thumb && imgs.indexOf(state.thumb) !== -1) ? state.thumb : imgs[0];
    var thumbs = imgs.slice(0, 10).map(function (src) {
      return '<li><button type="button" data-hl-qk-thumb="' + esc(src) + '"' +
             (src === main ? ' aria-current="true"' : '') +
             '><img src="' + esc(src) + '&width=112" alt="" loading="lazy"></button></li>';
    }).join('');""",
        """    var imgs = gallery();
    var main = (state.thumb && imgs.indexOf(state.thumb) !== -1) ? state.thumb : imgs[0];
    /* True Classic show a PAIRED gallery - two images side by side in one horizontal
       scroller - rather than a hero with a thumbnail rail under it. At 375px each of their
       items is 188 x 234, which is 50% width at a 4/5 ratio, so the pair is expressed that
       way here and holds at any drawer width. */
    var pairs = imgs.slice(0, 10).map(function (src) {
      return '<li class="hl-qk__g-item"><img src="' + esc(src) + '&width=400" alt="" loading="lazy"></li>';
    }).join('');""",
        1, "quick popup: paired gallery replaces hero + thumbs")

s = sub(s,
        """      '<div class="hl-qk__main">' +
        (main ? '<img src="' + esc(main) + '&width=900" alt="' + esc(p.title) + '">' : '') +
      '</div>' +
      (thumbs ? '<ul class="hl-qk__thumbs" role="list">' + thumbs + '</ul>' : '') +
      '<h2 class="hl-qk__title">' + esc(p.title) + '</h2>' +""",
        """      (pairs ? '<ul class="hl-qk__gallery" role="list">' + pairs + '</ul>' : '') +
      '<h2 class="hl-qk__title">' + esc(p.title) + '</h2>' +""",
        1, "quick popup: render the paired gallery")

s = sub(s,
        """    /* KEEP THE CHOSEN SWATCH ON SCREEN.""",
        """    /* True Classic place the CTA in the content flow, under the price, not in a sticky
       footer. Moving the existing node keeps every addBtn state path below intact. */
    var fullLink = body.querySelector('.hl-qk__full');
    if (fullLink) { body.insertBefore(foot, fullLink); } else { body.appendChild(foot); }

    /* KEEP THE CHOSEN SWATCH ON SCREEN.""",
        1, "quick popup: CTA inline, above View full details")

# 19. The family chip's chevron. It was mojibake on the Oct-5 baseline (U+203A double-encoded,
#     so the bytes spelled "a-euro-ordmasculine" and the chips read "Capri a-EUR-o"); the live
#     theme has since been repaired to a literal U+203A. Either way it becomes the HTML entity,
#     which survives any encoding round-trip and so cannot break a third time. The anchor
#     accepts whichever form the baseline currently holds.
_chev_before = """'>' + esc(f.label) + '<span class="hl-qk__away" aria-hidden="true">{}</span></button>';"""
_chev_raw = "›"
_chev_mojibake = "â€º"
_chev_found = _chev_raw if _chev_before.format(_chev_raw) in s else _chev_mojibake
s = sub(s,
        _chev_before.format(_chev_found),
        _chev_before.format("&rsaquo;"),
        1, "quick popup: chevron -> &rsaquo; (encoding-proof)")

# 20. Their colour row has nothing on the right - no count. Ours printed "22 colors".
s = sub(s,
        """      var aside = opt.colour
        ? (opt.values.length > 1
            ? '<span class="hl-qk__count">' + opt.values.length + ' ' + esc(str('colours', 'colors')) + '</span>'
            : '')""",
        """      /* True Classic's colour row carries nothing on the right - the chosen colour is
         already named in the label. The count is dropped to match. */
      var aside = opt.colour
        ? ''""",
        1, "quick popup: drop the colour count (their row has none)")

write(p, s)

# 21. The social-proof row, to their .pdp-review-stats spec:
#       row            flex, gap 5px, h24, 14px/16.8px w400
#       avatars        3 x 24px circles, border 2px solid #FFF, overlapping by -8.4px
#       list items     14px/16.8px; items after the first carry border-left 1px rgb(12,10,9)
#                      and padding 0 5px; the rating item is flex gap 4px, padding 0 5px 0 0
#       <strong>       w700
#       star           15x15, fill rgb(255,191,91)   (ONE star, not five)
#     Their five-star row is replaced by this single star, which also retires a
#     pre-existing mojibake: stars() built its row from a double-encoded literal.
s = sub(s,
        """  function stars(v) {""",
        """  /* Their rating prints "4.5 (70k)" - the count abbreviated. */
  function shortCount(n) {
    var v = parseInt(n, 10);
    if (!v && v !== 0) return '';
    if (v >= 1000000) return (Math.round(v / 100000) / 10) + 'M';
    if (v >= 1000) return Math.round(v / 1000) + 'k';
    return String(v);
  }

  var TC_STAR = '<svg class="hl-qk__rv-star" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">' +
    '<path d="M3.612 15.443c-.386.198-.824-.149-.746-.592l.83-4.73L.173 6.765c-.329-.314-.158-.888.283-.95l4.898-.696L7.538.792c.197-.39.73-.39.927 0l2.184 4.327 4.898.696c.441.062.612.636.282.95l-3.522 3.356.83 4.73c.078.443-.36.79-.746.592L8 13.187l-4.389 2.256z"></path></svg>';

  /* The avatars and the "N Customers" style figures are NOT invented here: avatars come from
     theme settings (image pickers) and the figures from a settings string. Blank by default,
     because they are claims about the business and must be the merchant's own. */
  function reviewRow(p) {
    var r = p.rating || {};
    var c = cfg();
    var av = (c.reviewAvatars || []).filter(Boolean).slice(0, 3);
    var stats = c.reviewStats || [];
    var hasRating = !!r.value;
    if (!hasRating && !av.length && !stats.length) return '';

    var avatars = av.length
      ? '<span class="hl-qk__rv-avatars" aria-hidden="true">' + av.map(function (src) {
          return '<img class="hl-qk__rv-avatar" src="' + esc(src) + '" alt="" width="24" height="24" loading="lazy">';
        }).join('') + '</span>'
      : '';

    var items = '';
    if (hasRating) {
      var cnt = r.count ? shortCount(r.count) : '';
      items += '<span class="hl-qk__rv-item hl-qk__rv-item--rating">' +
                 '<strong class="hl-qk__rv-value">' + esc(r.value) + '</strong>' + TC_STAR +
                 (cnt ? '<span>(' + esc(cnt) + ')</span>' : '') +
               '</span>';
    }
    items += stats.map(function (st) {
      if (!st || !st.value) return '';
      return '<span class="hl-qk__rv-item"><strong class="hl-qk__rv-value">' + esc(st.value) + '</strong> ' +
             esc(st.label || '') + '</span>';
    }).join('');

    var sr = hasRating
      ? '<span class="hl-vh">Average rating ' + esc(r.value) + ' out of 5' +
        (r.count ? ', ' + esc(r.count) + ' reviews' : '') + '.</span>'
      : '';
    return '<div class="hl-qk__rv">' + sr + avatars +
           '<span class="hl-qk__rv-list">' + items + '</span></div>';
  }

  function stars(v) {""",
        1, "quick popup: True Classic social-proof row")

s = sub(s,
        """      (r.value ? '<p class="hl-qk__rating">' + stars(r.value) +
                 '<span class="hl-qk__rating-count">' + esc(rtext) + '</span></p>' : '') +""",
        """      reviewRow(p) +""",
        1, "quick popup: render the social-proof row")

# 23. CTA copy in title case. Their button reads "Add To Cart"; `text-transform: capitalize`
#     cannot lowercase an already-uppercase string, so "ADD TO BAG" would stay shouting.
#     "Bag" is kept - it is what this cart is called throughout.
s = sub(s,
        """    addBtn.textContent = state.busy ? str('adding', 'Adding...')
      : missing.length ? (str('select', 'Select a') + ' ' + missing[0].toLowerCase())
      : (v && !v.available) ? str('soldout', 'Sold out')
      : str('add', 'ADD TO BAG');""",
        """    addBtn.textContent = state.busy ? str('adding', 'Adding...')
      : missing.length ? (str('select', 'Select A') + ' ' + missing[0])
      : (v && !v.available) ? str('soldout', 'Sold Out')
      : str('add', 'Add To Bag');""",
        1, "quick popup: CTA copy in title case, as theirs")

write(p, s)

# 22. hl-bag.liquid renders the quick-view config. Nothing in the theme rendered
#     [data-hl-quick-config], so cfg() has always returned {} and every string fell back to
#     its default. Adding it also lets the shop's own money format and root URL through.
p = "sections/hl-bag.liquid"
s = read(p)
s = sub(s,
        """{%- render 'hl-header', title: s.title, page: 'bag' -%}""",
        """{%- comment -%}
  Cart simplification 2026-10-05: the quick-view popup's config. assets/hl-quick.js has always
  looked for [data-hl-quick-config] and never found one, so it ran entirely on hardcoded
  defaults. The avatars and the social-proof figures are merchant settings and blank by
  default - they are claims about this business, not something a theme should invent.
{%- endcomment -%}
<script type="application/json" data-hl-quick-config>
  {
    "rootUrl": {{ routes.root_url | json }},
    "moneyFormat": {{ shop.money_format | strip_html | json }},
    "reviewAvatars": [
      {%- assign av_list = '' -%}
      {%- if s.quick_avatar_1 != blank -%}{%- assign av_list = av_list | append: 'a' -%}{{ s.quick_avatar_1 | image_url: width: 96 | json }}{%- endif -%}
      {%- if s.quick_avatar_2 != blank -%}{%- if av_list != '' -%},{%- endif -%}{%- assign av_list = av_list | append: 'b' -%}{{ s.quick_avatar_2 | image_url: width: 96 | json }}{%- endif -%}
      {%- if s.quick_avatar_3 != blank -%}{%- if av_list != '' -%},{%- endif -%}{{ s.quick_avatar_3 | image_url: width: 96 | json }}{%- endif -%}
    ],
    "reviewStats": [
      {%- assign stat_pairs = s.quick_stats | default: '' | split: ',' -%}
      {%- for pair in stat_pairs -%}
        {%- assign bits = pair | split: '|' -%}
        {%- if bits.size > 0 and bits[0] != blank -%}
          {"value": {{ bits[0] | strip | json }}, "label": {{ bits[1] | default: '' | strip | json }}}{%- unless forloop.last -%},{%- endunless -%}
        {%- endif -%}
      {%- endfor -%}
    ]
  }
</script>

{%- render 'hl-header', title: s.title, page: 'bag' -%}""",
        1, "hl-bag: render the quick-view config element")

s = sub(s,
        """    {
      "type": "text",
      "id": "recs_badge",""",
        """    {
      "type": "image_picker",
      "id": "quick_avatar_1",
      "label": "Quick view: customer face 1"
    },
    {
      "type": "image_picker",
      "id": "quick_avatar_2",
      "label": "Quick view: customer face 2"
    },
    {
      "type": "image_picker",
      "id": "quick_avatar_3",
      "label": "Quick view: customer face 3"
    },
    {
      "type": "text",
      "id": "quick_stats",
      "label": "Quick view: social-proof figures",
      "info": "value|label pairs, comma separated - e.g. 250k+|Customers,1M+|Sold. Blank by default: these are claims about this business, so only real numbers belong here."
    },
    {
      "type": "text",
      "id": "recs_badge",""",
        1, "schema: quick-view avatar + stats settings")
write(p, s)

p = "assets/hl-quick.css"
s = read(p)
assert ".hl-qk__gallery" not in s, "quick popup CSS already applied"
s = s.rstrip() + TC_POPUP_CSS
write(p, s)
changes.append("  %-58s x1" % "hl-quick.css: True Classic popup spec")

# ============================================================================
# PHASE 7 - drawer header, paired-swipe gallery, and the footer totals table.
# Measured from True Classic's cart drawer at 375px, 2026-10-05:
#   .drawer__header     h46, bg rgb(250,250,250), padding 15px,
#                       border-bottom 1px solid rgb(219,219,219)
#   wordmark            70 x 15 at x=15, colour rgb(12,10,9)
#   .drawer__close      24 x 24 at the right
#   .drawer__footer     padding 15px
#   .cart-summary table 14px, th/td padding 2px 0, th left / td right
#   rows                Subtotal + Discounts are [cart-summary-row-collapsible];
#                       the table carries `is-collapsed` and the toggle removes it
#   toggle button       11.2px, rgb(102,102,102), underlined, margin-left 3px
#   red                 rgb(151,27,27)
#   total td            <s>old</s> then the red new price with padding-left 5px
#   checkout button     345 x 50, bg rgb(12,10,9), radius 5px, padding 15px 24px,
#                       uppercase, letter-spacing 0.64px
#   gallery             Swiper; each SLIDE is a PAIR - grid 187.5px 187.5px - so a
#                       swipe advances two images, not one
# ============================================================================

# 24. The bag header is the drawer header: wordmark left, X right, nothing else.
#     hl-header.liquid is shared site-wide, so this branches on hl_is_bag only.
p = "snippets/hl-header.liquid"
s = read(p)
s = sub(s,
        """<header class="hl-hdr{% if announcement %} hl-hdr--ann{% endif %}{% if hl_is_bag %} hl-hdr--bag{% endif %}" data-hl-hdr>
  <div class="hl-hdr__bar">""",
        """<header class="hl-hdr{% if announcement %} hl-hdr--ann{% endif %}{% if hl_is_bag %} hl-hdr--bag{% endif %}" data-hl-hdr>
  {%- if hl_is_bag -%}
    {%- comment -%}
      Cart simplification 2026-10-05: on the bag this is True Classic's drawer header -
      the wordmark and a single X, nothing else. Their h46 / bg rgb(250,250,250) /
      padding 15px / border-bottom 1px rgb(219,219,219), wordmark 70x15 at x=15,
      close 24x24 on the right. Every other page keeps the full header below.
    {%- endcomment -%}
    <div class="hl-hdr__drawer">
      <a class="hl-hdr__wordmark" href="{{ hl_home_url }}" aria-label="{{ shop.name | escape }} home">{{ shop.name }}</a>
      <button type="button" class="hl-hdr__drawer-close" data-hl-hdr-back aria-label="{{ 'accessibility.close' | t | default: 'Close' }}">
        <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M1.5 1.5l13 13M14.5 1.5l-13 13" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      </button>
    </div>
  {%- else -%}
  <div class="hl-hdr__bar">""",
        1, "bag header: wordmark + X only")

s = sub(s,
        """  {%- if hl_menu.links.size > 0 -%}
    <div class="hl-hdr__nav hl-hdr__d">""",
        """  {%- endif -%}
  {%- if hl_menu.links.size > 0 and hl_is_bag != true -%}
    <div class="hl-hdr__nav hl-hdr__d">""",
        1, "bag header: close the branch, drop the category nav on the bag")

write(p, s)

# 25. Gallery swipe: their slide is a PAIR, so one swipe moves two images. Snapping per
#     image (what a 50%-wide snap item does) advances one at a time and does not match.
p = "assets/hl-quick.js"
s = read(p)
s = sub(s,
        """    var pairs = imgs.slice(0, 10).map(function (src) {
      return '<li class="hl-qk__g-item"><img src="' + esc(src) + '&width=400" alt="" loading="lazy"></li>';
    }).join('');""",
        """    var shots = imgs.slice(0, 10);
    var pairs = '';
    for (var gi = 0; gi < shots.length; gi += 2) {
      pairs += '<li class="hl-qk__g-slide">' +
        '<span class="hl-qk__g-item"><img src="' + esc(shots[gi]) + '&width=400" alt="" loading="lazy"></span>' +
        (shots[gi + 1]
          ? '<span class="hl-qk__g-item"><img src="' + esc(shots[gi + 1]) + '&width=400" alt="" loading="lazy"></span>'
          : '<span class="hl-qk__g-item"></span>') +
      '</li>';
    }""",
        1, "quick popup: swipe advances a PAIR, as theirs does")

write(p, s)

# 26. The footer totals, rebuilt as their .cart-summary table.
p = "sections/hl-bag.liquid"
s = read(p)

foot_old_start = s.index("""        {%- if code_adj > 0 and code_join != blank -%}
          <p class="hl-foot__note">""")
foot_old_end = s.index("""        <section class="hl-pay hl-pay--summary\"""", foot_old_start)
assert s[foot_old_start:foot_old_end].count('hl-foot__checkout') == 2

s = s[:foot_old_start] + """        {%- comment -%}
          Cart simplification 2026-10-05: True Classic's .cart-summary table.
          Subtotal and Discounts are the collapsible rows; the table carries `is-collapsed`
          and the toggle strips it, flipping "Show Details" to "Hide Details". Their
          numbers: table 14px, th/td padding 2px 0, th left / td right, red rgb(151,27,27),
          toggle 11.2px rgb(102,102,102) underlined with a 3px left margin, and the Total
          cell printing <s>old</s> then the new price with 5px of left padding.

          Every figure is Shopify's own - retail_total, compare_discount, payable_total -
          exactly as the old price-details panel used them. Nothing here computes money.
        {%- endcomment -%}
        <div class="hl-sum">
          <table class="hl-sum__table is-collapsed" data-hl-sum>
            <tbody>
              <tr data-hl-sum-row>
                <th>{{ s.totals_subtotal | default: 'Subtotal' }}</th>
                <td>{{ retail_total | money_without_trailing_zeros }}</td>
              </tr>
              {%- if saved_total > 0 -%}
                <tr data-hl-sum-row>
                  <th><span class="hl-sum__red">{{ s.totals_discounts | default: 'Discounts' }}</span></th>
                  <td><span class="hl-sum__red">- {{ saved_total | money_without_trailing_zeros }}</span></td>
                </tr>
              {%- endif -%}
              <tr>
                <th>{{ s.totals_total | default: 'Total' }}
                  <button type="button" class="hl-sum__toggle" data-hl-sum-toggle aria-expanded="false" aria-controls="hl-sum-{{ section.id }}">{{ s.details_show | default: 'Show Details' }}</button>
                </th>
                <td>
                  {%- if saved_total > 0 -%}<s>{{ retail_total | money_without_trailing_zeros }}</s>{%- endif -%}
                  <span class="hl-sum__now" data-hl-bag-amount>{{ payable_total | money_without_trailing_zeros }}</span>
                </td>
              </tr>
              {%- comment -%}
                Their delivery row. Celeste has no transit-time data in the theme, and a
                delivery window a shop cannot meet is worse than none, so the row renders
                only once the merchant sets real business-day figures.
              {%- endcomment -%}
              {%- if s.delivery_min_days > 0 and s.delivery_max_days > 0 -%}
                {%- comment -%}
                  Same rule as Shopify's checkout estimate for Standard shipping, so the bag and checkout
                  show the same dates: the parcel ships today on a weekday before the 12:00 PM cutoff
                  (store time), otherwise on the next weekday; then the transit BUSINESS days set in this
                  section are added, skipping weekends. Keep them equal to the Standard rate's transit
                  time in Settings > Shipping and delivery (3-5 business days).
                {%- endcomment -%}
                {%- liquid
                  assign d_ship = 'now' | date: '%s' | plus: 0
                  assign d_hour = 'now' | date: '%H' | plus: 0
                  assign d_wday = 'now' | date: '%u' | plus: 0
                  if d_wday > 5 or d_hour >= 12
                    for i in (1..7)
                      assign d_ship = d_ship | plus: 86400
                      assign d_w = d_ship | date: '%u' | plus: 0
                      if d_w < 6
                        break
                      endif
                    endfor
                  endif
                  assign d_min_s = d_ship
                  assign d_left = s.delivery_min_days | plus: 0
                  for i in (1..40)
                    if d_left < 1
                      break
                    endif
                    assign d_min_s = d_min_s | plus: 86400
                    assign d_w = d_min_s | date: '%u' | plus: 0
                    if d_w < 6
                      assign d_left = d_left | minus: 1
                    endif
                  endfor
                  assign d_max_s = d_ship
                  assign d_left = s.delivery_max_days | plus: 0
                  for i in (1..40)
                    if d_left < 1
                      break
                    endif
                    assign d_max_s = d_max_s | plus: 86400
                    assign d_w = d_max_s | date: '%u' | plus: 0
                    if d_w < 6
                      assign d_left = d_left | minus: 1
                    endif
                  endfor
                -%}
                <tr>
                  <th>
                    <span class="hl-sum__ship">
                      <svg viewBox="0 0 24 18" aria-hidden="true" width="20" height="15"><path d="M1 1h13v12H1zM14 5h4l4 4v4h-8z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><circle cx="6" cy="15" r="2" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="18" cy="15" r="2" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>
                      {{ s.delivery_label | default: 'Expected delivery' }}
                      {{ d_min_s | date: '%m/%d' }} - {{ d_max_s | date: '%m/%d' }}
                    </span>
                  </th>
                  <td>{%- if remaining <= 0 -%}{{ s.delivery_free | default: 'FREE' }}{%- endif -%}</td>
                </tr>
              {%- endif -%}
            </tbody>
          </table>
        </div>

        {%- comment -%}
          The CTA, to their .cart__checkout-button: 345x50, rgb(12,10,9), radius 5px,
          uppercase with 0.64px tracking. No item count - theirs carries none.
          checkout_route is untouched, so both destinations behave exactly as before.
        {%- endcomment -%}
        <div class="hl-foot__ctas">
          {%- if s.checkout_route == 'review' -%}
            <a class="hl-foot__checkout" href="{{ routes.cart_url }}?view={{ s.checkout_step | default: 'review' }}" data-hl-checkout-review>{{ s.checkout_label }}</a>
          {%- else -%}
            <button type="submit" form="hl-bag-form-{{ section.id }}" name="checkout" value="1" class="hl-foot__checkout">{{ s.checkout_label }}</button>
          {%- endif -%}
        </div>
""" + s[foot_old_end:]

write(p, s)

# schema for the delivery row
s = read(p)
s = sub(s,
        """    {
      "type": "image_picker",
      "id": "quick_avatar_1",""",
        """    {
      "type": "number",
      "id": "delivery_min_days",
      "label": "Expected delivery: fastest transit business days",
      "info": "Counted like checkout: ships today if ordered on a weekday before 12:00 PM, otherwise the next weekday, then these business days are added. Match the Standard rate's transit time (3-5). The row stays hidden until BOTH figures are set."
    },
    {
      "type": "number",
      "id": "delivery_max_days",
      "label": "Expected delivery: slowest transit business days"
    },
    {
      "type": "text",
      "id": "delivery_label",
      "label": "Expected delivery label",
      "default": "Expected delivery"
    },
    {
      "type": "text",
      "id": "details_show",
      "label": "Totals: expand link",
      "default": "Show Details"
    },
    {
      "type": "text",
      "id": "details_hide",
      "label": "Totals: collapse link",
      "default": "Hide Details"
    },
    {
      "type": "image_picker",
      "id": "quick_avatar_1",""",
        1, "schema: delivery + details toggle settings")
write(p, s)

# 27. hl-bag.js drives the Show/Hide Details toggle on the new table.
p = "assets/hl-bag.js"
s = read(p)
s = sub(s,
        "      if ((el = q('[data-hl-pack-remove]'))) return this.removePack(el);",
        """      if ((el = q('[data-hl-sum-toggle]'))) return this.toggleSummary(el);
      if ((el = q('[data-hl-pack-remove]'))) return this.removePack(el);""",
        1, "hl-bag.js: route the Show/Hide Details toggle")

s = sub(s,
        """    removePack(el) {""",
        """    /* Their toggle strips `is-collapsed` from the table, which reveals the rows marked
       collapsible, and swaps the button's own label. No height animation, no re-render. */
    toggleSummary(btn) {
      const table = this.querySelector('[data-hl-sum]');
      if (!table) return undefined;
      const open = table.classList.toggle('is-collapsed');
      btn.setAttribute('aria-expanded', open ? 'false' : 'true');
      const cfg = this.cfg.strings || {};
      btn.textContent = open ? (cfg.detailsShow || 'Show Details') : (cfg.detailsHide || 'Hide Details');
      return undefined;
    }

    removePack(el) {""",
        1, "hl-bag.js: toggleSummary")
write(p, s)

# ============================================================================
# PHASE 10 - shipping protection in True Classic's shape, and a one-line title.
# Measured from their footer at 375px:
#   name   "Package Protection & Sustainability"  13.6px/13.6px w400 rgb(102,102,102)
#   price  right aligned, same 13.6/13.6 w400 rgb(102,102,102)
#   sub    "Included in Protected Checkout"        9.6px/9.6px w400 rgb(102,102,102)
#   block  margin-top -5px
#   optout "Checkout without package protection"  12.8px/19.2px w400 rgb(102,102,102),
#          UNDERLINED, CENTRED, margin-top 10px
# Theirs is Corso and scales with cart value; this one is the shop's own flat-price
# product, so the figure is whatever that variant costs.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)

# The old row was a toggle switch living inside the price-details panel. Theirs is a plain
# line in the footer with the opt-out underneath the CTA, so the switch goes.
_old_toggle = """          {%- if protection != blank and protection_variant -%}
            {%- assign protection_amount = protection_variant.price -%}
            {%- if protection_qty > 0 -%}{%- assign protection_amount = protection_price -%}{%- endif -%}
            <label class="hl-protect">
              <input type="checkbox" class="hl-protect__input" data-hl-protection data-variant="{{ protection_variant.id }}"{% if protection_qty > 0 or boot_protect %} checked{% endif %}{% unless protection_variant.available %} disabled{% endunless %}>
              <span class="hl-protect__switch" aria-hidden="true"></span>
              <span class="hl-protect__text"><b>{{ s.protection_title }} {{ protection_amount | money_without_trailing_zeros }}</b></span>
            </label>
          {%- endif -%}"""
assert _old_toggle in s
s = s.replace(_old_toggle, """          {%- comment -%}
            Cart simplification 2026-10-05: the opt-in switch moved out of the price details
            and became True Classic's footer line plus an opt-out link - see .hl-sum__protect
            below. The hidden input keeps the existing [data-hl-protection] handler as the one
            mutation path, so no second way to add or remove the line was invented.
          {%- endcomment -%}""", 1)

# Their protection line sits between the totals table and the CTA.
s = sub(s,
        """        {%- comment -%}
          The CTA, to their .cart__checkout-button:""",
        """        {%- if protection != blank and protection_variant -%}
          {%- assign protection_amount = protection_variant.price -%}
          {%- if protection_qty > 0 -%}{%- assign protection_amount = protection_price -%}{%- endif -%}
          {%- assign protection_on = false -%}
          {%- if protection_qty > 0 or boot_protect -%}{%- assign protection_on = true -%}{%- endif -%}
          <div class="hl-sum__protect">
            <input type="checkbox" class="hl-vh" data-hl-protection data-variant="{{ protection_variant.id }}"{% if protection_on %} checked{% endif %}{% unless protection_variant.available %} disabled{% endunless %} aria-label="{{ s.protection_title | escape }}">
            <div class="hl-sum__protect-row">
              <span class="hl-sum__protect-name">{{ s.protection_title }}</span>
              <span class="hl-sum__protect-price">{{ protection_amount | money_without_trailing_zeros }}</span>
            </div>
            <span class="hl-sum__protect-sub">{{ s.protection_sub | default: 'Included in Protected Checkout' }}</span>
          </div>
        {%- endif -%}

        {%- comment -%}
          The CTA, to their .cart__checkout-button:""",
        1, "footer: protection line in their shape")

# ...and the opt-out under the button, only while protection is actually on.
_PAY_ANCHOR = '        <section class="hl-pay hl-pay--summary'
s = sub(s, _PAY_ANCHOR,
        """        {%- if protection != blank and protection_variant and protection_on -%}
          <button type="button" class="hl-sum__optout" data-hl-protect-off>{{ s.protection_optout | default: 'Checkout without package protection' }}</button>
        {%- endif -%}
""" + _PAY_ANCHOR,
        1, "footer: Checkout without package protection")

# CTA reads PROTECTED CHECKOUT while the line is on, as theirs does.
s = sub(s,
        """{{ s.checkout_label }}</a>""",
        """{% if protection_on %}{{ s.checkout_label_protected | default: 'Protected Checkout' }}{% else %}{{ s.checkout_label }}{% endif %}</a>""",
        1, "CTA label: protected variant (link)")
s = sub(s,
        """class="hl-foot__checkout">{{ s.checkout_label }}</button>""",
        """class="hl-foot__checkout">{% if protection_on %}{{ s.checkout_label_protected | default: 'Protected Checkout' }}{% else %}{{ s.checkout_label }}{% endif %}</button>""",
        1, "CTA label: protected variant (button)")

s = sub(s,
        """    {
      "type": "number",
      "id": "delivery_min_days",""",
        """    {
      "type": "text",
      "id": "protection_sub",
      "label": "Protection: sub-line",
      "default": "Included in Protected Checkout"
    },
    {
      "type": "text",
      "id": "protection_optout",
      "label": "Protection: opt-out link",
      "default": "Checkout without package protection"
    },
    {
      "type": "text",
      "id": "checkout_label_protected",
      "label": "Checkout label while protection is on",
      "default": "Protected Checkout"
    },
    {
      "type": "number",
      "id": "delivery_min_days",""",
        1, "schema: protection copy settings")
write(p, s)

# The opt-out drives the SAME handler the checkbox does - one mutation path, not two.
p = "assets/hl-bag.js"
s = read(p)
s = sub(s,
        "      if ((el = q('[data-hl-sum-toggle]'))) return this.toggleSummary(el);",
        """      if (q('[data-hl-protect-off]')) {
        const box = this.querySelector('[data-hl-protection]');
        if (box) { box.checked = false; return this.toggleProtection(box); }
        return undefined;
      }
      if ((el = q('[data-hl-sum-toggle]'))) return this.toggleSummary(el);""",
        1, "hl-bag.js: route the protection opt-out")
write(p, s)

# ============================================================================
# PHASE 11 - the (i) icon beside the protection line and the sheet it opens.
# Theirs is Corso's own modal and its copy is about CORSO: it names the company,
# cites a "97% customer satisfaction score" and describes Corso's claims process.
# None of that is true of this shop, so the STRUCTURE and styling are reproduced
# and every word comes from a setting, defaulting to a plain description of what
# this shop would actually owe. Replace them with real terms before going live.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)

s = sub(s,
        """              <span class="hl-sum__protect-name">{{ s.protection_title }}</span>""",
        """              <span class="hl-sum__protect-name">{{ s.protection_title }}<button type="button" class="hl-sum__protect-info" data-hl-protect-info aria-label="{{ s.protection_info_label | default: 'About package protection' | escape }}" aria-haspopup="dialog"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><circle cx="6" cy="6" r="5.3" fill="none" stroke="currentColor" stroke-width="1"/><path d="M6 5.2v3.2" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/><circle cx="6" cy="3.4" r=".7" fill="currentColor"/></svg></button></span>""",
        1, "protection: the (i) icon")

s = sub(s,
        """  {%- comment -%} Delete confirm {%- endcomment -%}""",
        """  {%- comment -%}
    Package-protection info sheet. Same shape as theirs - banner, centred heading, intro,
    three headed blocks, a policy footer - but every string is a setting. Nothing here
    names a third party or claims a service level this shop has not committed to.
  {%- endcomment -%}
  {%- if protection != blank and protection_variant -%}
    <div class="hl-pinfo" data-hl-protect-sheet hidden role="dialog" aria-modal="true" aria-labelledby="hl-pinfo-title-{{ section.id }}">
      <div class="hl-pinfo__mask" data-hl-protect-info-close></div>
      <div class="hl-pinfo__panel">
        <div class="hl-pinfo__banner">
          <span class="hl-pinfo__banner-title">{{ s.protection_info_banner | default: 'Package Protection' }}</span>
          <button type="button" class="hl-pinfo__close" data-hl-protect-info-close aria-label="{{ s.close_label | default: 'Close' | escape }}">
            <svg width="13" height="13" viewBox="0 0 13 13" aria-hidden="true"><path d="M1 1l11 11M12 1L1 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
          </button>
        </div>
        <div class="hl-pinfo__body">
          <h2 class="hl-pinfo__title" id="hl-pinfo-title-{{ section.id }}">{{ s.protection_info_heading | default: 'PACKAGE PROTECTION' }}</h2>
          {%- if s.protection_info_intro != blank -%}<p class="hl-pinfo__intro">{{ s.protection_info_intro }}</p>{%- endif -%}
          {%- for i in (1..3) -%}
            {%- assign h_key = 'protection_info_h' | append: i -%}
            {%- assign b_key = 'protection_info_b' | append: i -%}
            {%- assign pin_h = s[h_key] -%}
            {%- assign pin_b = s[b_key] -%}
            {%- if pin_h != blank or pin_b != blank -%}
              <div class="hl-pinfo__block">
                {%- if pin_h != blank -%}<h3 class="hl-pinfo__h">{{ pin_h }}</h3>{%- endif -%}
                {%- if pin_b != blank -%}<p class="hl-pinfo__p">{{ pin_b }}</p>{%- endif -%}
              </div>
            {%- endif -%}
          {%- endfor -%}
        </div>
        <div class="hl-pinfo__foot">
          <a href="{{ routes.root_url }}policies/privacy-policy">{{ s.protection_info_privacy | default: 'Privacy Policy' }}</a>
          <span aria-hidden="true">|</span>
          <a href="{{ routes.root_url }}policies/terms-of-service">{{ s.protection_info_terms | default: 'Terms' }}</a>
        </div>
      </div>
    </div>
  {%- endif -%}

  {%- comment -%} Delete confirm {%- endcomment -%}""",
        1, "protection: the info sheet")

s = sub(s,
        """    {
      "type": "text",
      "id": "protection_sub",""",
        """    {
      "type": "text",
      "id": "protection_info_banner",
      "label": "Protection sheet: banner title",
      "default": "Package Protection"
    },
    {
      "type": "text",
      "id": "protection_info_heading",
      "label": "Protection sheet: heading",
      "default": "PACKAGE PROTECTION"
    },
    {
      "type": "textarea",
      "id": "protection_info_intro",
      "label": "Protection sheet: intro",
      "default": "Add protection to your order and we will resolve shipping problems for you. If your parcel is lost, damaged or stolen in transit, contact us and we will put it right.",
      "info": "These are promises this shop has to keep. Replace every line with your own terms before going live - True Classic's wording describes a third-party insurer and does not apply here."
    },
    {
      "type": "text",
      "id": "protection_info_h1",
      "label": "Protection sheet: block 1 heading",
      "default": "What is covered"
    },
    {
      "type": "textarea",
      "id": "protection_info_b1",
      "label": "Protection sheet: block 1 text",
      "default": "Loss, damage and theft in transit, and parcels marked delivered that did not arrive."
    },
    {
      "type": "text",
      "id": "protection_info_h2",
      "label": "Protection sheet: block 2 heading",
      "default": "How to claim"
    },
    {
      "type": "textarea",
      "id": "protection_info_b2",
      "label": "Protection sheet: block 2 text",
      "default": "Contact us with your order number within 30 days of the estimated delivery date and we will take it from there."
    },
    {
      "type": "text",
      "id": "protection_info_h3",
      "label": "Protection sheet: block 3 heading",
      "default": "Replacement or refund"
    },
    {
      "type": "textarea",
      "id": "protection_info_b3",
      "label": "Protection sheet: block 3 text",
      "default": "Approved claims are replaced where stock allows, or refunded in full."
    },
    {
      "type": "text",
      "id": "protection_sub",""",
        1, "schema: protection sheet copy")
write(p, s)

p = "assets/hl-bag.js"
s = read(p)
s = sub(s,
        "      if (q('[data-hl-protect-off]')) {",
        """      if (q('[data-hl-protect-info]')) { return this.toggleProtectInfo(true); }
      if (q('[data-hl-protect-info-close]')) { return this.toggleProtectInfo(false); }
      if (q('[data-hl-protect-off]')) {""",
        1, "hl-bag.js: route the protection info sheet")
s = sub(s,
        "    removePack(el) {",
        """    /* Reuses the scroll lock the variant sheet already uses, so two open panels can never
       fight over documentElement. */
    toggleProtectInfo(open) {
      const sheet = this.querySelector('[data-hl-protect-sheet]');
      if (!sheet) return undefined;
      sheet.hidden = !open;
      this.lockScroll(open);
      if (open) { const c = sheet.querySelector('[data-hl-protect-info-close]'); if (c) c.focus(); }
      return undefined;
    }

    removePack(el) {""",
        1, "hl-bag.js: toggleProtectInfo")
write(p, s)

# ============================================================================
# PHASE 13 - the dead space under Complete Your Fit.
# Measured: content ended at y=604 but the page was 1004 tall - 400px of empty
# scroll. Two sources stacked:
#   .hl-promos  padding-bottom 250px, on a block that is now EMPTY
#   .hl-bag     padding-bottom 150px
# ...against a fixed footer only 238px tall.
#
# The old CSS says "do not lower the 250px" twice. That instruction was written
# when .hl-promos still held the coupon card and the two tip rows and was the last
# thing on the page, so the reserve had to clear the bar by eye. The block is empty
# now and the footer height is measured at runtime, so the reason it existed is
# gone - and keeping it IS the dead space.
# ============================================================================

p = "assets/hl-bag.js"
s = read(p)
s = sub(s,
        """    bindView() {
      this.startTrust();
      this.bindRecs();
    }""",
        """    bindView() {
      this.startTrust();
      this.bindRecs();
      this.measureFoot();
    }

    /* The footer is fixed, so the page needs exactly its height in clearance - no more.
       It changes with the cart (protection line, delivery row, opt-out link all come and
       go), which is why this is measured rather than a constant. */
    measureFoot() {
      const foot = this.querySelector('[data-hl-foot]');
      const h = foot ? Math.ceil(foot.getBoundingClientRect().height) : 0;
      this.style.setProperty('--hl-foot-h', (h > 0 ? h : 160) + 'px');
      if (!this._footRO && typeof ResizeObserver !== 'undefined' && foot) {
        this._footRO = new ResizeObserver(() => {
          const n = Math.ceil(foot.getBoundingClientRect().height);
          if (n > 0) this.style.setProperty('--hl-foot-h', n + 'px');
        });
        this._footRO.observe(foot);
      }
    }""",
        1, "hl-bag.js: measure the fixed footer height")
write(p, s)

p = "assets/hl-bag.css"
s = read(p)
assert "--hl-foot-h" not in s, "foot clearance already applied"
s = s.rstrip() + """

/* ---------------------------------------------------------------------------
   Bottom clearance, measured rather than reserved.
   Before: .hl-promos carried padding-bottom 250px while empty, and .hl-bag another
   150px - 400px of empty scroll under Complete Your Fit against a 238px footer.
   Now the page reserves exactly the footer's height plus 16px, and --hl-foot-h is
   set by measureFoot() on every render, so it tracks the protection line, the
   delivery row and the opt-out link appearing and disappearing.
   --------------------------------------------------------------------------- */
.hl-bag .hl-promos { padding-bottom: 0; }
.hl-bag { padding-bottom: calc(var(--hl-foot-h, 160px) + 16px + env(safe-area-inset-bottom)) !important; }
"""
write(p, s)
changes.append("  %-58s x1" % "bottom clearance: measured, not a 400px reserve")

# ============================================================================
# PHASE 14 - "Sorry, that could not be loaded.", and two one-line fixes.
#
# THE BUG: warm() prefetches a card's quick-data on pointerenter/touchstart, and
# warmRail() fires WARM_ON_IDLE of them at once on idle. load() caches the PROMISE.
# So when a prefetch fails - a throttled section render, a dropped connection, and
# the first rail product is a 200-variant / 82KB section - the REJECTED promise is
# what the shopper's tap gets back, and openFor() paints the error with no retry.
# Intermittent by nature, which is exactly how it was reported.
#
# Two changes: the rail warms sequentially instead of in a burst, and a tap that
# lands on a failed prefetch drops the cached rejection and tries once more.
# ============================================================================

p = "assets/hl-quick.js"
s = read(p)

s = sub(s,
        """  function openFor(handle, swapped) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    open(); render();
    load(handle).then(function (p) {""",
        """  function openFor(handle, swapped) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    open(); render();
    var applied = function (p) {""",
        1, "quick popup: name the success handler")

s = sub(s,
        """      render();
    }).catch(function () {
      sheet().querySelector('[data-hl-qk-body]').innerHTML =
        '<p class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) + '</p>';
    });
  }""",
        """      render();
    };

    /* A prefetch that failed must not poison the tap. load() caches the promise, so a
       rejected warm() is what a later tap gets back - and the shopper sees an error for a
       product that is perfectly fine. Drop the cached rejection and try once more; only a
       second failure is a real one. */
    var fail = function () {
      sheet().querySelector('[data-hl-qk-body]').innerHTML =
        '<p class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) + '</p>';
    };
    load(handle).then(applied).catch(function () {
      delete CACHE.data[handle];
      return load(handle).then(applied).catch(fail);
    });
  }""",
        1, "quick popup: retry once before showing the error")

# Warm the rail one at a time. Four concurrent section renders - the first of them 82KB -
# is what makes a throttled response likely in the first place.
s = sub(s,
        """    var go = function () {
      var seen = {};
      [].slice.call(document.querySelectorAll('[data-hl-quick]')).some(function (b) {
        var h = b.getAttribute('data-hl-quick');
        if (!h || seen[h]) return false;
        seen[h] = 1; warm(h);
        return Object.keys(seen).length >= WARM_ON_IDLE;
      });
    };""",
        """    var go = function () {
      var seen = {}, queue = [];
      [].slice.call(document.querySelectorAll('[data-hl-quick]')).some(function (b) {
        var h = b.getAttribute('data-hl-quick');
        if (!h || seen[h]) return false;
        seen[h] = 1; queue.push(h);
        return queue.length >= WARM_ON_IDLE;
      });
      /* One at a time. Firing all of these at once put several section renders in flight
         together - the heaviest of them 200 variants / 82KB - which is what made a
         throttled or dropped response likely enough to be noticed. */
      (function next() {
        var h = queue.shift();
        if (!h) return;
        load(h).then(function () { loadChart(h); }).catch(function () {}).then(next, next);
      })();
    };""",
        1, "quick popup: warm the rail sequentially")
write(p, s)

# ============================================================================
# PHASE 15 - the spinner that never stops, and the 36 x 404 per cart view.
#
# BUG 1 (the spinner). Phase 14 dropped a cached REJECTION and retried. It did
# nothing for a cached STALL, which is the case that was still being reported.
# fetch() has no default timeout: a connection dropped mid-flight leaves a
# promise that never settles, in either direction. load() caches the PROMISE, so
# that forever-pending request is what every later tap on the same card gets
# back - and warm() runs on touchstart ~100ms BEFORE the click, so on a phone the
# tap is normally riding the warm request. If it stalls the sheet opens onto a
# dead spinner: no error, no retry, no way out. Measured on the live cart.
#   Fix: every section fetch is time-bounded and abortable, which converts a
#   stall into a rejection; the rejection evicts the cache entry and openFor
#   retries with a FRESH request, up to three attempts; a genuine failure now
#   paints a "Try again" button instead of a dead end; and a response that
#   arrives after the shopper has moved to another product is dropped rather
#   than painted over the one they are looking at.
#
# BUG 2 (the 404s). Every single non-200 request on the cart was one of the three
# SK Modernist @font-face URLs - 8 per page view, 36 across a session with the
# popup opened. A declared-but-missing @font-face is re-requested per element
# that asks for that weight. Handled above by commenting the block out; the font
# stack already falls through to Jost, so nothing moves on screen.
# ============================================================================

p = "assets/hl-quick.js"
s = read(p)

# -- 1. a time-bounded, abortable text fetch, and both loaders routed through it ----------
s = sub(s,
        """  var CACHE = { data: {}, chart: {} };""",
        """  var CACHE = { data: {}, chart: {} };
  /* Supersession counter. A response that lands after the shopper has opened a different
     product must not paint over the product they are now looking at. */
  var OPEN = 0;

  /* NOTHING here may use a bare fetch(). fetch() has no default timeout, so a request that
     stalls - a dropped mobile connection, a throttled section render - leaves a promise that
     NEVER settles. load() caches the promise, so one stalled warm() poisons every later tap
     on that card with a spinner that cannot end. AbortController releases the stalled
     connection; the rejection lets the caller evict the cache entry and start again. */
  var NET_TIMEOUT = 8000;

  function getText(url) {
    var ctl = (typeof AbortController === 'function') ? new AbortController() : null;
    var opts = { credentials: 'same-origin' };
    if (ctl) opts.signal = ctl.signal;
    return new Promise(function (resolve, reject) {
      var settled = false;
      var timer = setTimeout(function () {
        if (settled) return;
        settled = true;
        if (ctl) { try { ctl.abort(); } catch (e) {} }
        reject(new Error('timeout'));
      }, NET_TIMEOUT);
      fetch(url, opts).then(function (r) {
        if (!r.ok) throw new Error('http ' + r.status);
        return r.text();
      }).then(function (t) {
        if (settled) return;
        settled = true; clearTimeout(timer); resolve(t);
      }, function (e) {
        if (settled) return;
        settled = true; clearTimeout(timer); reject(e);
      });
    });
  }""",
        1, "quick popup: abortable, time-bounded fetch")

s = sub(s,
        """    var pr = fetch(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-size-guide',
                   { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.text() : ''; })
      .then(function (html) {""",
        """    /* Was tolerant of a non-ok response - it cached the "no size guide" message as though
       that were the answer. A failed request is not an absent size guide: reject, so the
       entry is evicted and the next tap asks again. */
    var pr = getText(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-size-guide')
      .then(function (html) {""",
        1, "quick popup: size-guide fetch bounded, failure no longer cached as 'none'")

s = sub(s,
        """  function fetchData(handle) {
    return fetch(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-quick-data',
                 { credentials: 'same-origin' })
      .then(function (r) { if (!r.ok) throw new Error('quick data ' + r.status); return r.text(); })
      .then(function (t) {""",
        """  function fetchData(handle) {
    return getText(root() + '/products/' + encodeURIComponent(handle) + '?section_id=hl-quick-data')
      .then(function (t) {""",
        1, "quick popup: quick-data fetch bounded")

# -- 2. openFor: supersession guard, fresh-request retries, recoverable failure -----------
s = sub(s,
        """  function openFor(handle, swapped) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    open(); render();""",
        """  function openFor(handle, swapped) {
    state.p = null; state.chosen = {}; state.busy = false;
    state.thumb = null; state.handle = handle; state.chartHtml = null;
    state.swapped = swapped;        // so "Try again" reproduces the original intent exactly
    var token = ++OPEN;
    var live = function () { return token === OPEN; };
    open(); render();""",
        1, "quick popup: supersession token")

s = sub(s,
        """    /* A prefetch that failed must not poison the tap. load() caches the promise, so a
       rejected warm() is what a later tap gets back - and the shopper sees an error for a
       product that is perfectly fine. Drop the cached rejection and try once more; only a
       second failure is a real one. */
    var fail = function () {
      sheet().querySelector('[data-hl-qk-body]').innerHTML =
        '<p class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) + '</p>';
    };
    load(handle).then(applied).catch(function () {
      delete CACHE.data[handle];
      return load(handle).then(applied).catch(fail);
    });
  }""",
        """    /* A warm that failed OR STALLED must not poison the tap. load() caches the promise, so
       whatever warm() got is what a later tap gets back. getText() now bounds every request,
       which turns a stall into a rejection - and each retry below deletes the cache entry
       first, so it issues a genuinely FRESH request rather than awaiting the dead one again.
       Three attempts, because the failure being chased is a transient connection one. */
    var fail = function () {
      var body = sheet().querySelector('[data-hl-qk-body]');
      if (!body) return;
      body.innerHTML =
        '<div class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) +
        '<button type="button" class="hl-qk__retry" data-hl-qk-retry>' +
        esc(str('retry', 'Try again')) + '</button></div>';
    };

    var attempt = function (n) {
      return load(handle).catch(function (err) {
        delete CACHE.data[handle];
        if (!live() || n >= 3) throw err;
        return attempt(n + 1);
      });
    };
    attempt(1).then(function (p) {
      if (!live()) return;             // shopper opened another product meanwhile
      /* A throw HERE is a bug in our own rendering, not a network failure, and it must not be
         treated like one. Routing it through fail() sent the shopper to the product page -
         a silent bounce off the cart that also hid the exception completely. Report it in the
         sheet, keep them where they are, and re-throw asynchronously so it reaches the console
         and any error monitoring instead of being swallowed. */
      try {
        applied(p);
      } catch (e) {
        showError();
        setTimeout(function () { throw e; }, 0);
      }
    }, function () {
      if (live()) fail();              // genuine load failure -> the product-page failsafe
    });
  }""",
        1, "quick popup: bounded fresh retries + recoverable failure")

# -- 3. the Try again button --------------------------------------------------------------
s = sub(s,
        """    if (t.closest('[data-hl-qk-guide]')) { e.preventDefault(); openGuide(); return; }""",
        """    /* Re-open the SAME product with the SAME intent: a retry after a single-variant "+"
       should still add, and a retry after a family jump should still not. */
    if (t.closest('[data-hl-qk-retry]')) {
      e.preventDefault();
      if (state.handle) openFor(state.handle, state.swapped);
      return;
    }
    if (t.closest('[data-hl-qk-guide]')) { e.preventDefault(); openGuide(); return; }""",
        1, "quick popup: Try again re-opens with the original intent")
write(p, s)

p = "assets/hl-quick.css"
s = read(p)
s += """
/* --------------------------------------------------------------------------- PHASE 15
   A failed load used to be a dead end - a sentence, and a sheet the shopper could only
   close. It is a transient connection failure in every case seen, so it gets a button.
   --------------------------------------------------------------------------- */
.hl-qk__err {
  padding: 24px 16px; text-align: center;
  font-size: 14px; line-height: 20px; color: rgb(102, 102, 102);
}
.hl-qk__retry {
  display: block; margin: 12px auto 0; padding: 10px 20px;
  font: inherit; font-size: 13px; font-weight: 700; letter-spacing: .04em;
  text-transform: uppercase; color: #FFF; background: rgb(65, 65, 65);
  border: 0; border-radius: 27px; cursor: pointer;
}
.hl-qk__retry:hover { background: rgb(12, 10, 9); }
"""
write(p, s)
changes.append("  %-58s x1" % "quick popup: Try again button styling")

# ============================================================================
# PHASE 16 - the cart thumbnails are above the fold, so stop lazy-loading them.
#
# Reported as "product images are not rendering". They do render - but not at
# first paint. Every cart line thumbnail carried loading="lazy", which defers the
# request until after layout has run and the element is known to be near the
# viewport. In the bag these images are the FIRST thing on screen, so the deferral
# buys nothing and costs a visible window of empty grey placeholder boxes - which
# is what the screenshot caught. On a slow connection that window is long enough
# to read as broken.
#
# `lazy` on hl-line__img is inherited from the live theme; on the pack row it is
# this build's. Both are wrong for the same reason, so both change.
#
# Only the thumbnails that are actually above the fold become eager:
#   - hl-tc__img  (pack-row line image, 86px)  -> eager, high priority
#   - hl-line__img (standard line image, 91px) -> eager, high priority
# The Complete Your Fit cards and the 32px sibling swatches inside the collapsed
# disclosure stay lazy - they are below the fold or hidden, which is what the
# attribute is for. Six 91px thumbnails are a few KB; there is no budget argument
# for deferring them.
# ============================================================================

p = "snippets/hl-bag-line.liquid"
s = read(p)
s = sub(s,
        "{{ item.image | image_url: width: 280 | image_tag: loading: 'lazy', widths: '182,280', sizes: '91px', alt: '', class: 'hl-line__img' }}",
        "{{ item.image | image_url: width: 280 | image_tag: loading: 'eager', fetchpriority: 'high', widths: '182,280', sizes: '91px', alt: '', class: 'hl-line__img' }}",
        2, "line image: eager - it is above the fold")
write(p, s)

p = "snippets/hl-bag-pack.liquid"
s = read(p)
s = sub(s,
        "{{ item.image | image_url: width: 260 | image_tag: loading: 'lazy', widths: '172,260', sizes: '86px', alt: '', class: 'hl-tc__img' }}",
        "{{ item.image | image_url: width: 260 | image_tag: loading: 'eager', fetchpriority: 'high', widths: '172,260', sizes: '86px', alt: '', class: 'hl-tc__img' }}",
        1, "pack row image: eager - it is above the fold")
write(p, s)

# ============================================================================
# PHASE 17 - show the offer on an eligible line BEFORE it is earned.
#
# The chip is sourced from line_level_discount_allocations - a discount the cart
# is ALREADY charging - so it only appears once the quantity clears the offer's
# gate. A shopper holding ONE unit saw nothing at all, which is precisely the
# moment the prompt is worth the most: they cannot act on an offer they cannot
# see.
#
# So: when a product's offer has NOT been earned yet, name the offer it is
# eligible for. Eligibility is collection membership, and the labels are the real
# titles of the ACTIVE automatic discounts scoped to those collections, read from
# the shop on 2026-10-05, lowest tier first - never an invented offer:
#
#   buy-2-get-1-free        BXGY, buy 2 get 1 at 100%      -> "Buy 2, Get 1 Free"
#   offer-volume-break      "Buy 2, Save 10%" / "Buy 3, Save 20%"
#   offer-2for59-3495/3995  "Buy 2 For $59, 4 For $118"    -> "Buy 2 For $59"
#   offer-2for69-3995/4495  "Buy 2 For $69, 4 For $138"    -> "Buy 2 For $69"
#   tc-ladder-leggings-core "2-Pack price" ($14.95 off 2+) -> "Buy 2, Save $14.95"
#
# `buy-2-for-69` is DELIBERATELY ABSENT. Products carry it, but no active
# discount is scoped to that handle, so membership grants nothing and a chip for
# it would promise an offer the cart would never honour.
#
# The map is a section setting, so it is edited in the theme editor when the
# offers change rather than here. An applied discount still wins: the earned chip
# is unchanged, and the eligible chip only renders when nothing is applied yet.
# ============================================================================

AVAIL_MAP_DEFAULT = (
    "buy-2-get-1-free|Buy 2, Get 1 Free\\n"
    "offer-volume-break|Buy 2, Save 10%\\n"
    "offer-2for59-3495|Buy 2 For $59\\n"
    "offer-2for59-3995|Buy 2 For $59\\n"
    "offer-2for69-3995|Buy 2 For $69\\n"
    "offer-2for69-4495|Buy 2 For $69\\n"
    "tc-ladder-leggings-core|Buy 2, Save $14.95"
)

p = "sections/hl-bag.liquid"
s = read(p)
s = sub(s,
        """    {
      "type": "text",
      "id": "offer_link_aria",
      "label": "Offer link - accessible name when only the chevron shows",
      "default": "See the offer"
    },""",
        """    {
      "type": "text",
      "id": "offer_link_aria",
      "label": "Offer link - accessible name when only the chevron shows",
      "default": "See the offer"
    },
    {
      "type": "textarea",
      "id": "offer_available_map",
      "label": "Offers a line can still earn - one per line, collection-handle|label",
      "default": "%s",
      "info": "Shown on a cart line whose product is in one of these collections but has NOT earned the discount yet - so a shopper holding one unit can see the offer exists. A discount the cart is actually charging always wins and replaces it. Each label must match a real active automatic discount scoped to that collection; a handle with no active discount behind it would promise an offer checkout will not honour. Verified 2026-10-05."
    },
    {
      "type": "text",
      "id": "offer_available_aria",
      "label": "Offer-still-available chip - accessible name",
      "default": "Offer available"
    },""" % AVAIL_MAP_DEFAULT,
        1, "schema: offers a line can still earn")
write(p, s)

p = "snippets/hl-bag-pack.liquid"
s = read(p)
s = sub(s,
        """      {%- comment -%} Stock ceiling, only meaningful when one line owns the card. {%- endcomment -%}""",
        """      {%- comment -%}
        Round 17: the chip above names a discount the cart is ALREADY charging, so it appears
        only once the quantity clears the offer's gate - a shopper holding one unit saw
        nothing, at exactly the moment the prompt is worth most. When nothing is applied yet,
        name the offer this product is ELIGIBLE for instead.

        Eligibility is collection membership, and the labels come from a section setting whose
        default holds the real titles of the active automatic discounts scoped to those
        collections. An applied discount always wins - this runs only when pack_discounts is
        empty - so the two can never contradict each other.
      {%- endcomment -%}
      {%- assign avail_label = '' -%}
      {%- if pack_discounts == blank -%}
        {%- assign avail_rows = s.offer_available_map | default: '' | newline_to_br | split: '<br />' -%}
        {%- for row in avail_rows -%}
          {%- assign row_parts = row | strip | split: '|' -%}
          {%- if row_parts.size < 2 -%}{%- continue -%}{%- endif -%}
          {%- assign row_handle = row_parts[0] | strip -%}
          {%- assign row_label = row_parts[1] | strip -%}
          {%- if row_handle == blank or row_label == blank -%}{%- continue -%}{%- endif -%}
          {%- for pc in item.product.collections -%}
            {%- if pc.handle == row_handle -%}
              {%- assign avail_label = row_label -%}
              {%- break -%}
            {%- endif -%}
          {%- endfor -%}
          {%- if avail_label != blank -%}{%- break -%}{%- endif -%}
        {%- endfor -%}
      {%- endif -%}

      {%- comment -%} Stock ceiling, only meaningful when one line owns the card. {%- endcomment -%}""",
        1, "pack row: resolve the offer this line can still earn")

s = sub(s,
        nl("""              </ul>
            {%- endif -%}
          </div>

          <div class="hl-tc__qty">""", s),
        nl("""              </ul>
            {%- elsif avail_label != blank -%}
              <ul class="hl-tc__discounts" role="list" aria-label="{{ s.offer_available_aria | default: 'Offer available' | escape }}">
                <li class="hl-tc__discount hl-tc__discount--avail">{{ avail_label }}</li>
              </ul>
            {%- endif -%}
          </div>

          <div class="hl-tc__qty">""", s),
        1, "pack row: render the still-earnable offer chip")
write(p, s)

p = "assets/hl-bag.css"
s = read(p)
s += """
/* --------------------------------------------------------------------------- PHASE 17
   The chip for an offer the line is eligible for but has NOT earned yet. It carries its own
   modifier so the two states can be told apart in CSS alone; it is styled identically to the
   earned chip on purpose, because the instruction was that the offer read the same whatever
   the quantity. To make "not yet earned" visually distinct, override THIS rule only - the
   markup already separates them and no Liquid has to change:

     .hl-tc__discount--avail { color: rgb(102,102,102); border-color: rgb(205,205,205); }
   --------------------------------------------------------------------------- */
.hl-tc__discount--avail { color: rgb(151, 27, 27); border: 1px dashed rgb(191, 191, 191); }
"""
write(p, s)
changes.append("  %-58s x1" % "css: still-earnable offer chip")

# ============================================================================
# PHASE 18 - the quantity select, and two-line card titles.
#
# Re-measured from True Classic's own drawer at 375px on 2026-10-05, with their
# cart holding two lines (one at qty 1, one at qty 2):
#
#   .cart-item__quantity          flex, align-items center, margin-top 10px
#   .cart-item__quantity-wrapper  50 x 32, position relative, margin 0 10px 0 0
#   select                        50 x 32, 1px solid rgb(230,230,230), radius 5px,
#                                 padding 0 21.6px 0 8px, 16/16, rgb(12,10,9), #FFF,
#                                 appearance none, OPTIONS 1..20
#   chevron                       a real <svg>, NOT a CSS background: 48-unit viewBox
#                                 rendered 20 x 20, fill rgb(12,10,9), pointer-events
#                                 none, right edge 3px from the select's right edge
#   cart-remove-button            "Remove", 12/12 w400 rgb(56,56,56), underlined
#
# Two things were off here. The box itself was already right at 50 x 32 - that was
# measured correctly the first time - but:
#   1. the ceiling was 10; theirs is 20;
#   2. the chevron was a 12px STROKED glyph sitting 8px off the edge, against their
#      20px FILLED one sitting 3px off it. Noticeably smaller and further in.
# Their exact path is reused below, as a background-image so no markup changes.
#
# The stock cap STAYS. True Classic offer 1..20 flat; this cart keeps its lower
# ceiling when the variant tracks inventory AND denies oversell, because offering a
# quantity Shopify will refuse at checkout is the exact failure this build exists to
# prevent. It only ever binds below 20 on a genuinely low-stock variant.
#
# Card titles go to TWO lines, which is what True Classic actually do
# (-webkit-line-clamp: 2) and reverses the one-line call from Round 14. Their h4 is
# 38px tall for a ONE-line title - 8px padding + two 15px lines - so the box always
# reserves both lines and every card's price row stays on the same baseline.
# ============================================================================

p = "snippets/hl-bag-pack.liquid"
s = read(p)
s = sub(s,
        "{%- assign qty_ceiling = 10 -%}",
        "{%- assign qty_ceiling = 20 -%}",
        1, "qty select: ceiling 10 -> 20, as theirs")
s = sub(s,
        "{%- if solo_max != '' and solo_max < 10 -%}{%- assign qty_ceiling = solo_max -%}{%- endif -%}",
        "{%- if solo_max != '' and solo_max < 20 -%}{%- assign qty_ceiling = solo_max -%}{%- endif -%}",
        1, "qty select: stock cap follows the new ceiling")
write(p, s)

p = "assets/hl-bag.css"
s = read(p)
s += """
/* --------------------------------------------------------------------------- PHASE 18
   QUANTITY SELECT - re-measured from True Classic's drawer at 375px, 2026-10-05.

   The 50 x 32 box, the 1px rgb(230,230,230) edge, the 5px radius and the
   0 21.6px 0 8px padding were already right. The chevron was not: theirs is a FILLED
   glyph on a 48-unit viewBox, rendered 20 x 20, with its right edge 3px from the
   select's - not a 12px stroked one sitting 8px in. Their path is reused verbatim.

   They draw it as a real <svg> with pointer-events:none inside a position:relative
   wrapper. A background-image is the same picture with no markup change, and a
   background is not a click target either, so the behaviour matches too.
   --------------------------------------------------------------------------- */
.hl-bag .hl-tc__select {
  background-image: url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Cpath fill='%230C0A09' d='M24 32a2 2 0 0 1-1.41-.59l-12-12a2 2 0 0 1 2.82-2.82L24 27.17l10.59-10.58a2 2 0 0 1 2.82 2.82l-12 12A2 2 0 0 1 24 32z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-size: 20px 20px;
  background-position: right 3px center;

  /* The box was rendering 50 x 56, not 50 x 32, and this is why. base.css carries a
     blanket form-control rule:

       .input, input[type='text'], ..., textarea, select { min-height: var(--button-height) }

     --button-height is 56px. That is NOT a specificity fight - `.hl-tc__select` (0,1,0)
     already outranks a bare `select` (0,0,1). It is an UNSET property: the component rule
     only ever set `height`, so base.css's min-height was the only one declared, and
     min-height beats height. Setting it here is the whole fix; no !important needed.
     Same file, same shape as the known base.css input[type=text] trap. */
  min-height: 32px;
}

/* --------------------------------------------------------------------------- PHASE 18
   CARD TITLES - two lines, which is what True Classic do and what was asked for here.
   Reverses the one-line call from Round 14.

   Their h4 measures 38px tall even for a ONE-line title ("Classic Polo"): 8px top
   padding plus two 15px lines. The box reserves both lines whether or not the second
   is used, so every card's price row sits on the same baseline and the rail stays
   even. min-height does that without forcing a height on a title that wraps.
   --------------------------------------------------------------------------- */
.hl-bag h4.hl-cyf__title {
  white-space: normal;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
  text-overflow: ellipsis;
  min-height: 38px;          /* 8px padding-top + 2 x 15px line-height */
  box-sizing: border-box;
}
.hl-bag h4.hl-cyf__title span {
  display: inline;           /* was block+nowrap for the one-line clamp; it would
                                defeat the two-line box it now sits in */
  white-space: normal;
  overflow: visible;
  text-overflow: clip;
}
"""
write(p, s)
changes.append("  %-58s x1" % "css: TC chevron + two-line card titles")

# ============================================================================
# PHASE 19 - templates/cart.halara.json IS the customer's cart.
#
# This was missed for the whole build and shipped wrong to live. Two templates
# render the hl-bag section:
#
#   templates/cart.json          ->  /cart
#   templates/cart.halara.json   ->  /cart?view=halara    <-- what shoppers get
#
# snippets/hl-bag-router.liquid sets BAG_URL = '/cart?view=halara' and every cart
# link on the site points there, so the halara view is the canonical cart and
# plain /cart is the secondary one. Patching only cart.json left the real cart
# on its old settings: "Items (n)" instead of "Your Items (n)", "COMPLETE YOUR
# LOOK" instead of "Complete Your Fit", "Subtotal" instead of "Total", the free
# gift block still on, and no package-protection row at all.
#
# The two must never diverge again, so cart.halara.json is no longer authored -
# it is GENERATED as a byte copy of cart.json. Both carry section id "main" of
# type "hl-bag", so the copy is valid as-is, and any future settings change lands
# on both by construction.
#
# Anything the halara template carried that cart.json does not is dropped on
# purpose: the gift tiers, the 10-deep rec list and the old coupon note are the
# parts of the previous cart this rebuild set out to remove.
# ============================================================================

cart_json = read("templates/cart.json")
write("templates/cart.halara.json", cart_json)
changes.append("  %-58s x1" % "cart.halara.json generated from cart.json (the real cart)")

# ============================================================================
# PHASE 20 - the Complete Your Fit arrows scrolled the rail into empty space.
#
# scrollRecs() measured its step from `.hl-rec`. This rebuild renamed the card to
# `.hl-cyf__item`, so querySelector returned null and the step fell back to
# `track.clientWidth * 0.8` - which is then DOUBLED. Measured on the live rail at
# 461px: a 566px jump against a scrollable range of 27px.
#
# scrollBy does normally clamp, so the rail should merely have hit its end; the
# owner's phone showed an empty rail instead. Rather than rely on the browser to
# save a nonsense target, the step is now correct AND the destination is clamped
# explicitly, so the rail cannot be parked past its own content whatever the
# engine does with an out-of-range scroll.
#
# Three changes:
#   1. step = real card width + the real gap, read from the first child if the
#      class is ever renamed again, so this degrades to one card rather than to
#      1.6 viewports.
#   2. the "x 2" is gone - True Classic advance one card per press.
#   3. scrollTo a clamped target instead of scrollBy an unclamped delta. This
#      also fixes Previous, which could not return to 0 from a clamped position.
#
# And the arrows now disable themselves when there is nothing to scroll - with
# four cards in a 425px rail the whole range is 27px, so both arrows were live
# controls that did essentially nothing.
# ============================================================================

p = "assets/hl-bag.js"
s = read(p)

s = sub(s,
        """      const update = () => {
        const prev = this.querySelector('[data-hl-recs-nav="-1"]');
        const next = this.querySelector('[data-hl-recs-nav="1"]');
        if (prev) prev.disabled = track.scrollLeft < 4;
        if (next) next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
      };
      track.addEventListener('scroll', update, { passive: true });
      update();""",
        """      const update = () => {
        const max = Math.max(0, track.scrollWidth - track.clientWidth);
        const prev = this.querySelector('[data-hl-recs-nav="-1"]');
        const next = this.querySelector('[data-hl-recs-nav="1"]');
        // max === 0 means the whole rail already fits: both arrows are inert, so say so
        // rather than leaving two live controls that do nothing when pressed.
        if (prev) prev.disabled = max === 0 || track.scrollLeft < 4;
        if (next) next.disabled = max === 0 || track.scrollLeft >= max - 4;
      };
      track.addEventListener('scroll', update, { passive: true });
      // Whether the rail overflows depends on the viewport, so re-evaluate on resize.
      window.addEventListener('resize', update, { passive: true });
      update();""",
        1, "recs arrows: disable when the rail does not overflow")

s = sub(s,
        """    scrollRecs(dir) {
      const track = this.querySelector('[data-hl-recs-track]');
      if (!track) return;
      const card = track.querySelector('.hl-rec');
      const step = card ? card.getBoundingClientRect().width + 10 : track.clientWidth * 0.8;
      track.scrollBy({ left: dir * step * 2, behavior: 'smooth' });
    }""",
        """    scrollRecs(dir) {
      const track = this.querySelector('[data-hl-recs-track]');
      if (!track) return;
      /* The card was `.hl-rec` before this rebuild renamed it to `.hl-cyf__item`, and the
         old selector was never updated - querySelector returned null, the step fell back to
         clientWidth * 0.8, and that was then doubled: a 566px jump on a rail with 27px of
         travel. Fall back to the first child rather than to a viewport fraction, so a future
         rename costs one card of accuracy instead of breaking the control. */
      const card = track.querySelector('.hl-cyf__item') || track.firstElementChild;
      const cs = getComputedStyle(track);
      const gap = parseFloat(cs.columnGap || cs.gap) || 0;
      const step = card ? card.getBoundingClientRect().width + gap : track.clientWidth;
      /* Clamp the DESTINATION rather than trusting the engine to clamp a delta. An
         out-of-range target is what leaves the rail parked past its last card showing an
         empty box, and it is also why Previous could not return to 0 from the end. */
      const max = Math.max(0, track.scrollWidth - track.clientWidth);
      const target = Math.min(max, Math.max(0, track.scrollLeft + dir * step));
      track.scrollTo({ left: target, behavior: 'smooth' });
    }""",
        1, "recs arrows: one card per press, clamped destination")
write(p, s)

# ============================================================================
# PHASE 21 - the quick-view failed on a real phone, and must never dead-end.
#
# It was not the data and not the handle: all four rail products return 200 and
# parse cleanly. It was WEIGHT against a weak connection. Measured on live:
#
#   /products/hl-socinched-...?section_id=hl-quick-data   82,517 bytes
#     variants      42,376 B   (200 variants)
#     colour_media  17,528 B
#     everything else ~4,600 B
#
# 82KB on two bars of signal does not finish inside the 8s budget Phase 15 set,
# so all three attempts time out and the sheet reports failure. The owner saw the
# spinner first and the error second - which is Phase 15 behaving correctly, but
# the shopper still lost the product.
#
# Three layers, so this cannot come back:
#
#   1. CUT THE WEIGHT. Every variant carried an 800px featured-media URL - about
#      95 bytes x 200 - and hl-quick.js NEVER READS IT. The only images the client
#      touches are p.colour_media[colour] and p.images (and a separate 80px swatch
#      on the option VALUE, which stays). Dropping it removes ~19KB, roughly a
#      quarter of the response, with no behaviour change at all.
#   2. MORE HEADROOM. 8s was set against a fast desktop connection. A 60KB section
#      render on mobile data needs more, so the budget goes to 20s. A stall is
#      still bounded - it simply no longer fails a slow but working connection.
#   3. NEVER A DEAD END. When every attempt really has failed, follow the card's
#      own href to the product page instead of leaving an error in a sheet. The
#      card IS an <a href="/products/..."> and quick.js only preventDefault()s it;
#      falling back to that is exactly what would happen with no JavaScript, so the
#      shopper always reaches the product. "Try again" is kept for the case where
#      no href is available.
# ============================================================================

p = "sections/hl-quick-data.liquid"
s = read(p)
s = sub(s,
        """        "compare_at": {{ v.compare_at_price | json }},
        "image": {%- if v.featured_media -%}{{ v.featured_media.preview_image | image_url: width: 800 | json }}{%- else -%}null{%- endif -%}
      }""",
        """        "compare_at": {{ v.compare_at_price | json }}
        {%- comment -%}
          "image" USED TO BE EMITTED HERE and is deliberately gone. It was an 800px URL on
          every variant - ~95 bytes x 200 on the worst product, ~19KB, a quarter of this
          whole response - and assets/hl-quick.js never read it: the sheet's gallery comes
          from colour_media[colour] with images as the fallback, and the swatch uses the
          80px image on the option VALUE above. It was pure weight, and weight is what made
          this section time out on a phone. Do not put it back; if a per-variant image is
          ever genuinely needed, key it off colour_media instead of repeating a URL 200 times.
        {%- endcomment -%}
      }""",
        1, "quick-data: drop the unread per-variant image (~19KB)")
write(p, s)

p = "assets/hl-quick.js"
s = read(p)
s = sub(s,
        "  var NET_TIMEOUT = 8000;",
        """  /* 20s, not 8s. The quick-data section is 25-60KB after Phase 21's trim (200 variants
     on the heaviest product), and 8s was measured against a desktop connection - on mobile
     data a working-but-slow request was being aborted and reported as a failure. The point
     of the bound is to stop a DEAD request hanging forever, not to police a slow one. */
  var NET_TIMEOUT = 20000;""",
        1, "quick popup: 8s -> 20s, enough for a real mobile connection")

s = sub(s,
        """    var fail = function () {
      var body = sheet().querySelector('[data-hl-qk-body]');
      if (!body) return;
      body.innerHTML =
        '<div class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) +
        '<button type="button" class="hl-qk__retry" data-hl-qk-retry>' +
        esc(str('retry', 'Try again')) + '</button></div>';
    };""",
        """    /* THE FAILSAFE. A shopper who taps a product must never be left holding an error.
       The card is a real <a href="/products/..."> and this script only preventDefault()s
       it, so when every attempt has genuinely failed the honest thing is to let that link
       do what it would have done with no JavaScript at all: go to the product page. The
       sheet closes first so they are not left looking at a spinner behind the navigation.
       Only when there is no href to fall back to - a family jump from inside the sheet -
       does the error panel show, and even then it offers a retry rather than a dead end. */
    var showError = function () {
      var body = sheet().querySelector('[data-hl-qk-body]');
      if (!body) return;
      body.innerHTML =
        '<div class="hl-qk__err">' + esc(str('error', 'Sorry, that could not be loaded.')) +
        '<button type="button" class="hl-qk__retry" data-hl-qk-retry>' +
        esc(str('retry', 'Try again')) + '</button></div>';
    };

    /* Reached ONLY when the data genuinely could not be fetched - never for a rendering bug,
       which showError() handles in place. The card is a real <a href="/products/..."> that
       this script preventDefault()s, so following it is what would have happened with no
       JavaScript at all and the shopper still reaches the product. */
    var fail = function () {
      var href = null;
      try {
        var card = document.querySelector('[data-hl-quick="' + (window.CSS && CSS.escape ? CSS.escape(handle) : handle) + '"]');
        if (card && card.tagName === 'A') href = card.getAttribute('href');
      } catch (e) {}
      if (!href && state.p && state.p.url) href = state.p.url;
      if (href) { try { close(); } catch (e) {} window.location.href = href; return; }
      showError();
    };""",
        1, "quick popup: FAILSAFE - fall back to the product page, never a dead end")
write(p, s)

# ============================================================================
# PHASE 22 - the quick-view gallery never loaded a single image.
#
# Measured on live: sheet open, first slide on screen at 231px tall, and after
# EIGHT seconds 0 of 10 images had loaded - every one still complete === false.
# Not a bad URL (they return 200) and not the payload: they were simply never
# fetched.
#
# Cause: loading="lazy" inside a <dialog> opened with showModal(). The dialog's
# contents are in the top layer, and the lazy-loading intersection test does not
# reliably resolve there - so the browser waits for a visibility signal that never
# arrives. Same class of defect as the cart thumbnails in Round 16, and worse,
# because here it never recovers.
#
# The first two slides are what the sheet opens on, so those four images load
# eagerly at high priority. The rest stay lazy - ten 400px images is real weight
# on the mobile connection Phase 21 just made room for - and they are reached by
# swiping, which produces a scroll and therefore a visibility signal the lazy
# loader does handle.
# ============================================================================

p = "assets/hl-quick.js"
s = read(p)
s = sub(s,
        """    var pairs = '';
    for (var gi = 0; gi < shots.length; gi += 2) {
      pairs += '<li class="hl-qk__g-slide">' +
        '<span class="hl-qk__g-item"><img src="' + esc(shots[gi]) + '&width=400" alt="" loading="lazy"></span>' +
        (shots[gi + 1]
          ? '<span class="hl-qk__g-item"><img src="' + esc(shots[gi + 1]) + '&width=400" alt="" loading="lazy"></span>'
          : '<span class="hl-qk__g-item"></span>') +
      '</li>';
    }""",
        """    var pairs = '';
    /* The first four images - the two slides the sheet opens on - must NOT be lazy.
       loading="lazy" inside a showModal() dialog never resolves its visibility check, so
       they were never fetched at all: measured 0 of 10 loaded after 8 seconds with the
       first slide plainly on screen. Everything past the opening pair stays lazy, because
       swiping scrolls the rail and a scroll is a signal the lazy loader does act on. */
    for (var gi = 0; gi < shots.length; gi += 2) {
      var eagerA = gi < 4 ? ' loading="eager" fetchpriority="high"' : ' loading="lazy"';
      var eagerB = (gi + 1) < 4 ? ' loading="eager" fetchpriority="high"' : ' loading="lazy"';
      pairs += '<li class="hl-qk__g-slide">' +
        '<span class="hl-qk__g-item"><img src="' + esc(shots[gi]) + '&width=400" alt=""' + eagerA + '></span>' +
        (shots[gi + 1]
          ? '<span class="hl-qk__g-item"><img src="' + esc(shots[gi + 1]) + '&width=400" alt=""' + eagerB + '></span>'
          : '<span class="hl-qk__g-item"></span>') +
      '</li>';
    }""",
        1, "quick popup: opening gallery images eager (lazy never fires in a modal)")
write(p, s)

# ============================================================================
# PHASE 23 - the SECOND quick-view of a session threw and bounced the shopper.
#
# Reproduced deterministically on live: open any Complete Your Fit card, close it,
# tap a second card -> the browser left the cart for that product's page.
#
#   TypeError: Failed to execute 'insertBefore' on 'Node':
#              parameter 1 is not of type 'Node'
#     at render  ->  at applied
#
# Mine, and introduced by the "CTA inline, above View full details" change. That
# edit MOVES the existing [data-hl-qk-foot] node out of the sheet and into
# [data-hl-qk-body] so the button sits in the content flow as True Classic's does.
# render() then opens the next product by wiping body.innerHTML for the spinner -
# which now destroys the footer along with it. On the following pass
# el.querySelector('[data-hl-qk-foot]') returns null, and insertBefore(null, ...)
# throws.
#
# Phase 21's failsafe then made it invisible: the throw was caught and routed
# through fail(), which navigated to the product page. A crash looked like a
# slow network. That routing is already corrected - a rendering bug now shows the
# error in place and re-throws to the console - and this phase removes the crash:
#
#   1. the footer node is remembered, so a reference survives the body being wiped;
#   2. it is detached BEFORE the wipe rather than destroyed by it;
#   3. the insert is guarded, so a missing footer can never throw again.
# ============================================================================

p = "assets/hl-quick.js"
s = read(p)

s = sub(s,
        "  var CACHE = { data: {}, chart: {} };",
        """  var CACHE = { data: {}, chart: {} };
  /* The footer node is MOVED into the body by render() so the CTA sits in the content flow.
     That puts it in the path of the next `body.innerHTML = ...`, so keep a reference: it is
     how the node survives being detached and is found again on the next open. */
  var footNode = null;""",
        1, "quick popup: remember the footer node")

s = sub(s,
        """    var foot = el.querySelector('[data-hl-qk-foot]');""",
        """    var foot = el.querySelector('[data-hl-qk-foot]') || footNode;
    if (foot) footNode = foot;""",
        1, "quick popup: fall back to the remembered footer")

# [data-hl-qk-add] lives INSIDE the footer, so it must be looked up the same tolerant way -
# the moment the footer is anywhere but under `el`, addBtn is null and every
# `addBtn.disabled = ...` below throws.
s = sub(s,
        "    var addBtn = el.querySelector('[data-hl-qk-add]');",
        "    var addBtn = el.querySelector('[data-hl-qk-add]') ||\n"
        "                 (foot ? foot.querySelector('[data-hl-qk-add]') : null);",
        1, "quick popup: find the add button through the footer too")

s = sub(s,
        """    if (!p) {
      body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
      foot.hidden = true; return;
    }""",
        """    if (!p) {
      /* Put the footer BACK in the sheet before clearing the body. render() moves it into
         the body so the CTA sits in the content flow, which puts it in the path of this
         innerHTML wipe. Merely detaching it is not enough: [data-hl-qk-add] lives inside it,
         and every later el.querySelector for the button would return null. Re-homing it to
         the sheet restores the original DOM shape, so both lookups keep working. */
      var home = el.querySelector('.hl-qk__inner') || el;
      if (foot && foot.parentNode === body) home.appendChild(foot);
      body.innerHTML = '<div class="hl-qk__loading"><span class="hl-qk__spin"></span></div>';
      if (foot) foot.hidden = true;
      return;
    }""",
        1, "quick popup: re-home the footer instead of destroying it")

s = sub(s,
        "    if (fullLink) { body.insertBefore(foot, fullLink); } else { body.appendChild(foot); }",
        """    /* Guarded: a missing footer must degrade to "no CTA in the flow", never to a throw
       that takes the whole render down with it. */
    if (foot) {
      if (fullLink) { body.insertBefore(foot, fullLink); } else { body.appendChild(foot); }
    }""",
        1, "quick popup: guard the footer insert")
write(p, s)

# ============================================================================
# PHASE 24 - a -$0 allocation was rendering an EARNED offer chip.
#
# Reported from a real cart: 3 leggings + 3 jeans, and the JEAN row carried a
# "Buy 2, Get 1 Free" chip while paying full price. Shopify's own allocations:
#
#   Washed Wide-Leg Jean       x3  $179.85   "Buy 2, Get 1 Free"  -$0.00
#   Sculpt Scrunch Pocket Legg x1   $39.95   "Buy 2, Get 1 Free"  -$0.00
#   Sculpt Scrunch Pocket Legg x2   $0.00    "Buy 2, Get 1 Free"  -$79.90
#
# The offer is COLLECTION-scoped, so six eligible units earn two free ones and
# Shopify assigns them to the cheapest qualifying items - both leggings. The jean
# really is undiscounted; its three units are what pay for them. That part is
# correct and is not a theme concern.
#
# What was wrong is the chip. It was built from any allocation with a non-blank
# title, and Shopify attaches a ZERO-AMOUNT allocation to every line the offer
# merely considered. So a line that got nothing advertised the offer as earned,
# next to a full price - exactly the "promises something the cart is not charging"
# failure the chip was designed to avoid.
#
# Now only an allocation that actually moved money counts as earned. A line the
# offer considered but did not pay out on falls through to the Phase 17 eligible
# chip, which is the honest description of its state.
# ============================================================================

p = "snippets/hl-bag-pack.liquid"
s = read(p)
s = sub(s,
        nl("""          {%- for alloc in sib.line_level_discount_allocations -%}
            {%- assign d_title = alloc.discount_application.title | strip -%}
            {%- if d_title != blank -%}""", s),
        nl("""          {%- for alloc in sib.line_level_discount_allocations -%}
            {%- assign d_title = alloc.discount_application.title | strip -%}
            {%- comment -%}
              alloc.amount > 0 is load-bearing. Shopify attaches a ZERO-AMOUNT allocation to
              every line an offer considered, not just the ones it paid out on - so a
              collection-wide Buy 2 Get 1 Free puts a -$0.00 allocation on the full-price
              lines that funded the free units. Counting those made the cart advertise an
              earned discount beside a price that had not moved. Only money counts as earned;
              everything else falls through to the "offer still available" chip.
            {%- endcomment -%}
            {%- if d_title != blank and alloc.amount > 0 -%}""", s),
        1, "pack row: a -$0 allocation is not an earned discount")
write(p, s)

# ============================================================================
# PHASE 25 - "Your Items" counts ROWS, and the contents list is always there.
#
# Both measured from True Classic's own cart, 2026-10-06:
#
#   Your Items (2)                      <- 2 rows, holding NINE shirts
#     Classic Crew Neck 3-Pack          qty 1   Show 3 items -> "3x Black, Small"
#     The Staple Crew Neck 6-Pack       qty 1   Show 6 items -> six colours listed
#
# 1. THE COUNT IS ROWS, NOT UNITS. Theirs reads (2) over nine shirts. Ours summed
#    quantities, so three of one legging read "Your Items (3)" - which tells a
#    shopper nothing they cannot already see, and on a big cart reads like a
#    different number from the one in the header. Counting distinct products
#    answers the question the heading actually asks: how many things am I buying.
#    paid_count still drives the empty state and the sticky bar untouched; only
#    the heading changes.
#
# 2. THE DISCLOSURE WAS HIDDEN WHEN EVERY UNIT MATCHED. It was gated on
#    pack_variants > 1, so three Black / Small leggings collapsed to one row with
#    no way to see that it was three. True Classic show "Show 3 items" on an
#    all-Black 3-pack precisely because that is the moment it needs saying. The
#    gate is now pack_units > 1 - more than one unit, however alike they are. A
#    single unit still has nothing to disclose, so it keeps no toggle.
#
#    This matters most on Buy 2 Get 1 Free: the free unit is a separate cart line
#    that the pack row merges away, so without the disclosure a shopper has no
#    way to confirm the third one is actually there.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)

s = sub(s,
        "  assign visible_count = 0",
        """  assign visible_count = 0
  comment
    Rows, not units: what "Your Items ([n])" counts. Distinct products among the lines that
    survive to the paid path, so the gift and the protection line are excluded by the same
    `continue`s that already exclude them from visible_count.
  endcomment
  assign visible_products = 0
  assign visible_pids = ','""",
        1, "count rows: declare the distinct-product counter")

s = sub(s,
        "    assign visible_count = visible_count | plus: item.quantity",
        """    assign visible_count = visible_count | plus: item.quantity
    assign pid_probe = ',' | append: item.product_id | append: ','
    unless visible_pids contains pid_probe
      assign visible_pids = visible_pids | append: item.product_id | append: ','
      assign visible_products = visible_products | plus: 1
    endunless""",
        1, "count rows: tally distinct products")

s = sub(s,
        "{{ s.other_title | default: 'Your Items ([n])' | replace: '[n]', paid_count }}",
        "{{ s.other_title | default: 'Your Items ([n])' | replace: '[n]', visible_products }}",
        1, "count rows: heading counts products, not units")
write(p, s)

p = "snippets/hl-bag-pack.liquid"
s = read(p)
s = sub(s,
        "          {%- if pack_variants > 1 -%}",
        "          {%- comment -%}\r\n"
        "            pack_units, not pack_variants. Gating on distinct VARIANTS hid the list\r\n"
        "            whenever every unit matched - three Black / Small leggings showed one row\r\n"
        "            and no way to see it was three. True Classic show \"Show 3 items\" on an\r\n"
        "            all-Black 3-pack for exactly that reason. One unit still discloses nothing.\r\n"
        "          {%- endcomment -%}\r\n"
        "          {%- if pack_units > 1 -%}",
        1, "contents list: show it whenever the row holds more than one unit")
write(p, s)

# ============================================================================
# PHASE 26 - the summary rows did not add up, and "Checkout without package
#            protection" did not check out.
#
# 1. SUBTOTAL - DISCOUNTS never equalled TOTAL.
#
#    Measured on live, 3 x UltraSculpt at $49.90 (compare-at $54.95) + protection:
#
#        Subtotal   $164.85     <- retail_total, the COMPARE-AT basis
#        Discounts  - $49.90    <- saved_total, computed on the SALE basis
#        Total      $104.70     <- correct, matches cart.total_price
#
#    164.85 - 49.90 = 114.95, not 104.70. The two rows were measured against
#    different bases: the Subtotal row prints retail_total, while saved_total
#    follows the `savings_basis` setting, which is "actual" and nets off
#    original_total ($149.70) instead. The $15.15 compare-at markdown fell
#    through the gap, so the panel silently under-reported the saving AND failed
#    to reconcile.
#
#    The table now computes its own figure from the basis it actually prints, so
#    the three rows agree whatever that setting is later changed to:
#        164.85 - 65.05 = 99.80 merchandise, + 4.90 protection = 104.70.
#    saved_total is left alone for everything else that reads it.
#
# 2. "Checkout without package protection" removed the protection and STOPPED.
#
#    The handler set the checkbox to false, called toggleProtection, and
#    returned. toggleProtection re-renders the bag, so the shopper watched the
#    cart redraw and stayed exactly where they were - which is why it reads as
#    "it takes me straight to the cart". The control says CHECKOUT; it has to
#    check out.
#
#    toggleProtection never returned its enqueue promise, so nothing could wait
#    for the removal to land. It does now, and the opt-out chains on it and then
#    activates the real checkout control - after the re-render, re-queried,
#    because rerender() replaces the element.
# ============================================================================

p = "sections/hl-bag.liquid"
s = read(p)
s = sub(s,
        """          <table class="hl-sum__table is-collapsed" data-hl-sum>
            <tbody>
              <tr data-hl-sum-row>
                <th>{{ s.totals_subtotal | default: 'Subtotal' }}</th>
                <td>{{ retail_total | money_without_trailing_zeros }}</td>
              </tr>
              {%- if saved_total > 0 -%}
                <tr data-hl-sum-row>
                  <th><span class="hl-sum__red">{{ s.totals_discounts | default: 'Discounts' }}</span></th>
                  <td><span class="hl-sum__red">- {{ saved_total | money_without_trailing_zeros }}</span></td>
                </tr>
              {%- endif -%}""",
        """          {%- comment -%}
            This table prints retail_total as its Subtotal, so its Discounts row MUST be
            measured against retail_total too or the rows do not reconcile. saved_total
            follows the `savings_basis` setting, which on this shop is "actual" and nets off
            original_total (the sale basis) - leaving the compare-at markdown out and making
            Subtotal - Discounts miss Total by exactly that amount. Measured live: Subtotal
            164.85, Discounts -49.90, Total 104.70, which does not add up.

            sum_saved is derived from the same basis this table displays, so the panel stays
            self-consistent even if savings_basis is changed later. Protection is added back
            because it is an EXTRA the shopper pays, shown on its own row under the total:
              Subtotal - Discounts = merchandise, + Protection = Total.
          {%- endcomment -%}
          {%- assign sum_saved = retail_total | minus: goods_total -%}
          <table class="hl-sum__table is-collapsed" data-hl-sum>
            <tbody>
              <tr data-hl-sum-row>
                <th>{{ s.totals_subtotal | default: 'Subtotal' }}</th>
                <td>{{ retail_total | money_without_trailing_zeros }}</td>
              </tr>
              {%- if sum_saved > 0 -%}
                <tr data-hl-sum-row>
                  <th><span class="hl-sum__red">{{ s.totals_discounts | default: 'Discounts' }}</span></th>
                  <td><span class="hl-sum__red">- {{ sum_saved | money_without_trailing_zeros }}</span></td>
                </tr>
              {%- endif -%}""",
        1, "summary: Discounts measured on the basis the table prints")

s = sub(s,
        """                  {%- if saved_total > 0 -%}<s>{{ retail_total | money_without_trailing_zeros }}</s>{%- endif -%}
                  <span class="hl-sum__now" data-hl-bag-amount>{{ payable_total | money_without_trailing_zeros }}</span>""",
        """                  {%- if sum_saved > 0 -%}<s>{{ retail_total | money_without_trailing_zeros }}</s>{%- endif -%}
                  <span class="hl-sum__now" data-hl-bag-amount>{{ payable_total | money_without_trailing_zeros }}</span>""",
        1, "summary: strike-through follows the same figure")
write(p, s)

p = "assets/hl-bag.js"
s = read(p)
s = sub(s,
        """      if (q('[data-hl-protect-off]')) {
        const box = this.querySelector('[data-hl-protection]');
        if (box) { box.checked = false; return this.toggleProtection(box); }
        return undefined;
      }""",
        """      if (q('[data-hl-protect-off]')) {
        /* This control is labelled "Checkout WITHOUT package protection". It used to remove
           the protection and stop, so the bag simply re-rendered under the shopper and they
           stayed on the cart - indistinguishable from the button doing nothing. Remove it,
           wait for that to actually land, then do the second half of what it promises.
           The checkout control is re-queried because rerender() replaces it. */
        const box = this.querySelector('[data-hl-protection]');
        if (!box) return undefined;
        box.checked = false;
        return this.toggleProtection(box).then(() => {
          const go = this.querySelector('[data-hl-checkout-review], [name="checkout"]');
          if (go) go.click();
        });
      }""",
        1, "opt-out: remove protection AND proceed to checkout")

s = sub(s,
        """      const free = () => { const el = this.querySelector('[data-hl-protection]'); if (el) el.disabled = false; };
      this.enqueue(async () => {""",
        """      const free = () => { const el = this.querySelector('[data-hl-protection]'); if (el) el.disabled = false; };
      // RETURNED, so a caller can wait for the change to land. The opt-out link needs this:
      // it has to know protection is really gone before it sends the shopper to checkout.
      return this.enqueue(async () => {""",
        1, "toggleProtection: return the queue promise so callers can await it")
write(p, s)

# ============================================================================
# PHASE 27 - Complete Your Fit shows TWO cards, not three and a half.
#
# Owner's call: the rail is the busiest thing in the bag. At 107px wide, four
# cards' worth of long product titles are all competing at once - roughly 3.5
# visible at 375px. Two at a time, scroll for the rest.
#
# The width is derived, not hardcoded: two cards plus the one 8px gap between
# them fill the rail exactly, at any width.
#
#     card = (100% - 8px) / 2        ->  ~168px at a 375px viewport
#
# This is also why the titles get easier: the usable text width roughly doubles
# (107 -> ~168, so ~89px of text becomes ~150px), so most names now fit on one
# line inside the same two-line box rather than wrapping or clipping.
#
# recs_limit stays at 4. Four cards, two on screen, and the arrows - which
# Phase 20 made step one card at a time and disable themselves when there is
# nothing to scroll - now genuinely have something to do.
# ============================================================================

p = "assets/hl-bag.css"
s = read(p)
s += """
/* --------------------------------------------------------------------------- PHASE 27
   TWO cards across the rail, whatever the viewport.

   `flex: none; width: 107px` put ~3.5 cards on a 375px screen, and with these product
   names that is a wall of text in the busiest part of the bag. The basis below makes two
   cards plus the single 8px gap between them fill the rail exactly - so the second card
   always lands flush with the right edge rather than being half-cut.

   Deliberately NO peek of a third card: the owner asked for two. Discoverability rests on
   the < > arrows, which Phase 20 fixed to step one card and to disable themselves when the
   rail does not overflow - with 4 cards at this width it always does.
   --------------------------------------------------------------------------- */
.hl-bag .hl-cyf__item {
  flex: 0 0 calc((100% - 8px) / 2);
  width: auto;
  max-width: none;
}
"""
write(p, s)
changes.append("  %-58s x1" % "Complete Your Fit: two cards per view")

# ============================================================================
# PHASE 28 - picking Black showed Blackberry Cordial.
#
# colour_media grouped a product's media by the colour named in its alt text
# using `{% if alt contains needle %}` - a plain SUBSTRING test. "blackberry
# cordial" contains "black", so every Blackberry Cordial image joined the Black
# group. Measured on Sculpt Scrunch Lift Legging:
#
#     Black group               9 images
#     Blackberry Cordial group  8 images
#     all 8 Blackberry images were ALSO in Black
#
# Exactly one image in the Black group was genuinely black. A shopper selecting
# Black got a purple legging, which is the worst kind of wrong: it looks like a
# deliberate product shot.
#
# The alt text on these products is the bare colour name ('Black', 'Hot Fudge',
# 'Blackberry Cordial'), so equality would do - but alts are authored by hand
# across 100+ products and some may read "Black front" or "Black, flat". Matching
# on a WORD BOUNDARY keeps those working while refusing "blackberry": both sides
# are normalised the same way and padded with spaces, so the needle must sit on
# its own word boundaries.
#
#     " blackberry cordial "  does NOT contain  " black "
#     " black "               does contain      " black "
#
# Same family as the parity CSS that hid blocks by substring. A colour name that
# is a prefix of another colour name is not a rare accident - it is a naming
# convention waiting to happen.
# ============================================================================

p = "sections/hl-quick-data.liquid"
s = read(p)
s = sub(s,
        """      {%- for v in colour_opt.values -%}
        {%- assign needle = v.name | downcase -%}""",
        """      {%- for v in colour_opt.values -%}
        {%- comment -%}
          Normalised and space-padded so the colour matches as a WHOLE WORD. A bare
          `contains` put every "Blackberry Cordial" image into the "Black" group - 8 of the 9
          images a shopper saw after choosing Black were purple. Both sides get the same
          punctuation normalisation so a hyphenated or comma'd colour name still lines up.
        {%- endcomment -%}
        {%- assign needle_raw = v.name | downcase | replace: ',', ' ' | replace: '/', ' ' | replace: '-', ' ' -%}
        {%- assign needle = ' ' | append: needle_raw | append: ' ' -%}""",
        1, "colour groups: needle matched on a word boundary")

s = sub(s,
        """            {%- assign alt = m.alt | default: '' | downcase -%}
            {%- if alt contains needle -%}""",
        """            {%- assign alt_raw = m.alt | default: '' | downcase | replace: ',', ' ' | replace: '/', ' ' | replace: '-', ' ' -%}
            {%- assign alt = ' ' | append: alt_raw | append: ' ' -%}
            {%- if alt contains needle -%}""",
        1, "colour groups: alt padded to match whole words only")
write(p, s)

# ---------------------------------------------------------------------------
# Local validation. A {% comment %} body may legitimately quote Liquid (several of this
# theme's own comments do). What Shopify refuses is an UNBALANCED tag opener inside the
# body: the tokenizer runs from that opener to the next %}, swallowing the endcomment
# with it, and the upload fails with "'comment' tag was never closed". Catch it here
# rather than half-way through a push that has already written other files.
# ---------------------------------------------------------------------------
# PHASE 29 - each cross-sell card gets a HERO IMAGE chosen by hand.
#
# Mory, 2026-10-06: "make it so the image you are showing for hero images is specifically
# chosen in terms of color of product and specific product image to ensure conversion".
#
# Two facts drove every pick, both measured:
#   - BLACK is 163 of ~230 bottom units sold (71%). The bag almost always holds a black
#     legging, so the top is shown in black: it is this customer's proven colour and it
#     reads as the same outfit rather than a different one.
#   - The default index 1 is whatever colourway happens to be first in the media list -
#     Night's Purple, Cordovan, White. None of those is black.
#
# Indices are the position of that colour's FRONT-ON MODEL shot in product.images, read
# off the media list with diag_hero.py and eyeballed on a contact sheet. Front-facing and
# full-length beats the detail/back shots: at 150px a back view of a strappy tank is an
# unreadable dark shape. Every pick also has a legging or short in frame, so the card
# shows a completed outfit, which is the whole premise of the rail.
#
# A crop tank in black over black leggings still reads, because the midriff gap separates
# the two garments. That is why slot 1 can be black-on-black and slot 3 is black-on-grey.
#
# Mory, 2026-10-06: "show images that don't show model face ... highlight the product more."
# Every index below is FACE-FREE, confirmed with an OpenCV frontal+profile+eye cascade over
# each colour group (pick_faceless.py) and then eyeballed - the cascade cleared 63 of 71 jean
# images, which is plainly wrong, so detection narrows the field but does not decide it.
# Headless crops also buy real pixels: at a 170px card the garment goes from roughly a third
# of the frame to most of it. Two traps the sheet caught: the jean's index 0 and 3 are
# INFOGRAPHIC tiles (baked-in marketing text), unreadable at card size, and several
# "faceless" hits were just back views, which say less about a top than a front view does.
HERO = [
    ("ultrasculpt-twist-tank", 16,
     "Black, front, headless crop - tank + leggings fill the frame"),
    ("celeste-round-neck-ruched-cool-touch-yoga-tank-top-10-743", 8,
     "Black over olive, headless - the drape is the product, shown three-quarter"),
    ("celeste-in-my-feels-tank-tops", 7,
     "Black over grey, headless torso - built-in-bra shape fills the card"),
    ("celeste-round-neck-short-sleeve-ruched-cool-touch-yoga-sports-top-upf50-10-134", 48,
     "Black tee, headless - garment fills frame; index 45 had the model looking out"),
    ("flex-wide-leg-jean", 1,
     "Front, headless; index 0 is an infographic tile and 3 is a stretch diagram"),
    ("atelier-flare-pant", 0,
     "Front, headless, full-length - the leg line is the product"),
]
# _NL/_Q keep this block free of backslash escapes - the generated Liquid is
# whitespace-exact and an escape that silently collapses would break the anchor.
_NL = chr(10)
_Q = chr(39)
_when = ""
for _h, _i, _why in HERO:
    _when += "    when " + _Q + _h + _Q + _NL
    _when += "      assign rec_img_index = " + str(_i) + _NL

_BOOT = "celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-yoga-ultrasculpt-bootcut-leggings-10-771"
_head = ("  case product.handle" + _NL
         + "    when " + _Q + _BOOT + _Q + _NL
         + "      assign rec_img_index = 2" + _NL)
old29 = _head + "  endcase"
new29 = _head + _when + "  endcase"
_p29 = "snippets/hl-rec-card.liquid"
_t29 = read(_p29)
_t29 = sub(_t29, nl(old29, _t29), nl(new29, _t29), 1,
            "PHASE 29: hero image pinned per cross-sell card (black, front-on, in-outfit)")
write(_p29, _t29)


# ---------------------------------------------------------------------------
# PHASE 30 - the store-credit line, rebuilt from True Classic's cart.
#
# Measured on their live cart 2026-10-06 (2 packs, total $209.98):
#     Total  Show Details              $314.91  $209.98
#     [truck] Expected delivery 10/08 - 10/13          FREE
#     Store credit earned for future purchases          $21
#     Package Protection & Sustainability (i)         $5.97
#
# Three things that screenshot settles:
#   1. The credit line is VISIBLE while the toggle still reads "Show Details",
#      so it is NOT one of the collapsible rows - no data-hl-sum-row on it.
#   2. It sits between the delivery row and package protection.
#   3. Label AND amount are green, the same rgb(69,133,30) the delivery row
#      already uses, which was measured off their .expected-shipping__text.
#
# THE FIGURE MATCHES CHECKOUT, which is the owner's explicit requirement.
# extensions/celeste-checkout-store-credit/src/Checkout.jsx computes:
#     subtotal = sum(line.cost.totalAmount) - sum(discountAllocations.discountedAmount)
#     credit   = Math.floor(subtotal * percent) / 100
# That subtotal is line totals after every discount, excluding shipping and tax,
# which is exactly cart.total_price - i.e. payable_total. And Math.floor means the
# cart must FLOOR too: Liquid's divided_by on integers is integer division, so
# cents*percent/100 floors for free. Rounding instead would print a cent more than
# checkout on most carts ($209.98 at 20% is 4199.6 cents -> 41.99, never 42.00).
#
# Both surfaces are paid by Flow 01a1112e-c0e7-7618-addd-166f8831b3f8,
# "Issue 20% store credit 40 days after payment" (ACTIVE). It only pays in USD, so
# the row carries the same currency gate the checkout block has. Its other
# conditions - not cancelled, not refunded, 40-day wait - cannot be known in the
# cart, which is what credit_note is for. Keep credit_percent equal to the Flow's
# rate and to the checkout block's setting, or the three will drift.
# ---------------------------------------------------------------------------
_p30 = "sections/hl-bag.liquid"
_t30 = read(_p30)

_old30 = """                  <td>{%- if remaining <= 0 -%}{{ s.delivery_free | default: 'FREE' }}{%- endif -%}</td>
                </tr>
              {%- endif -%}
            </tbody>"""

_new30 = """                  <td>{%- if remaining <= 0 -%}{{ s.delivery_free | default: 'FREE' }}{%- endif -%}</td>
                </tr>
              {%- endif -%}
              {%- if s.credit_percent > 0 and cart.currency.iso_code == 'USD' -%}
                {%- assign credit_cents = payable_total | times: s.credit_percent | divided_by: 100 -%}
                {%- if credit_cents > 0 -%}
                  <tr>
                    <th><span class="hl-sum__credit">{{ s.credit_label | default: 'Store credit earned for future purchases' }}</span></th>
                    <td><span class="hl-sum__credit">{{ credit_cents | money_without_trailing_zeros }}</span></td>
                  </tr>
                  {%- if s.credit_note != blank -%}
                    <tr>
                      <th colspan="2"><span class="hl-sum__credit-note">{{ s.credit_note }}</span></th>
                    </tr>
                  {%- endif -%}
                {%- endif -%}
              {%- endif -%}
            </tbody>"""

_t30 = sub(_t30, nl(_old30, _t30), nl(_new30, _t30), 1,
           "PHASE 30: store-credit line in the summary (TC pattern, checkout-matched figure)")

_oldsch = """    {
      "type": "text",
      "id": "details_show","""
_newsch = """    {
      "type": "number",
      "id": "credit_percent",
      "label": "Store credit back (%)",
      "info": "Must equal the Flow workflow AND the checkout block. 0 hides the line.",
      "default": 20
    },
    {
      "type": "text",
      "id": "credit_label",
      "label": "Store credit line",
      "default": "Store credit earned for future purchases"
    },
    {
      "type": "text",
      "id": "credit_note",
      "label": "Store credit note",
      "info": "Blank hides it. True Classic shows no note; Celeste's credit is delayed, so it says so.",
      "default": "Added to your account 40 days after your order."
    },
    {
      "type": "text",
      "id": "details_show","""
_t30 = sub(_t30, nl(_oldsch, _t30), nl(_newsch, _t30), 1,
           "PHASE 30: schema for credit_percent / credit_label / credit_note")
write(_p30, _t30)

_p30c = "assets/hl-bag.css"
_t30c = read(_p30c)
_oldcss = ".hl-sum__ship-date { font-weight: 700; }"
_newcss = """.hl-sum__ship-date { font-weight: 700; }
/* Store credit. Their line is the same green as the delivery row above it, on BOTH
   the label and the amount, and it wraps to two lines at phone width rather than
   shrinking - so no nowrap here. */
.hl-sum__credit { color: rgb(69, 133, 30); font-weight: 700; }
.hl-sum__credit-note { display: block; margin-top: 2px; color: #707070;
                       font-weight: 400; font-size: 11px; line-height: 1.35; }"""
_t30c = sub(_t30c, nl(_oldcss, _t30c), nl(_newcss, _t30c), 1,
            "PHASE 30: store-credit row styling")
write(_p30c, _t30c)

setting("credit_percent", 20, "equals the Flow rate and the checkout block")
setting("credit_label", "Store credit earned for future purchases", "")
setting("credit_note", "Added to your account 40 days after your order.", "")


# ---------------------------------------------------------------------------
import re as _re
_OPEN, _CLOSE = "{" + "%", "%" + "}"
for _f in ("sections/hl-bag.liquid", "snippets/hl-bag-line.liquid",
           "snippets/hl-bag-pack.liquid", "snippets/hl-rec-card.liquid"):
    _t = read(_f)
    for _m in _re.finditer(r"\{%-?\s*comment\s*-?%\}(.*?)\{%-?\s*endcomment", _t, _re.S):
        _body = _m.group(1)
        if _body.count(_OPEN) != _body.count(_CLOSE):
            sys.exit("FAIL [%s]: comment body has %d tag openers and %d closers; Shopify will "
                     "refuse the upload. near: %s"
                     % (_f, _body.count(_OPEN), _body.count(_CLOSE), _body.strip()[:120]))
print("validation: comment bodies have balanced tag delimiters")

print("APPLIED:")
for c in changes:
    print(c)
print("\n%d edits." % len(changes))
