# Celeste — PDP hero / card primary image cleanup (2026-10-05)

## Goal
No writing on the primary image of the two linked products and every product in the
PDP cross-sell tabs ("More To Love" / "Buy 2, Get 1 Free" / "Similar Styles").
Both linked products' **Black** variants must use the same hero as
product 7925808660531 / variant 44761064308787.

## What drives the image (verified, not assumed)
- **PDP gallery** renders *all* product media in order and filters by `data-media-alt` = colour.
  The first media with that colour's alt is the colour's hero.
- **Cross-sell card** renders the **default variant's image**, NOT `product.featured_image`.
  Fixing media order alone did not change the cards — the variant image had to be set too.

## Scope
24 products: 22 across the three tabs (deduped) + the 2 linked products.
5 already had a clean primary image and were left untouched.

## Changes
1. **17 products** — moved an existing clean, same-colour shot to media position 1
   (`productReorderMedia`), and pointed all 5 variants of the default colour at it
   (`productVariantsBulkUpdate { mediaId }`).
2. **7990595289139** (ultrasculpt-everyday-legging-b2g1f-49-95) and
   **7988997128243** (lamour-...-scrunch-...-leggings) — uploaded the reference hero
   (`ChatGPT_Image_Sep_6_2026_09_59_46_AM.png`) as new media, alt `Black`, moved to position 1,
   assigned to all 10 Black variants each. These products previously had **no** variant image
   on any Black variant (every other colour had one).
3. **3 secondary swatches** that still carried text — Sculpt Lift Pocket / Mood Indigo,
   Sculpt Scrunch Bootcut / Black, Sculpt Pedal Pusher / Black.

No theme file was touched. Live theme 146022301747 was not written to.

## Round 2 — Shop The Look grid (the second "More To Love", 20 products)
Resolved the 20 handles: **15 were the same products already fixed in round 1**. Of the
5 new ones, 2 were already clean (Riviera Halter Mini Dress 7847331528755, Ribbed
Boat-Neck Maxi Dress 7847370031155) and 3 were changed, same method as round 1:

| product | id | was | now |
|---|---|---|---|
| Denim-Print Terry Jogger | 7847317143603 | front shot w/ fabric-swatch inset | media[2], clean front, no inset |
| Cloud Backless Active Dress | 7847350632499 | "Cloud-Like Softness" / "Removable Built-In Bra Pads" | media[6], clean front full body |
| Baggy Wide-Leg Yoga Pant | 7847392903219 | "Flat Tummy Effect" / "Wrinkle-Resistant Finish" | media[2], clean full body |

The jogger is a judgment call: its old primary had **no writing**, only a plain fabric-swatch
inset in the corner. Changed it to satisfy "only show the hero product shot". Revert via
`ROLLBACK_stl.json` if you want the swatch back.

STL cards carry **no colour swatches** (verified: 0 on the page), so there is no secondary
image surface to sweep in that section.

## Known leftovers
- **Sculpt Capri Legging (7847407976499)** — its Black group has no clean full-length shot
  in all 40 media, so the primary is a clean but tight hip/back crop. Swap to a different
  colour's full-body shot if you prefer.
- The separate "Shop The Look" grid lower on the PDP (also titled "More To Love", 20 other
  products) was NOT in scope.

## Rollback
- `ROLLBACK_media_order.json` — full media order (every media GID, in order) for all 24 products, pre-change.
- `ROLLBACK_variant_images.json` — previous image URL per default-colour variant.
- `ROLLBACK_swatch3.json` — the 3 secondary swatch changes.
- To undo #2, delete media 29165325811763 (prod 7990595289139) and 29165326073907 (prod 7988997128243).
