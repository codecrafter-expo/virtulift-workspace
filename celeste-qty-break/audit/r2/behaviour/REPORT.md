# Round 2 - behaviour + carts (saved by the lead from the agent's reply)

Tested us / sc at m and d (+ m375, short desktop), page code byte-identical to local clx-pack.liquid (md5 af0d04c9).
~34 page loads, 4 real cart adds (all cleared; no checkout). 10 of 13 behaviour rows fully match TC; 0 widget console errors.

PASS: no-size soft-disabled button + 508-518ms size shake on click/Enter/Space (no toast/scroll/add); "Mixed Sizes" label and
shared-size push; Customize / re-customize / Custom Pack centre the bundle (re-customize keeps sizes by slot); tier change
collapses expanders, own Top Seller per tier (6-Pack = 6 distinct), ?pack=3/6 written and honoured on load; "6x Black",
"3x Black, 3x Almond Milk", expanded "2x ..."; sold-out struck tile + inert Customize + editor switch + "N Item(s) Out of
Stock" (real on US: the 6-Pack browns pack at Full Length - no Buckskin Full Length variant; simulated on SC); keyboard
(arrows move+select, one tab stop per group, Enter/Space, Escape, focus back to the slot); popup (desktop arrows loop,
x3 hover zoom, progress (i+1)/N on phones only, "Add To Bundle"/"Update"/"Select A Size"); Apply Code (is-loading,
aria-busy, clipboard "FALLSALE", applied state, prices); bounce re-arms; entrance once (desktop tiers ~600ms idle).

FAIL -> fixes:
- R2-1 (P2) "Mixed Sizes" leaves the hidden-active size outlined: hl-pdp-parity.css `.pdp-size-btn.active` carries an ID
  and !important -> add an ID-specific selector to the mixed rule.
- R2-2 (P2) the sold-out switch to the editor happens below the fold (quiet path) -> scroll the editor into view except at boot.
- R2-3 (P2) desktop: blocks already on screen fade out when the widget boots, then back in -> add the anim class at parse
  time (TC has it in markup from first paint) or skip blocks already on screen.
- R2-4 (P2) sticky tap with no size: the theme's parse-time window-capture size gate runs before the widget's guard ->
  register the widget's window capture listener at parse time and assign the guard after boot.

Carts (cleared, no checkout):
- (a) US 3-Pack Top Seller at M via the STICKY bar, FALLSALE first: Black/Mood Indigo/Hot Fudge 7/8 M, $149.70 -> $99.80 -> $79.84. PASS
- (b) US 6-Pack Top Seller at L: form carried the 6 distinct variants; widget $159.99 / code $128; cart read not captured
  (page navigated to /cart mid-read). Earlier session verified $159.99 -> $128.00 on a real cart.
- (c) SC Custom Pack built only in the popup (picker "Mixed Sizes"): Carbon XS, Hot Fudge M, Black XL 7/8 -> $119.85 -> $79.90.
  The theme's size gate did not block (the first popup pick clicks a theme size button). PASS
- (d) US Singles M x2 -> quantity=2, $99.80. PASS
The $0 "Black" line = Belt Bag Fanny Pack (variant 44925205282867), posted ~9-10s after each add by theme asset hl-bag.js
(applyCartSet) on /cart?view=halara - the cart page's free-gift rule (gift ladder 79.9 / 249), not the widget.

Notes: "Out Of Stock" renders capitalised (TC's button is capitalize too). Measurements panel under the size picker still
shows the hidden-active size in the "Mixed Sizes" state (theme element, P3). Pre-token runs (~34 loads + 4 adds) may show
as human sessions/ATCs in analytics.
Files: audit/r2/behaviour/ (sbs_mixed_sizes_m, sbs_oos_autoswitch_m, sbs_sticky_unfinished_m, anim_timeline_{us,sc}_d),
audit/data/r2behaviour/ (summarize.py prints the matrix), audit/shots/r2behaviour/.
