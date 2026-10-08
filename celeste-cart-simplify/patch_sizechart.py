# -*- coding: utf-8 -*-
"""
Size Chart popup: fit the tables on a phone, no sideways scrolling.

THE BUG. snippets/celeste-pdp-new-styles.liquid sets, inside its mobile block:

    .shopdev-halara-legging-product-page-new .pdp-size-chart-table { min-width: 620px }

620px of table in a 390px screen. The wrapper is `overflow-x: auto`, so instead of failing
visibly it turned into a horizontal scroller: at rest you see Size / US SIZE / half of Waist,
and Hip only exists if you drag. The same applies to Product Measurements (Size / Inseam /
Outseam). Reported by the owner with screenshots of both scroll positions.

Not the quick-view's size guide - that one (sections/hl-size-guide.liquid + .hl-sg__ in
hl-quick.css) was measured at 390px and already fits with 0px of overflow. This is the PDP's
own chart, built by assets/pdp-size-chart-v2.js.

THE FIX. The table is already `width:100%; table-layout:fixed`, so with the min-width removed
it divides the wrapper into equal columns and fits exactly. Budget at 390px:
    wrapper 358px / 4 columns = 89px, less 12px padding = 77px of text at 11px
    widest cell "25.5-26.5" ~= 48px, widest header "Waist (in)" ~= 54px   -> both fit
At 320px: 288/4 = 72px, less 12 = 60px - still clears both, and a header may wrap to two
lines, which is the correct failure mode rather than hiding a column.

Horizontal padding drops 10px -> 6px to buy that room back; vertical stays 8px so the rows
keep their height. overflow-x:auto is deliberately LEFT in place as a safety net for a future
chart with more columns - it just never triggers now.

NOT IDEMPOTENT - rebases from xsell-base/ each run.
"""
import io, os, shutil, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

SRC = 'xsell-base/snippets/celeste-pdp-new-styles.liquid'
DST = 'new/snippets/celeste-pdp-new-styles.liquid'

if not os.path.exists(SRC):
    os.makedirs(os.path.dirname(SRC), exist_ok=True)
    shutil.copyfile('live/snippets/celeste-pdp-new-styles.liquid', SRC)

css = io.open(SRC, encoding='utf-8', newline='').read()


def sub(s, old, new, label):
    assert s.count(old) == 1, 'ANCHOR %s: found %d, expected 1' % (label, s.count(old))
    return s.replace(old, new)


P = '.shopdev-halara-legging-product-page-new '

# 1. the 620px floor that forced the scroll
css = sub(
    css,
    P + '.pdp-size-chart-table{min-width:620px}',
    # min-width:0 lets table-layout:fixed divide the wrapper exactly; word-break keeps a long
    # header inside its column instead of pushing the table wide again.
    P + '.pdp-size-chart-table{min-width:0;width:100%;table-layout:fixed}'
    + P + '.pdp-size-chart-table th,' + P + '.pdp-size-chart-table td{overflow-wrap:break-word;word-break:normal}',
    'sizechart/min-width')

# 2. tighter horizontal padding so the narrowest phone still clears the widest cell
css = sub(
    css,
    P + '.pdp-size-chart-table th,' + P + '.pdp-size-chart-table td{padding:8px 10px;font-size:11px}',
    P + '.pdp-size-chart-table th,' + P + '.pdp-size-chart-table td{padding:8px 6px;font-size:11px}',
    'sizechart/padding')

os.makedirs('new/snippets', exist_ok=True)
io.open(DST, 'w', encoding='utf-8', newline='').write(css)
print('patched  %s  %d bytes' % (DST, len(css)))
