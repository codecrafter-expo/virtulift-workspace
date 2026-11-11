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
