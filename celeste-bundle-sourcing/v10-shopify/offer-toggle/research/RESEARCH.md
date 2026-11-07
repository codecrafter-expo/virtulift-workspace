# Grüns quantity selector: live reference

Inspected https://gruns.co/products/gruns on 2026-11-06 with standalone Edge/Playwright at 393×852 and 1440×1000. Clicked Adults 1 → 2 → 1 at each width. No cart/checkout actions were taken; the guard aborted one background `/cart/update.js` request.

| Part | Verified live styling |
|---|---|
| Selector width | 353.72px on mobile393; 470px in desktop1440 purchase column |
| Outer pill | 51.59px high; white; 1px black border; 5px padding; fully rounded; no shadow |
| Segments | Equal flex widths; 39.59px high; 8px vertical/16px horizontal padding; no inter-segment gap |
| Segment text | Work Sans, 18px/21.6px, weight600, black |
| Selected segment | Background `#DAECE3`, 1px `#0A1912` border, fully rounded |
| Unselected segment | Transparent background, 1px white border, same font weight |
| Heading | Work Sans bold700; mobile16px/25.6px, desktop20px/32px |
| Heading row | Inline heading+badge, flex gap16px, margin-bottom16px |
| Badge | 14px/16.8px weight500; padding4px8px; radius4px; tag icon+text gap4px |
| Badge at1 | Transparent background, 1px dashed `#808F88`, gray `#707070` text |
| Badge at2 | `#00572C` background and solid border; white text |
| Section | Top border; padding-top24px; margin-bottom24px |
| Transition | 300ms cubic-bezier(.4,0,.2,1) background/border changes; no sliding thumb |

Each option is a native radio input with an associated label; checked state changes immediately. The label fill and badge animate in place. Neither URL nor scroll position changed during any observed switch. The selected pill has the same dimensions as the inactive one.

## Faithful V10 adaptation

- Replace the old green banner with a `Select Offer` heading and compact value badge, followed by three equal pill segments.
- Keep the live reference's white shell, 1px outline, 5px inset and pale mint active segment. Use V10's existing font family for consistency unless explicitly matching Work Sans.
- Use the user's full offer names, split as `Buy 1` / `Get 1 Free` (and equivalents for tiers 2/3), within three equal horizontal segments. These are clearer than abbreviations while accommodating the 320px edge case.
- Preserve current selection initially. Switching a segment should immediately update the 2/4/6 visible pairs, matching four presets, hint, CTA price and review quantity without moving the page.
- Apply the selected-state color/border fade; do not add a separate moving thumb. An unobtrusive right badge may gain the solid treatment on higher tiers, matching Grüns' live behavior.
- Keep the removed Bundle & Save header, large offer cards and Gifts Unlocked absent.

## Evidence

`research.json` contains computed styles, rectangles and click results for both widths. `gruns-393-pill1.png` / `gruns-393-pill2.png` and desktop equivalents are exact component crops. `gruns-393-choice1.png` / `choice2.png` and desktop equivalents include surrounding purchase layout. Initial screenshots are also retained.

Limits: observed rendered UI and client-side state only; no checkout, subscription, inventory or fulfillment behavior was tested.
