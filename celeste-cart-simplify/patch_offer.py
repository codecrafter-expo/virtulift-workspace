# -*- coding: utf-8 -*-
"""
Make the Buy 2 Get 1 Free offer impossible to miss. DRAFT ONLY.

WHAT WAS MEASURED on the live PDP at 390px before changing anything:

  above the fold   the offer is `a.pdp-promo-pill` - 133x24px, 13px/weight 400, red on
                   #F6F6F6, no border, sitting INLINE after the price behind a divider.
                   It has the visual weight of a footnote next to a 24px/600 price, and
                   its href goes to /collections/buy-2-get-1-free - i.e. the one element
                   advertising the offer sends the shopper OFF the product page.

  the module       "Choose your offer" starts at y=1222 on a 844px viewport - 1.4 screens
                   down, behind a 450px image, 6 thumbnails and 13 swatches. Its heading is
                   15px/600 #333, identical in weight to every other label on the page, and
                   the winning tier is marked only by a 2px BLACK border. Nothing about it
                   reads as an offer while scrolling past.

WHAT THIS CHANGES

  1. the pill becomes a full-width brand-green bar on its own line under the price. The
     price row is already `flex-wrap: wrap`, so `flex: 1 0 100%` is all it takes - no
     markup change, no risk to the row's other children.
  2. tapping it SCROLLS TO THE OFFER MODULE instead of leaving for a collection page. The
     handler lives in clx-qty-break, which only renders where that module exists, so the
     link keeps its original destination everywhere else and degrades to it without JS.
  3. the module gets the brand green as its selection colour instead of black, a solid
     badge, a 22px hero per-pair price, and the existing "Save N%" promoted to a chip.
     The unselected tier is muted so the winner is carried by CONTRAST, not by noise.

WHAT IS DELIBERATELY NOT ADDED: no countdown, no stock scarcity, no "N people viewing",
no invented social proof. Every number rendered is already computed from the real prices
by Liquid (`display_percent`, `per_unit`, `fixed_total`). The one unverified claim in the
component - the "Most popular" badge - is left exactly as it is rather than amplified; see
the note in the reply, the store's own order data does not support it.

NOT IDEMPOTENT. Run order:  patch_parity.py  ->  patch_offer.py
"""
import io, os, shutil, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

QB_SRC_REPO = 'C:/Users/keita/OneDrive/Desktop/celeste-qty-break/theme/snippets/clx-qty-break.liquid'
QB_BASE = 'xsell-base/snippets/clx-qty-break.liquid'
QB_DST = 'new/snippets/clx-qty-break.liquid'
PARITY = 'new/assets/hl-pdp-parity.css'

if not os.path.exists(QB_BASE):
    os.makedirs(os.path.dirname(QB_BASE), exist_ok=True)
    shutil.copyfile(QB_SRC_REPO, QB_BASE)

# ===========================================================================================
# 1. ABOVE THE FOLD - the pill becomes an offer bar.
# Appended to hl-pdp-parity.css because that file loads after the section's inline <style>
# and already restates .pdp-promo-pill with !important; source order is what settles it.
# ===========================================================================================
BAR = """

/* ============================================================================
   OFFER VISIBILITY (cl 2026-10-06) - above the fold
   Measured before: 133x24px, 13px/400, red on #F6F6F6, inline after the price.
   A footnote beside a 24px/600 price. The price row is already flex-wrap:wrap,
   so flex:1 0 100% moves the offer onto its own full-width line with no markup
   change. Brand green (#244317, the Add-to-Bag colour) because it is the one
   colour on this page that already means "act on this".
   ============================================================================ */
/* The BOX rules and the TEXT rules must share one selector. They did not on the
   first pass: the box was scoped to the two price-row parents while the text was
   not, and on DESKTOP the visible pill lives in a third parent
   (.pdp-rating-promo-row) - so it kept the old #F6F6F6 background and got white
   text on it. Invisible. Scope them together and they cannot diverge again. */
/* .pdp-promo-pill.pdp-promo-pill - the class is repeated deliberately. An existing
   rule at `[data-hl-block="product_promo"] .pdp-promo-pill` sets height and padding
   with !important and outranks a single class, which left the desktop pill at its
   old 4px/10px box with 38px of dead space inside. Doubling the class matches the
   attribute selector's weight and wins on source order. */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill.pdp-promo-pill {
  box-sizing: border-box !important;
  height: auto !important;
  min-width: 0 !important;
  padding: 11px 14px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 8px !important;
  background: #244317 !important;
  border: 0 !important;
  border-radius: 3px !important;
  box-shadow: 0 1px 3px rgba(36, 67, 23, 0.25) !important;
  text-decoration: none !important;
}

/* Full width on its own line ONLY inside the price rows. In the desktop
   rating row the pill sits beside the star rating, where a 100% basis would
   shove the rating onto its own line - there it stays an inline green pill. */
body.hl-pdp-page #MainContent .shopdev .pdp-mobile-summary-price .pdp-promo-pill.pdp-promo-pill,
body.hl-pdp-page #MainContent .shopdev .pdp-price-display .pdp-promo-pill.pdp-promo-pill {
  flex: 1 0 100% !important;
  width: 100% !important;
  margin: 10px 0 2px !important;
  justify-content: space-between !important;
}

/* the inline divider the pill used to sit behind */
body.hl-pdp-page #MainContent .shopdev .pdp-price-display .pdp-promo-pill::before,
body.hl-pdp-page #MainContent .shopdev .pdp-price-display .pdp-promo-pill::after {
  content: none !important;
}

body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill .pdp-promo-text {
  font-family: var(--hlp-circ, 'DM Sans', Mukta, sans-serif) !important;
  font-size: 15px !important;
  line-height: 1.2 !important;
  font-weight: 700 !important;
  letter-spacing: 0.01em !important;
  color: #FFFFFF !important;
  white-space: normal !important;
  overflow: visible !important;
  text-overflow: clip !important;
}

/* The arrow was hidden. It earns its place now: the bar is a control that moves
   the shopper to the offer module, so it should look like one. */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill .pdp-promo-arrow {
  display: inline-block !important;
  flex: 0 0 auto !important;
  color: #FFFFFF !important;
  font-size: 19px !important;
  line-height: 1 !important;
  opacity: 0.85 !important;
}
"""

