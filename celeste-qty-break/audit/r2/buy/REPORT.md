# Round 2 - buy rows + typography (saved by the lead from the agent's reply)

Dev theme confirmed serving the local clx-pack.liquid (1,804 lines). 24 page loads (Celeste 13, TC 11); cart writes
blocked; Apply Code only in throwaway sessions. **Price maths: 138/138 checks pass** (23 states x both products x 390/375/1440).

## Re-checked round-1 items
PASS: B-01 (soft-disabled "Select A Size", click shakes, 0 adds), B-02 (Singles per item at qty 1/2/3/6), B-03/B-10 (sticky
bar identical: 390x65, 370x48 #0b0b0b "Add To Cart", hidden >=768, shown at 767), B-04/B-13/TY-07, B-05/TY-03, B-06/TY-01/02,
B-07, B-08 at 375 and 1440, B-11/B-12, B-14, B-15, B-16, B-17, TY-04, TY-06 (font loads; 40% of 80 TC strings within +-1.5%
on phones vs 22% with DM Sans; mean 2.9%, worst 8.7%), TY-08..15, TY-17, TY-18, TY-19.
**FAIL (regression) B-08 at 390:** the offer stays on one line but the button never shrinks: `.clx-pk__dc` is a one-column
grid whose column grows to fit its content, so the row is 368.6-399.5px in a 358px column and Apply Code is cut off by up
to 25.5px on a 390 screen. B-09 partly fixed (26px phones / 60px desktop vs TC 12px; was 88).

## Fixes proposed
- F1 (P1): `.clx-pk__dc { grid-template-columns: minmax(0, 1fr) }`; button `flex: 0 1 140px; min-width: 92px; padding: 6px 8px`.
  Previewed at 390: Scrunch 112.5/109.4/98.5px, UltraSculpt 109.4/107.7/129.4px; 430: 140/140/138.5. Offer on one line.
- F2 (P3): zero the theme's bottom margin on the custom_liquid block holding the widget (phones 26 -> 12px).
- F3 (P3, regression): desktop slot labels back to 12px (v3 set 11px).
- F4 (P3): sticky bar appears ~73px later than TC - lift the observed hidden theme button onto ours (previewed +0.4px).
- F5 (P3): TC fades the sticky bar .5s - `transition: opacity .5s, display .5s allow-discrete` + `@starting-style`.
- F6: leave TY-16 (a blanket capitalize would write "With" in the applied text).

## Known / deliberate
Remaining width differences are the font itself (only licensing Sk-Modernist closes them). Desktop "Top Seller" 14px vs
TC 15px (column-keyed). UltraSculpt Singles x6 ships-free check uses the BXGY price ($199.60) not the 6-Pack Bundle
($159.99) - both > $75, badge correct.

## Price maths (all PASS)
UltraSculpt: Singles $49.90 / code $39.92; 3-Pack $149.70 -> $99.80, $33.26 -> $26.61, code $79.84; 6-Pack $299.40 -> $159.99,
$26.66 -> $21.33, code $128; Save $69 / $171. Scrunch: Singles $39.95 / $31.96; 3-Pack $119.85 -> $79.90, $26.63 -> $21.30,
code $63.92; 6-Pack $239.70 -> $159.80, code $127.84; Save $55 / $111. Ships Free before/after code: Scrunch x2, x3 and the
3-Pack lose it with the code ($63.92 < $75) - correct.

Files: composites `audit/r2/buy/sbs_*.png` (48), data `audit/data/r2buy/`, scripts `audit/r2/buy/`, raw `audit/shots/r2buy/`.
