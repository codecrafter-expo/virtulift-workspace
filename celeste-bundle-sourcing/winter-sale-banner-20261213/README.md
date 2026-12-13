# Black Friday -> Winter Sale, on the banner and in the cart

Asked for on 2026-12-13: replace Black Friday in the banner with
"Winter Sale - Buy 1, Get 1 Free + Free Shipping", and in the cart's
"Match Your Leggings" card replace "Black Friday" with "Winter Sale".

## The banner is built from two settings, not one

The bar renders as:

```html
<b>{{ sq_promo_offer }}</b><span class="clx-annc__plus">+</span><b>{{ sq_promo_perk }}</b>
```

and `sq_promo_perk` is **already** `Free Shipping`. So putting the whole
requested sentence into `sq_promo_offer` would have rendered

> Winter Sale - Buy 1, Get 1 Free + Free Shipping **+ Free Shipping**

The asked-for line is reached by changing the first half only:

| setting | from | to |
|---|---|---|
| `sq_promo_offer` | `Early Black Friday Sale - Buy 1, Get 1 Free` | `Winter Sale - Buy 1, Get 1 Free` |

(The request wrote a double space after the dash; a single space is used, which
is what HTML renders either way.)

## Files changed on LIVE theme 146022301747

| file | change |
|---|---|
| `templates/product.square-hero-v10.json` | `sq_promo_offer` |
| `templates/product.square-hero-v3.json` | `sq_promo_offer` |
| `templates/product.square-hero-v2.json` | `sq_promo_offer` |
| `templates/product.square-hero.json` | `sq_promo_offer` |
| `assets/sb-cart.js` | `<span class="sb-bras__event">Black Friday</span>` -> `Winter Sale` |
| `snippets/clx-square-pdp-styles.liquid` | the clipping note, re-measured (comment only) |

Only **one live product** uses a square-hero template today - the V10 landing
page, on `square-hero-v10`. The other three templates carry no live product after
the catalogue prune, but they held the same stale seasonal line and were updated
too, so nothing reassigned to them later resurrects Black Friday in December.

## The clipping trap this had to clear

`clx-square-pdp-styles.liquid` warns that the bar is one line with `nowrap`, so a
message too long is **CLIPPED, not wrapped** - it looks like nothing is wrong
while the last words are simply not drawn. The old line had already hit this:
325px of text inside 300px of bar on a 320px phone.

So the new wording was measured on the live page rather than assumed:

| viewport | rendered | font | fits |
|---|---|---|---|
| 320px | 217px | 9.6px | yes |
| 360px | 243px | 10.8px | yes |
| 390px | 262px | 11.7px | yes |
| 430px | 282px | 12.5px | yes |
| 1440px | 336px | 15px | yes |

Roughly 100px of headroom at 320px, because the new first half is 12 characters
shorter than the old. `winter-verify.json` has the raw figures and
`winter-banner-390.png` the rendered bar.

The note in the stylesheet cited its measurement against the old wording, which
would have quietly become untrue, so it now records both the old case and
today's numbers, and says that any future wording must be measured again. That
edit is comment-only: the script splices it by index and asserts the file is
byte-identical outside the comment.

## Verified

- Banner: `tools/verify_banner.py` - reads the live bar at five widths. Every one
  says "Winter Sale - Buy 1, Get 1 Free + Free Shipping", none clipped.
- Cart: `tools/verify_cart_text.py` - fetches the **served** `sb-cart.js` from the
  CDN (not the file as written) and confirms `sb-bras__event">Winter Sale<` is
  present and `Black Friday` is gone. `cart-asset-verify.json`.
- Whole theme re-scanned: of 621 files, **one** mentions Black Friday - the
  stylesheet comment, deliberately, as the historical case.

**Not verified:** the bra card rendered in a real bag. Building a cart as
CelesteQAbot has been answering 429 for days, and the label does not come off to
get a greener result. What is proven is the script the bag runs.

## Rollback

```powershell
cd C:\Users\keita\AppData\Local\Temp\...\scratchpad
python mr_winter_sale.py --rollback --confirm
```

or upsert the five files in `live-backup-20261213T163608Z/` back to theme
146022301747; `manifest.json` holds their md5s. The stylesheet comment is not in
that backup - it is a comment, and the rule it documents never changed.