css = io.open(PARITY, encoding='utf-8', newline='').read()
assert 'OFFER VISIBILITY' not in css, 'parity already patched - run patch_parity.py first'
io.open(PARITY, 'w', encoding='utf-8', newline='').write(css + BAR)
print('patched  %s  +%d bytes' % (PARITY, len(BAR)))

# ===========================================================================================
# 2. THE OFFER MODULE
# ===========================================================================================
qb = io.open(QB_BASE, encoding='utf-8', newline='').read()
assert 'BOLD OFFER' not in qb, 'baseline already patched'

S = '#clx-qb-{{ qb_sid }}'

BOLD = """
  /* ======================================================================
     BOLD OFFER (cl 2026-10-06)
     The build above chose restraint on purpose - "an unselected card is two
     calm lines". The owner's report is that shoppers scroll past the offer
     without registering it, so this block inverts that one decision and
     nothing else: the chosen tier is carried by CONTRAST against a muted
     sibling, in the brand's own green rather than black.
     Appended last; every rule above is !important and scoped to this id, so
     source order is what decides.
     ====================================================================== */

  /* The module needs an edge, or it reads as more form fields. */
  SEL .volume-tiers {
    border: 1px solid #E4E4E4 !important;
    border-top: 3px solid #244317 !important;
    border-radius: 3px !important;
    padding: 16px 14px !important;
    background: #FFFFFF !important;
  }

  SEL .volume-tiers__heading {
    font-size: 19px !important;
    font-weight: 700 !important;
    color: #121212 !important;
    margin-bottom: 14px !important;
    align-items: center !important;
    flex-wrap: wrap !important;
  }

  /* the live tier name, as a badge rather than grey running text */
  SEL .clx-qb__value {
    background: #244317 !important;
    color: #FFFFFF !important;
    font-family: var(--hlp-body, 'Mukta', sans-serif) !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    padding: 4px 8px !important;
    border-radius: 2px !important;
    line-height: 1.3 !important;
  }

  /* UNSELECTED recedes - this is what makes the chosen one loud. */
  SEL .volume-tier { border-color: #E6E6E6 !important; background: #FCFCFC !important; }
  SEL .volume-tier__title { font-size: 16px !important; }
  SEL .volume-tier:not(:has(input:checked)) .volume-tier__title { color: #6B6B6B !important; }
  SEL .volume-tier:not(:has(input:checked)) .clx-qb__per { color: #6B6B6B !important; }

  /* SELECTED - green, not black. */
  SEL .volume-tier:has(input:checked) {
    border-color: #244317 !important;
    box-shadow: inset 0 0 0 1.5px #244317, 0 2px 12px rgba(36, 67, 23, 0.10) !important;
    background: #FCFDFB !important;
  }
  /* 16px, not larger: the title column is only 122px of a 328px row, and
     "Buy 2, Get 1 Free" at 17px wrapped as "Buy 2, Get 1 / Free" - a break in
     the middle of the phrase, which looks like a bug rather than a layout.
     The hierarchy is carried by colour and weight instead, and the row is
     rebalanced below to give the words the width they need. */
  SEL .volume-tier:has(input:checked) .volume-tier__title {
    color: #244317 !important;
    font-weight: 700 !important;
    font-size: 16px !important;
    line-height: 1.25 !important;
  }

  /* Reclaim width from the price column and the gutter so the offer name fits
     on one line. 22px was costing the title 12px it could not spare. */
  SEL .volume-tier { column-gap: 10px !important; }
  SEL .volume-tier:has(input:checked) .volume-tier__radio {
    border-color: #244317 !important;
    background: #244317 !important;
  }

  /* the per-pair number is the argument - let it be the biggest thing in the row */
  SEL .volume-tier:has(input:checked) .clx-qb__per {
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #121212 !important;
  }

  SEL .volume-tier__badge {
    background: #244317 !important;
    color: #FFFFFF !important;
    border: 0 !important;
    box-shadow: none !important;
    font-size: 10.5px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    padding: 4px 9px !important;
    border-radius: 2px !important;
  }

  /* "Save N%" is Liquid arithmetic on the real prices, not a stored claim -
     so it is safe to make it the loudest small thing on the card. */
  SEL .clx-qb__benefits b {
    background: #E8F0E4 !important;
    color: #244317 !important;
    font-family: var(--hlp-body, 'Mukta', sans-serif) !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    letter-spacing: 0.01em !important;
    padding: 4px 9px !important;
    border-radius: 2px !important;
  }
""".replace('SEL', S)

