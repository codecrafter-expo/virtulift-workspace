# -*- coding: utf-8 -*-
"""
assets/hl-pdp-parity.css - give the cross-sell card the bag's type.

WHY THIS FILE AND NOT THE SECTION. sections/pdp-cross-sell-tabs.liquid exposes the card's
title / price / promo size and colour as merchant settings, and its own <style> reads them.
None of that reaches the PDP: hl-pdp-parity.css is loaded AFTER the section's inline <style>
and restates every one of those properties at
`body.hl-pdp-page #MainContent .pdp-cross-sell-card-*` with `!important` - higher specificity
AND later. So the settings were dead letters on this template, and the only way to move these
pixels is here. The template settings were still corrected to match (patch_template.py), so
the two agree and nothing silently contradicts the merchant UI.

Values measured on the LIVE bag's .hl-cyf__* card on 2026-10-06. Appended LAST because the
rules it supersedes are themselves `!important`, including a `@media (min-width: 1024px)`
block near the end - only source order settles that.

Font families are deliberately NOT changed. The bag is Jost; this PDP is Figtree/Mukta
(see the live design-system note), and one rail in a different face reads as a bug.

NOT IDEMPOTENT - rebases from xsell-base/ each run.
"""
import io, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SRC = 'xsell-base/assets/hl-pdp-parity.css'
DST = 'new/assets/hl-pdp-parity.css'
MARK = 'CROSS-SELL CARD -> BAG CARD PARITY'

if not os.path.exists(SRC):
    shutil.copyfile('live/assets/hl-pdp-parity.css', SRC)

css = io.open(SRC, encoding='utf-8', newline='').read()
assert MARK not in css, 'baseline already patched - re-pull live/assets/hl-pdp-parity.css'

BLOCK = """

/* ============================================================================
   CROSS-SELL CARD -> BAG CARD PARITY (cl 2026-10-06)
   The owner asked for the bag's "Complete Your Fit" card on the PDP rail:
   a "+" on the image, then the TITLE, then one price row holding the struck
   compare-at, the price, and the offer on its own line.
   Every value below was measured on the live bag's .hl-cyf__* that day.
   LAST in the file on purpose - the rules it replaces are also !important,
   and one of them sits in a (min-width: 1024px) block further up.
   ============================================================================ */
body.hl-pdp-page #MainContent .pdp-cross-sell-card-title {
  font-size: 12px !important;
  line-height: 15px !important;
  font-weight: 700 !important;
  color: #0C0A09 !important;
  margin: 0 !important;
  padding: 8px 8px 0 !important;
  display: block !important;
  white-space: normal !important;
  overflow: visible !important;
  text-overflow: clip !important;
}

/* TWO lines, where the bag clamps to one. The bag's names sit on a 698px row;
   these cards are 188px desktop / 156px mobile, where a single line truncates
   nearly every title ("Everyday High-Waisted Poc..."). min-height reserves both
   lines so cards in a row still bottom-align. */
body.hl-pdp-page #MainContent .pdp-cross-sell-card-title span {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 30px;
}

body.hl-pdp-page #MainContent .pdp-cross-sell-card-price-row {
  display: flex !important;
  flex-wrap: wrap !important;
  align-items: baseline !important;
  gap: 4px !important;
  margin: 0 !important;
  padding: 2px 8px 8px !important;
}

body.hl-pdp-page #MainContent .pdp-cross-sell-card-price {
  font-size: 12px !important;
  line-height: 14.4px !important;
  font-weight: 600 !important;
  color: #666666 !important;
}

/* Same SIZE as the price. In the bag the weight carries the contrast, not the
   size, which is why the struck price does not look like fine print. */
body.hl-pdp-page #MainContent .pdp-cross-sell-card-compare {
  font-size: 12px !important;
  line-height: 14.4px !important;
  font-weight: 400 !important;
  color: #666666 !important;
  text-decoration: line-through !important;
}

/* flex 0 0 100% drops the offer onto its own line beneath the two prices. */
body.hl-pdp-page #MainContent .pdp-cross-sell-card-promo {
  flex: 0 0 100% !important;
  min-width: 0 !important;
  margin: 0 !important;
  display: block !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  -webkit-line-clamp: none !important;
}
body.hl-pdp-page #MainContent .pdp-cross-sell-card-promo,
body.hl-pdp-page #MainContent .pdp-cross-sell-card-promo * {
  font-size: 10.5px !important;
  line-height: 14px !important;
  font-weight: 600 !important;
  color: #971B1B !important;
  /* Measured 2026-10-06 on the 156px mobile card: the volume-ladder label
     "Buy 2, 10% Off | Buy 3, 20% Off" is 139px against 138px of room - ONE pixel
     over, which is enough for text-overflow to eat "Off" and leave an ellipsis.
     The bag's own CSS records the identical trap at 11px. -0.01em claws back
     ~3px across the string and is invisible at this size; the alternative was
     breaking the 8px gutter the whole card is aligned to. */
  letter-spacing: -0.01em !important;
}

/* Inset to the same 8px gutter as the text, inside the card's border. The bag's
   card carries no swatches; these stay because they set data-hl-quick-color,
   which is what makes the quick-view sheet open on the colour the card shows. */
body.hl-pdp-page #MainContent .pdp-cross-sell-swatches {
  margin: 0 !important;
  padding: 0 8px 10px !important;
}
"""

os.makedirs('new/assets', exist_ok=True)
io.open(DST, 'w', encoding='utf-8', newline='').write(css + BLOCK)
print('patched  %s   %d -> %d bytes' % (DST, len(css), len(css) + len(BLOCK)))
