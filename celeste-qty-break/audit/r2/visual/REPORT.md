# Round 2 - visual parity (saved by the lead from the agent's reply)

Every round-1 item marked applied in the visual area PASSES at 390, 375 and 1440 (tiers, colours/tiles, Your Bundle,
popup: T-01..T-14, F01..F20, TY-08..17; Figtree widths within the deliberate font difference). No P1/P2. 34 page loads
(26 TC, 8 Celeste - the 8 Celeste loads predate the CelesteQAbot token; r2common.open_init now appends and enforces it).
TC's timed Recart "FALL SALE" modal (shadow root #recart-popup-root) is missed by the harness sweep - hidden per shot.

New P3s and fixes:
- N1 "tap/click to customize" arrow hugs the text (TC renders a space, ~3.3px) -> trailing space in the text spans.
- N2 desktop (F20 side effect): long names wrap in 68px columns and that slot's size line drops 11px -> slot text grows
  to fill the slot, size line pushed to the bottom (margin-top:auto); labels at TC's 12px.
- N3 TC also slides in its delivery row and buy form -> add .clx-pk__ship and .clx-pk__buy to the entrance list.
- N4 at 375 the Top Seller pill (84.8px on a 78px tile) overhangs right only and covers the Custom Pack corner by 2.4px
  -> centre with left:50% + translateX(-50%).
- N5 desktop popup arrow chevron 6x11 vs TC ~7x13 -> 7x13.
Owner: 6-Pack tiles show 3 garments (photos fix it); Custom Pack drawn (photos fix it).
Deliberate: Length row (+91.6px popup), length line in slots, no "Color::" typo. Not verifiable: sold-out tile with live data.
Composites: audit/r2/visual/sbs_<state>_<vp>.png (88). Data: audit/data/r2visual/. Scripts: audit/r2/visual/.
