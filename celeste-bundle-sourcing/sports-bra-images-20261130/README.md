# The sports bra lines were blank at checkout: the product had no images at all

Reported with a checkout screenshot - three `UltraSculpt™ Sports Bra` lines
drawing an empty grey placeholder while the two legging lines below them showed
real photos.

## Cause

The pack card adds three lines of product **8085767815219**
(`/products/ultrasculpt-sports-bra-single`, UNLISTED), and that product had:

```
media                      0
featuredMedia              none
variants                  48  (12 colours x 4 sizes)
variants with an image     0
```

Shopify draws a cart or checkout line from the **variant's** image first and the
product's featured image second. With neither, there is nothing to draw, so it
falls back to the placeholder. Nothing was wrong with the bag, the theme or the
pack card.

Worth not confusing the two bra products: the **3-pack** `8065744306227` has 13
photos and all 30 of its variants are wired, which is why only the single looked
broken.

## What was done

Twelve images, one per colour, each a single bra cut out of the matching 3-pack
photo. Those photos are flat lays of three bras on white, so a crop is a genuine
photograph of that colourway rather than a stand-in.

| step | tool |
|---|---|
| pull the 13 pack photos | `tools/fetch.py` |
| cut each into its three garments | `tools/crop.py` |
| one crop per colour + contact sheet | `tools/pick.py` |
| upload and wire every variant | `tools/upload_bra_media.py` |

Each crop is masked to its own garment, padded, and centred on a 1200x1500 white
canvas so the set matches the rest of the catalogue. Black is uploaded first, so
it becomes the featured image - it is the colour the pack card defaults to.

**Provenance:** these are the supplier's Amazon listing images, already live on
the 3-pack product. They are not Celeste photography, and nothing here makes them
so - see the colour mapping below for exactly which source each one came from.

## How each colour was identified

Not from filenames. Each pack photo's `alt` names the three colours it contains,
and the mean colour of each cut-out garment separates them unambiguously; every
assignment is corroborated by at least one photo's alt, most by two. `Grey` vs
`Light Grey` and `Blue` / `Dark Blue` / `Colony Blue` are the pairs worth
double-checking, and they are 60 RGB points apart.

| colour | mean RGB | cut from | that photo's alt |
|---|---|---|---|
| Black | 36,36,38 | 81jNj7MbzPL | Black+black+black |
| Blue | 55,93,130 | 71ctU_ialXL | Black+white+blue |
| Green | 65,196,173 | 71jFRZvuLNL | Black+white+green |
| Grey | 67,69,77 | 719LM9O8jiL | Black+white+grey |
| Colony Blue | 95,115,154 | 81aSOTK-n7L | Black+grey+colony Blue |
| Dark Blue | 38,77,103 | 81QE071MA-L | Black+grey+dark Blue |
| Plum Red | 109,50,62 | 81zf8CIyvmL | Black+grey+plum Red |
| Quetzal Green | 21,86,85 | 81IhqPeb7wL | Black+grey+quetzal Green |
| Light Grey | 178,180,179 | 81_0TDTB7lL | Light Grey+brown+colony Blue |
| Brown | 74,48,34 | 810uL2PXcNL | Black+light Grey+brown |
| White | 229,229,229 | 719LM9O8jiL | Black+white+grey |
| Red | 194,15,18 | 81NQ8Esd_mL | Red+grey+quetzal Green |

`contact-sheet.jpg` is all twelve side by side; it was looked at, not assumed,
and it caught two defects that a detector would have passed:

- a padded box reaches into the garment above, which left a dark streak along the
  top edge of four colours - fixed by masking each crop to its own blob;
- masking then **ate chunks out of White**, because a white garment cannot be
  separated from a white backdrop by brightness - that one colour keeps the
  unmasked pixels with the top 3.5% trimmed instead.

## Verified

- `tools/verify_variant_images.py` - all **48/48** variants point at the media
  whose alt is their own colour, one image per colour, all 12 media READY,
  featured image `Black`.
- `tools/verify_media_served.py` / `media-served.json` - all 12 URLs answer **HTTP 200**
  with `image/jpeg` at 1200x1500.

**Not verified: the rendered bag or checkout.** `tools/verify_bra_images.py` is written
and ready, but the storefront's bot gate began answering `/cart.js` with
Cloudflare's challenge on both origins while it ran, so no cart could be built at
all (`bra-cart-*.json` records the attempts). The bot label does not come off to
get a greener result. What is proven is the data those pages read - every variant
now has its own image where before it had none.

## Where the files are

`images/` and `contact-sheet.jpg` are on disk but **not in git**: the repo ignores
`**/*.jpg` (.gitignore line 110) and that rule is not worth weakening for a set
that already lives on Shopify's CDN. `bra-media-after.json` and
`media-served.json` carry every media id and URL, and `tools/fetch.py` +
`tools/crop.py` + `tools/pick.py` rebuild the twelve crops from the pack photos
byte for byte if they are ever needed again.

## Rollback

Delete the twelve media from product 8085767815219; the variant links go with
them. `bra-media-after.json` lists each media id and url.
