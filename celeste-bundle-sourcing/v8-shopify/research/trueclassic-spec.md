# True Classic pack-selector reference

Observed 2026-11-06 using an isolated Edge/Playwright browser. Read-only UI interaction; no cart or order actions.

Reference: https://www.trueclassictees.com/products/the-staple-6-pack?view=pdp-liquid-custom-packs

The original `/products/classic-crew-neck-t-shirts-6-pack` URL redirects to this builder. It matches the supplied Classic Crew Neck screenshots. The live font is `Modernist, sans-serif`; use Celeste's existing font rather than importing the other brand's proprietary font.

## Verified interaction model

1. The six-pack starts with a complete **Best Sellers** colour assortment. Colour choices are already finished; size is initially unselected. The visible count is `6 / 6` even before sizes are chosen, so it means filled colour slots, not checkout readiness.
2. Choosing **M** in the main size row applies M to every item immediately. Customers can finish a default bundle with one size selection.
3. Preset chips include Best Sellers, All Black, All White and deal assortments. Selecting a preset changes colours immediately while preserving sizes. Verified after applying L to all six: selecting Best Sellers restored its six colours and retained L on all six.
4. Tapping a product card opens its customizer. Main page scrolling is locked. The close button receives focus.
5. Colour and size changes inside the customizer are **draft changes**. The bundle stays unchanged until confirmation. With no size, the two footer actions are disabled and the right action says **Select A Size**. Once valid, the right action says **Update (1)**.
6. Verified updating slot 2 from Carbon to Navy, size M, changed only slot 2. The dialog closes and the card shows Navy and M.
7. Closing with X, Escape, or tapping the backdrop dismisses the dialog. Escape and backdrop return focus to the originating card. A colour change followed by X did not change the underlying bundle.
8. **Apply To All (6)** copies BOTH the selected colour and size, not just size. It first replaces footer actions with `Apply Black · L to all 6 shirts in your pack?`, plus Cancel and Apply To All. Cancel returns to editing; confirmation changed all six to Black/L.
9. **More** expands the colour picker from the first 9 swatches to 32 and becomes Less. More does not navigate to another page; it grows the sheet upward. All selected item photos follow the colour.
10. The gallery is horizontally swipeable and exposes approximately two full portrait photos plus a sliver of the next. A progress indicator sits at its lower edge. The selected colour name appears above swatches.

## Measured mobile geometry

