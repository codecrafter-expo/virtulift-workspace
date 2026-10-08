# -*- coding: utf-8 -*-
"""
Offer pill: same place, same shape, more presence. DRAFT first.

This is the THIRD attempt at this element, so the constraints are written down.

  Attempt 1 (live 2026-10-06, reverted): full-width 358x41 solid #244317 white text. The
  Add to Bag button is 358x46 solid #244317. Same colour, same width, near-identical height
  and radius - it read as a second buy button. Owner: "this doesn't look professional."
  Attempt 2 (proposed, not built): move it to its own line. Owner ruled that out - the
  element must not move.

So: enhance IN PLACE. Measured current state on live, both breakpoints:

                    mobile 390        desktop 1440
  box               133 x 24          139 x 25
  background        #F6F6F6           #F6F6F6
  border            none              none
  border-radius     12px              12px
  text              13px / 400        14px / 400     #B40A0A, Mukta
  chevron           display:none      display:none

WHY IT DISAPPEARS, in order of effect:
  1. #F6F6F6 against a white page is a ~2% luminance step. The chip has no edge, so it is
     not an object - it is a faint wash behind small text.
  2. Weight 400, next to a price at 24px/600. It is typographically subordinate to its own
     neighbour, so the eye files it as a caption.
  3. The chevron is hidden, so nothing signals that it is tappable - and it IS: on these
     PDPs it scrolls to the Choose your offer module.

WHAT CHANGES - only the three causes above:
  weight 400 -> 700 .......... the largest salience gain available at zero space cost
  border none -> 1px red ..... gives the chip an edge, turning a wash into an object
  fill #F6F6F6 -> #FDF4F4 .... warms it from "disabled grey" to "offer", barely tinted
  chevron shown .............. affordance, ~6px, and it does something real
  tracking +0.01em ........... makes small bold text read deliberate rather than cramped

WHAT DELIBERATELY DOES NOT CHANGE:
  - Position. Still the last child of the price row on mobile, still inline beside the star
    rating on desktop. Nothing above or below it moves.
  - border-radius stays 12px. The fully-round shape is exactly what stops it reading as a
    button: every real button on this page is 3-4px. Keeping it round is load-bearing.
  - font-size. Left at whatever the existing per-breakpoint rules set (13px / 14px), so this
    cannot accidentally resize the desktop chip. Weight carries the emphasis instead.
  - Colour family. #B40A0A is the brand's existing sale red, already used on sale prices and
    the cross-sell offer lines. Reusing it keeps the system coherent AND keeps #244317
    reserved for Add to Bag, which is the mistake attempt 1 made.
  - The 1px ::before divider before the pill on mobile is left alone.

NOT IDEMPOTENT. Run order: patch_parity.py -> patch_pill.py
"""
import io, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PARITY = 'new/assets/hl-pdp-parity.css'

BLOCK = """

/* ============================================================================
   OFFER PILL EMPHASIS (cl 2026-10-07)
   Same position, same footprint, same round shape - more presence.
   The class is repeated (.pdp-promo-pill.pdp-promo-pill) because an existing
   rule at [data-hl-block="product_promo"] .pdp-promo-pill sets padding and
   height with !important and outranks a single class.
   ============================================================================ */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill.pdp-promo-pill {
  box-sizing: border-box !important;
  background: #FDF4F4 !important;
  border: 1px solid rgba(180, 10, 10, 0.32) !important;
  border-radius: 12px !important;
  height: auto !important;
  min-height: 26px !important;
  padding: 4px 11px !important;
  display: flex !important;
  align-items: center !important;
  gap: 6px !important;
  text-decoration: none !important;
}

/* Weight, not size. The existing per-breakpoint rules keep 13px on mobile and
   14px on desktop; going to 700 is what makes it stop reading as a caption. */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill .pdp-promo-text {
  font-weight: 700 !important;
  letter-spacing: 0.01em !important;
  color: #B40A0A !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
}

/* Was display:none. It is an affordance for a link that really does something -
   on these PDPs it scrolls to the Choose your offer module. */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill .pdp-promo-arrow {
  display: inline-block !important;
  flex: 0 0 auto !important;
  color: #B40A0A !important;
  font-size: 15px !important;
  line-height: 1 !important;
  opacity: 0.8 !important;
}

/* Keyboard users get the same edge treatment, not a browser default ring. */
body.hl-pdp-page #MainContent .shopdev .pdp-promo-pill:focus-visible {
  outline: 2px solid #B40A0A !important;
  outline-offset: 2px !important;
}
"""

css = io.open(PARITY, encoding='utf-8', newline='').read()
assert 'OFFER PILL EMPHASIS' not in css, 'already patched - rebuild with patch_parity.py first'
assert 'OFFER VISIBILITY' not in css, 'the reverted full-width bar is present - rebuild from patch_parity.py'
io.open(PARITY, 'w', encoding='utf-8', newline='').write(css + BLOCK)
print('patched  %s  +%d bytes' % (PARITY, len(BLOCK)))