qb = qb.replace('\n</style>', BOLD + '\n</style>', 1)
assert 'BOLD OFFER' in qb, 'style block anchor not found'

# ---- the badge has to be true, because this build makes it louder ----------------------
# Checked against the shop's own paid orders on 2026-10-06: of the 14 containing either of
# the two B2G1F leggings, 10 (71%) were a SINGLE pair and 4 (29%) were three. The
# single-pair tier is the popular one, so "Most popular" on the 3-pair tier is not
# supported. Small n, but the direction is not close - and the old styling at least kept
# the claim quiet, which a solid green badge does not. "Best value" is arithmetic on the
# two prices already on screen ($33.30/pair against $49.95/pair), so it cannot go stale.
BADGE_OLD = '<span class="volume-tier__badge badge badge--accent">Most popular</span>'
BADGE_NEW = '<span class="volume-tier__badge badge badge--accent">Best value</span>'
assert qb.count(BADGE_OLD) == 1, 'badge anchor: found %d' % qb.count(BADGE_OLD)
qb = qb.replace(BADGE_OLD, BADGE_NEW, 1)

# ---- the pill becomes a jump-to-offer control ------------------------------------------
JUMP = """

{%- comment -%}
  cl 2026-10-06. The above-fold offer bar is `a.pdp-promo-pill`, whose href is
  /collections/buy-2-get-1-free - so the single loudest element on the page was sending
  shoppers AWAY from the product they were looking at. Here it scrolls to this module
  instead, which is the control that actually turns the offer into a bigger basket.

  This lives in clx-qty-break on purpose: the snippet only renders on the PDPs that HAVE
  an offer module, so everywhere else the link keeps its original destination. With JS
  off it also keeps it. preventDefault only ever fires when the target is really present.
{%- endcomment -%}
<script>
(function () {
  var host = document.getElementById('clx-qb-{{ qb_sid }}');
  if (!host) return;
  document.addEventListener('click', function (e) {
    var pill = e.target && e.target.closest && e.target.closest('.pdp-promo-pill');
    if (!pill || !document.body.contains(host)) return;
    e.preventDefault();
    host.scrollIntoView({ behavior: 'smooth', block: 'center' });
    // Nudge the eye to where it landed, once, without moving anything.
    host.classList.add('clx-qb--pinged');
    setTimeout(function () { host.classList.remove('clx-qb--pinged'); }, 1400);
  }, false);
})();
</script>
<style>
  #clx-qb-{{ qb_sid }}.clx-qb--pinged .volume-tiers {
    animation: clxQbPing 1.4s ease-out 1;
  }
  @keyframes clxQbPing {
    0%   { box-shadow: 0 0 0 0 rgba(36, 67, 23, 0.00); }
    25%  { box-shadow: 0 0 0 4px rgba(36, 67, 23, 0.18); }
    100% { box-shadow: 0 0 0 0 rgba(36, 67, 23, 0.00); }
  }
  @media (prefers-reduced-motion: reduce) {
    #clx-qb-{{ qb_sid }}.clx-qb--pinged .volume-tiers { animation: none; }
  }
</style>
"""
qb = qb.rstrip('\n') + '\n' + JUMP

os.makedirs('new/snippets', exist_ok=True)
io.open(QB_DST, 'w', encoding='utf-8', newline='').write(qb)
print('patched  %s  %d bytes' % (QB_DST, len(qb)))