Viewport **390 × 844 CSS pixels** (measurements are CSS pixels, not the supplied screenshots' physical pixels).

| Element | Observed geometry / typography |
|---|---|
| Content gutter | 10px each side; content width 370px |
| Main size buttons | 7 across; each approximately 46 × 40px |
| Preset header | 28px high; `Pick Your Colors`, arrow buttons at right |
| Preset chips | 44px high, 10px radius, 8px internal icon/text gap; 14px text, selected weight 600; horizontal rail |
| Preset-to-bundle-header spacing | 20px |
| Bundle heading | 14px text; bold Your Bundle, regular `tap to customize`, right-aligned count |
| Bundle-header-to-grid spacing | 10px |
| Six-item grid | 3 columns × 2 rows; 8px column/row gaps |
| Card | 118 × 166.5px before size; 184.5px high once size displayed; 10px radius; pale grey background |
| Card photo | 114 × 142.5px inside transparent 2px selection border; **4:5 portrait ratio** |
| Card colour/size labels | 14px bold on mobile, line-height 1; 4px gap between colour and size; 6px bottom padding |
| Sheet, collapsed colours | Full width; 540px tall; top at y=304; 22px rounded top corners |
| Sheet, More expanded | 628px tall; top at y=216; same bottom position |
| Sheet gallery | Approximately 214px high at 390px viewport width |
| Sheet close | 36 × 36px round button, 12px top/right over gallery |
| Sheet body | `overflow:auto`, padding `0 12px 12px`; body grows until viewport limit |
| Swatches | 34 × 34px; selected swatch gets an outside ring |
| More/Less | 30px high; 14px bold, 17px radius |
| Footer | 88px high, padding `12px 18px 18px`; separate from scrollable body |
| Footer actions | Two equal 171px columns, 12px gap, 58px high; 16px bold; 5px radius |
| Backdrop | Black at 60% opacity |
| Motion | Backdrop transition 0.28s; sheet slide 0.34s |

The section from Pick Your Colors through the six cards, price, main CTA and delivery line fits roughly 680px in the captured 390px-wide page with sizes unselected. That is the key compactness benefit: no six individual colour rows and no repeated large fit controls.

## Desktop

At **1440 × 1000** the live purchase column is 588px wide. True Classic uses six small cards in one row there (approximately 91 × 129px each), 8px gaps. The customizer is a centered dialog, 560px wide, 16px corner radius, approximately 586px high with colours collapsed, maximum height 95vh. Its gallery is approximately 524 × 286px. It retains the same footer and size/swatch hierarchy.

Celeste's user specifically requested the six leggings as paid row then free row, so retain **3 × 2** in the narrower Celeste purchase column instead of blindly copying True Classic's desktop six-across sizing. Preserve Celeste's native desktop main-gallery layout.

## V8 adaptation, below Gifts Unlocked

- Keep existing offer selection and Gifts Unlocked above this section. Do not add a duplicate quantity tier selector.
- Order: one shared Length control; Size row + Size guide; preset chips; `Your bundle · tap to customize`; paid/free photo cards; concise per-pair/total summary; existing delivery and add-to-bag controls.
- Two leggings: one row with Pair 1 and Free pair 1. Four: 2 × 2, paid top row and free bottom. Six: 3 × 2, paid top row and free bottom. This preserves the user's requested relationship without a long repeated picker.
- Default the first verified supplier preset; choose size once. Switching presets preserves fit. Switching offer tiers should also preserve the currently shared size/length when a new tier is first created.
- Cards show colour name and brief paid/free label. Only show a separate size label when it is useful to explain a customized/mixed fit. Avoid swatches beneath every card.
- Tap opens the colour-specific existing Shopify image gallery and draft size/length/colour controls. Preserve authentic supplier options and use existing images; do not invent product colours/fit variants.
- Keep the user's requested hidden-colour pattern: show three swatches + More by default, include the selected colour if it is outside the first three, expand to six. This is a deliberate adaptation; the reference hides 23 of 32 colours, not three of six.
- Use `Save changes` for one pair and `Apply to all (N)` for all pairs. Before applying all, clearly confirm the colour, size, length and number of pairs because this replaces the whole assortment.
- X/Escape/backdrop cancel draft edits and restore focus/scroll. A size guide should open above the customizer or preserve the draft and restore it when returning.
- Use native dialog/focus management; disable unavailable colour-size-length combinations or make availability clear before save. Keep action buttons visible while the sheet body scrolls on shorter phones.
- On the main page, the common path is **choose one pack, choose one size, add to bag**. Individual editing is optional.

## Evidence files

Scripts and raw evidence currently reside at:
`celeste-bundle-sourcing/v7-shopify/pack-selector-research/` (research only; no V7 application mutations).

Reproduction scripts:
- `inspect_trueclassic.py` — initial page evidence.
- `interact_trueclassic.py` — draft/cancel/save, More/Less, Apply All, preset size preservation.
- `measure_trueclassic.py` — global-size, Escape/backdrop, desktop measurements.

Selected screenshots in its ignored `captures/` directory:
- `01-mobile-bundle.png`
- `02-sheet-initial.png`
- `03-sheet-more.png`
- `06-ready-to-save.png`
- `08-apply-all-confirmation.png`
- `12-global-size-M.png`
- `15-desktop-bundle.png`
- `16-desktop-customizer.png`

Machine-readable measurements: `trueclassic-interactions.json`, `trueclassic-additional.json`. Initial public DOM: `trueclassic-initial.html`.

Limits: full keyboard focus-trapping across every child control, out-of-stock replacement behavior and cart pricing were not tested. One desktop gallery photo was still loading at capture time; mobile photos loaded. No cart was created. Screenshots are observations of the reference, not assets to reuse on Celeste.
