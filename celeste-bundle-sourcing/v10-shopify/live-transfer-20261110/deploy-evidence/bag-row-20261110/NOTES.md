# Bag row: offer suffix removed, badge and Remove bundle put on one line

2026-11-10. Live theme 146022301747. Both defects were reported by the owner from a
phone screenshot of a real 4-pair (tier 2) bag.

## 1. "- Buy 2, Get 2 FREE" on the end of the product name

`assets/clx-v10-cart.js:144` wrote the offer into the line name:

    _sb_name: 'UltraSculpt Leggings - Buy ' + n + ', Get ' + n + ' FREE'

and `assets/sb-cart.js` renders `_sb_name` in preference to `product_title`. With the
badge and the muted sentence both naming the offer too, a row said the same thing three
times.

`_sb_name` cannot simply be dropped: the product's real title is "UltraSculpt
High-Waisted Tummy Control Leggings V10.0", and the owner's standing instruction is that
a version number never reaches a shopper's cart. So the suffix comes off and the clean
name stays: `_sb_name: 'UltraSculpt Leggings'`.

That fixes new adds only, so sb-cart.js also strips a trailing " - Buy N, Get N FREE"
when it renders a line. Bags already holding the old name - including the owner's -
clean themselves up on next render, with nothing to re-add.

## 2. "Remove bundle" sat under the badge instead of beside it

`.sb-line__meta` is `flex-wrap:wrap`. Paid rows get `.sb-line__pair`, a 13px unpadded
sentence, and it fits beside the remove control. Free rows get `.sb-line__tag` instead -
uppercase, letter-spaced, padded, so the pair measured wider than the row had and
wrapped.

Fixed with a `sb-line__meta--v10` modifier, NOT by changing `.sb-line__meta`: that class
also dresses the V3 bag, which is live and signed off. The modifier sets nowrap, lets the
pill shrink its type slightly on a narrow phone rather than push the control onto its own
line, and keeps both from breaking mid-word.

## Verification status

All three files are deployed and hash-verified on the live theme:

    clx-v10-cart.js  2d41e38d... -> 801b7883...
    sb-cart.js       27cd04f6... -> 3534a5d6...
    sb-cart.css      8e8f12a3... -> 70a35a0a...

NOT SEEN RENDERED. Every cart write from the QA bot returned HTTP 429, on BOTH
celestelamour.com and 5k20rb-1r.myshopify.com. verify_row.py measures the real claim -
it compares the badge's and the button's bounding boxes rather than just finding both in
the DOM - and should be re-run once the block lifts.

Note: a read of a theme file immediately after themeFilesUpsert returned the PRE-write
content with no error. It converged on the next read. Do not read back in the same
breath as the write and conclude it failed.

---

## 3. Grey band above and below every cart thumbnail (2026-11-10)

`.sb-line__img` was `76x92` with `object-fit:contain` over `background:var(--sb-card)`
(#F3F1EC). The cart photographs are **1254x1254 - square** (confirmed from the Admin API,
every Black 7/8 variant). A square image contained in a 0.826 box renders 76x76 and leaves
8px of card beige above and below. The breakpoints had the same shape: 64x78 and 56x68.

Recolouring the strip would not have fixed it. Sampling the photograph's own corners gives
**rgb(218,223,228)** - a cool grey-blue - against the card's warm **rgb(243,241,236)**. Any
colour behind a contained image is a second off-white meeting the first, so a white fill
would have traded a beige band for a white one, not removed the seam.

So the letterbox was removed rather than restyled: the box is squared to the asset
(76x76, 64x64, 56x56) and `object-fit:cover` guarantees a fill for anything in the bag that
is not square - the upsell tank, the belt bag. At a matching aspect cover crops nothing, so
the leggings photographs are untouched. The `<img>` width/height attributes were squared
too so the row reserves the right space before the CSS lands.

Checked across the whole live theme: exactly 3 CSS rules target `.sb-line__img`, all three
are these, nothing else overrides the height.

Shared with the V3 bag deliberately - the same letterboxing was there, on the same media.

Hashes: sb-cart.css 70a35a0a -> 765b15ca, sb-cart.js 3534a5d6 -> e41664f1. Read-back matched.

NOT SEEN RENDERED: the cart add returned HTTP 429 again. The geometry is deterministic
(square asset + square box + cover cannot letterbox), but that is an argument, not an
observation. verify_thumb.py measures box ratio, image ratio and the actual band in pixels;
re-run it when the block lifts.
