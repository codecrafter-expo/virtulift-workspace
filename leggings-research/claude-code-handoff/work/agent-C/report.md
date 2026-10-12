# Agent C - visual classification report (cache-only run, 2026-10-11)

All work offline. No API call, no network request, no download, no image generation or editing.
Only `work/agent-C/classifications.json` and this file were written.

## Counts

| Metric | Count |
|---|---|
| Units assigned | 283 |
| Units reviewed (triaged on contact sheets) | 283 |
| Leggings-eligible (entries) | 137 |
| Rejected | 146 |
| Re-opened and judged at full size | 28 |
| Distinct brands in assignment | 33 |
| Distinct brands with at least one eligible unit | 19 |

Every unit appears exactly once across `entries` and `rejections` (verified programmatically).
`headline`, `primary`, `cta`, `link_url`, `id`, `ad_id`, `sha256`, `days`, `live`, `started` were
copied field-for-field from `assignment.json` by script - zero retyping, zero paraphrase. All manual
OCR is in `visible_text_ocr` only and is labelled either `manual OCR (full-size)` or
`manual OCR (contact-sheet tile)`.

Evidence label on every entry is **longevity-based candidate**. `days`/`live` are the provider's
recorded run duration and status; they do not establish spend, ROAS, purchases or profit. Every review
count, star rating, customer total or "bestseller" wording inside a competitor creative is recorded as
a **source claim**, never as verified fact.

### Eligibility rule I applied (stated so it can be audited)

Leggings-eligible = identifiable leggings / athletic tights / compression tights visible **in the
pixels**, AND the leggings are the advertised garment or a prominently worn one. I rejected creatives
where a top, bra, bike short, jacket, bag or accessory is the product and leggings are only a styling
base, and creatives where leggings appear only in the copy. Bike shorts were rejected throughout, per
the brief - that alone removed roughly twenty LSKD units. Review/rating/sales claims that exist only in
the `headline`/`primary` fields were never accepted as format-13 evidence.

---

## Best 05 Product-focused hero candidates - ranked

73 units classified 05; these are the defensible top of that list.

| # | Code | Brand | Days / live | Why |
|---|---|---|---|---|
| 1 | U0534 | LSKD | 467d, LIVE | Pink seamless sweep, black legging fills the frame, one small curved line ("Comfort won't change you. Effort will."). No offer, no proof device, no callouts. The closest thing in my slice to the Dohn Ash pedestal hero. |
| 2 | U0230 | FIERCEPULSE | 450d | Flat pink studio, cherry-blossom legging edge to edge, one short pill line. Textbook minimal-text product hero. |
| 3 | U0554 | LSKD | 437d, LIVE | Full-length navy legging in profile against a dark gym rack, zero overlay text. Fit and fabric are the whole message. |
| 4 | U0292 | FIGS | 437d | White seamless studio, olive ScrubLegging full height, logo lockup plus one short line. Clean, premium, instantly readable. (U0293 is the same treatment in black, 435d.) |
| 5 | U0623 | LSKD | 60d, LIVE | Folded burgundy legging on a lavender sweep, no text at all - the most deliberately styled flat-lay hero in the slice. Short recorded run; treat as newer reserve. |
| 6 | U0259 | FIERCEPULSE | 410d | Warm sweep, tight crop on the black/gold legging, one positioning line, five print swatches at the foot. |
| 7 | U0571 | LSKD | 369d | Three body types in the same black legging, waist down, on a wooden floor. No text. Strong fit-inclusivity hero. |
| 8 | U0235 | FIERCEPULSE | 441d | Saturated pink studio, posed model, splatter-print legging fills frame, no overlay text at all. |
| 9 | U0238 | FIERCEPULSE | 439d | Front and back of one red heart-panel legging on white. Pure product. |
| 10 | U0611 | LSKD | 148d | Three women in the same black flare legging on plain concrete, no text. |
| 11 | U0638 | Mooslover | 302d | White studio split (cutout plus worn), brand lockup and a single "TUMMY CONTROL" label - one label, not a benefit cluster. |
| 12 | U0055 | Berlook | 247d | Coastal backdrop, black high-waist legging and matching bra, brand lockup plus one line and SHOP NOW. The free-shipping offer lives only in the copy field. |
| 13 | U0738 | Sweat Shaper | 444d, LIVE | Deliberately styled fire/water graphic backdrop with the legging cutout on the right and one short couplet. No discount. |
| 14 | U0236 | FIERCEPULSE | 441d | Tight crop, black/gold marble legging, dark gym floor, brand mark only. |
| 15 | U0300 | FunAvocado It | 456d | Three angles of one mesh-panel legging on white, zero overlay text (brand provenance caveat below). |
| 16 | U0003 | 22 Things You Need To Own | 62d, LIVE | Black backdrop, legging fills the right two-thirds, one bold line plus CTA chip (affiliate-page caveat below). |
| 17 | U0733 | STRONGER | 433d | Extreme crop on the panelling under a two-word "POWER PIECES" line. |
| 18 | U0776 | Sweaty Betty | 1d, LIVE | Styled urban set, cobalt legging full height, brand wordmark plus a thin "Voted most popular" side caption. Only 1 recorded day - newer reserve, and see the demotion note below. |

Brand spread in the top 18: LSKD, FIERCEPULSE, FIGS, Mooslover, Berlook, Sweat Shaper, FunAvocado It,
22 Things/Amazon, STRONGER, Sweaty Betty - **10 distinct advertiser pages, 9 nameable product brands.**
FIERCEPULSE and LSKD dominate by volume, so the coordinator will need to cap them to keep the
one-brand-per-set rule in the final 15.

---

## Best 13 Social proof candidates - ranked

**I found exactly one strict format-13 match in 283 units. Please read that as the real result, not as
a short list that can be padded.**

| # | Code | Brand | Days / live | Why |
|---|---|---|---|---|
| 1 | U0559 | LSKD | 426d, LIVE | "Fusion Leggings." above "13,000+ 5 STARS" set in the largest type across the middle of the frame, over a full-length black legging in a gym. An aggregate review-volume signal carried prominently in the image, with no individual quote, no publication and no discount competing. This is the Moon Magic bar, met. The 13,000+ figure is LSKD's own on-image source claim. |

There is no number 2. Everything else in my slice that smelled like social proof is a weaker device,
and I moved each one somewhere honest.

### Near-miss 13s I deliberately demoted

| Code | Brand | Moved to | Why it is not 13 |
|---|---|---|---|
| U0079 | Cellumove | **rejected** | Strongest 13 *composition* I saw after U0559 - a full-width "LOVED BY 25,000 USERS" banner. But the only product in frame is a sealed CELLUMOVE poly bag of folded fabric; leggings are not visually identifiable, so it fails the leggings test. It also carries a named 5-star quote (Floryn J.) and a BUY 1 = GET 1 FREE heart, which would have pushed it toward 14 anyway. Keep as a layout reference, not as a leggings reference. |
| U0776 | Sweaty Betty | 05 | "Voted most popular" is a thin sideways caption in the right margin, not a prominent trust block. |
| U0066, U0068, U0072, U0077, U0081 | Cellumove | 07 / 19 / 01 / 25 / rejected | All carry the same small footer badge row "Trusted by 25k customers / Fast Delivery / Secure Payment". Confirmed at full size on U0066 and U0081: incidental footer furniture. Tagged `weak_social_proof`. |
| U0087 | Cellumove | 16 Product comparison | A 4.5-star "Loved by customers" block is one cell inside an explicit two-column comparison against vein creams, under a 50% OFF chip. The comparison is the layout. |
| U0233, U0267, U0263 | FIERCEPULSE | 10 Review/testimonial | Single named-customer quotes with a star row (Susan B., Amanda M.) and one ironic one-star gag. One person's experience is a testimonial, not an aggregate. |
| U0735 | STRONGER | 15 #1 best seller | "ETNA LEGGINGS - The iconic bestseller". A ranking claim, which the lesson keeps as its own format. |
| U0639 | Mooslover | 15 | A script "Best Sellers" label over the fit shots. |
| U0758 | Sweaty Betty | 15 | "THE POWER LEGGING / OUR #1 BUM-SCULPTING STYLE"; the 20% code is small at the foot. |
| U0070, U0075, U0083 | Cellumove | 01 | "BEST SELLING ANTI-CELLULITE LEGGINGS" / "#1 ANTI-CELLULITE LEGGINGS" straps, but the layout is a benefit-callout cluster. |
| U0747, U0751 | Sweaty Betty | 19 | "bestselling" is a subhead under a dominant percentage-off line. |
| U0224, U0243, U0251, U0259, U0286 | FIERCEPULSE | 05 / 01 | **This is the important negative finding.** FIERCEPULSE's headline and primary fields are full of aggregate proof - phrases on the order of "2200+ 5-star reviews", "Over 100,000 Leggings Sold!!" and "2500+ 5-star Reviews" (the byte-exact strings, decorative Unicode and all, are in classifications.json). I opened U0224, U0243 and U0251 at full size: none of those numbers appear anywhere on the pixels. The brand puts its social proof in the ad copy, not in the creative. FIERCEPULSE is therefore not a source of format 13 in this cache, despite looking like one in the metadata. |
| U0531 | Loony Legs | 19 | Copy says "2,890 reviews"; the image is an apology / spin-the-wheel offer with a flat-lay. Not on pixels. |
| U0728 | Slimove | 28 Urgency | Copy says "over 2,500 five-star reviews"; the image is "Limited Stock! / OFFER ENDS SOON!". Not on pixels. |
| U0590 | LSKD | rejected | Copy says "6,000+ Five-Star Reviews" - but the product is a t-shirt, so it is out on eligibility regardless. |
| U0635 | Merino Country | 17 Press/magazine | "AS SEEN ON I'M A CELEBRITY GET ME OUT OF HERE" is a single media placement badge, not collective adoption. Low confidence even as 17 - it is a TV logo, not a masthead. |

---

## Brand verification - the Cellumove cluster and other publisher/affiliate pages

Checked per ad from `link_url` plus on-image branding:

- **Cellumove (23 units, U0066-U0088)** - **confirmed Cellumove, not an affiliate relabel.** Every unit
  links to `cellumove.com` or `cellumove-us.com` (a regional duplicate of one brand, counted once) and
  carries the CELLUMOVE wordmark on the creative itself. The advertiser page name matches the product
  brand, so there is no publisher indirection in this slice - the "... Insider" / "Women's Health
  Insider" pattern named in CLAUDE.md does not appear here. One oddity to record: **U0087's on-image
  logo is misspelled "CELLLUMOVE" (three Ls)** while the body copy says "CelluMove"; same brand, sloppy
  asset. Also flag for the coordinator: this cluster advertises medical-sounding outcomes (lipedema,
  varicose veins, "87% of women", "burn 3x more calories", "instantly remove 2 inches"). Those are the
  advertiser's claims and must not be carried into any Celeste work.
- **22 Things You Need To Own (4 units)** - a publisher/affiliate page, **not a product brand**.
  `link_url` is `twentytwowords.com/product/B07HQPKDZB/`, an Amazon ASIN landing page, and the creatives
  carry no logo of any kind. Recorded as "Unidentified Amazon third-party leggings (ASIN B07HQPKDZB)".
  The coordinator should **not** count this toward the 30-brand target.
- **FunAvocado It (1 unit)** - `fun-avocado.it/articolo/legmrez`, an Italian dropship storefront; the
  copy names the product "ELITEFIT leggings sportivi" but there is no on-image branding, so the
  manufacturer brand is not independently verifiable. Recorded with that caveat.
- **LITB Her Lifestyle (2 units)** - `lightinthebox.com`; the page is LightInTheBox's own lifestyle
  handle, so these are **LightInTheBox**, not a separate brand.
- **OYSHO (1 unit)** - links to a generic `fb.com` destination, but the OYSHO wordmark is set across the
  creative and the copy names the Comfortlux range. Confirmed OYSHO.
- **Merino Country (1 unit)** - links to `facebook.com` rather than a store; brand taken from the
  headline field plus the creative's product range. Weakest provenance in my slice.
- **Don Bivens PLLC (1 unit)** - a law firm soliciting claimants over lululemon Align leggings. Not a
  leggings advertiser; rejected.

---

## Per-brand coverage

Format codes are those I actually found in this sample. "not found in reviewed sample" never means the
brand does not run that format.

| Brand | Units reviewed | Eligible | Formats actually found |
|---|---|---|---|
| 22 Things You Need To Own | 4 | 2 | 05 |
| Berlook | 1 | 1 | 05 |
| Buyistry | 1 | 0 | not found in reviewed sample (boho tops) |
| Cellumove | 23 | 20 | 01, 05, 07, 08, 14, 16, 19, 25 |
| Cole-TAC | 1 | 0 | not found in reviewed sample (tripod cover) |
| De Menswear | 5 | 0 | not found in reviewed sample (men's tees) |
| Don Bivens PLLC | 1 | 0 | not found in reviewed sample (legal services) |
| FIERCEPULSE | 68 | 68 | 01, 05, 08, 10, 19, 22 |
| FIGS | 4 | 4 | 05 |
| Forme | 1 | 1 | 18 |
| FunAvocado It | 1 | 1 | 05 |
| GORNATION | 1 | 0 | not found in reviewed sample (men's apparel drop) |
| Incrediwear | 1 | 1 | 01 |
| Johnston Designs | 1 | 0 | not found in reviewed sample (affiliate outfit flat-lay) |
| L'ATELIERO | 7 | 0 | not found in reviewed sample (fragrance) |
| LITB Her Lifestyle (LightInTheBox) | 2 | 2 | 05 |
| LSKD | 93 | 7 | 05, 13, 18 |
| Loony Legs | 1 | 1 | 19 |
| Luveon | 3 | 2 | 14, 19 |
| Merino Country | 1 | 1 | 17 |
| Mooslover | 8 | 8 | 01, 05, 15 |
| Needream | 1 | 0 | not found in reviewed sample (boho tops) |
| OYSHO | 1 | 1 | 08 |
| Petalura | 1 | 0 | not found in reviewed sample (tunic top) |
| REMARKABLE | 1 | 0 | not found in reviewed sample (e-paper tablet) |
| STRONGER | 4 | 4 | 05, 08, 15 |
| Slimove | 1 | 1 | 28 |
| Sparkle In Pink | 3 | 0 | not found in reviewed sample (boots, kidswear) |
| Sweat Shaper | 1 | 1 | 05 |
| Sweaty Betty | 38 | 11 | 05, 07, 08, 15, 19 |
| The Sanctuary Effect | 2 | 0 | not found in reviewed sample (fragrance) |
| Til Valhalla Project | 1 | 0 | not found in reviewed sample (cause t-shirt) |
| Zoomlite | 1 | 0 | not found in reviewed sample (travel wallet) |

Format totals across my 137 entries: 05 x73, 01 x18, 19 x18, 08 x5, 14 x4, 07 x3, 10 x3, 15 x3,
22 x3, 18 x2, **13 x1**, 16 x1, 17 x1, 25 x1, 28 x1.

---

## Gaps - and the brand-specific query I would run **if** credits existed (not run)

Format 13 is the binding constraint: one strict match out of 283 units. The slice also has almost no
02, 03, 04, 06, 09, 11, 12, 20, 21, 23, 24, 26, 27.

1. **Format 13, LSKD.** U0559 proves LSKD builds on-image review counts. Only one such unit is cached
   out of 93. -> `getAdsByBrandId` for the LSKD brand_id, `running_duration_min_days=90`, then filter
   locally for creatives whose overlay carries a number plus "STARS"/"REVIEWS". Likely siblings: other
   style names in the same "N,000+ 5 STARS" template.
2. **Format 13, Sweaty Betty.** 38 units, all offer-led or app-led; the brand's "5* rated Power
   Leggings" line sits in copy (U0758). -> brand_id query for Sweaty Betty with `query="reviews"` and
   `query="rated"`, min 60 days.
3. **Format 13, Cellumove.** The brand clearly owns the device ("LOVED BY 25,000 USERS", "Trusted by
   25k customers") but the one strong execution hides the product in a poly bag. -> brand_id query for
   Cellumove with `query="loved by"` and `query="customers"` to find a version of the same banner over
   a *worn* legging.
4. **Format 13, generic discovery.** -> discovery `query="leggings reviews"`,
   `query="leggings trusted by"`, `query="leggings 5 star"`, `display_format=image`,
   `running_duration_min_days=90` - but broad multiword discovery queries previously returned the same
   results, so brand-scoped is the better spend.
5. **Format 02 Benefits-Notes:** zero matches in 283 units. No iPhone Notes-style leggings creative at
   all in this slice. (Deferred per CLAUDE.md; recording the zero.)
6. **Format 09 PR/review and 17 Press/magazine:** only U0635 (Merino Country, a TV-show badge, low
   confidence). No publication masthead anywhere. -> brand-scoped queries on Sweaty Betty, FIGS and LSKD
   with `query="featured in"` and `query="as seen in"`.
7. **Format 06 Product carousel:** every one of my 283 units has `fmt: "image"`. I have no carousel in
   my slice at all, so I cannot evidence 06 - the single-image colourway line-ups I tagged 05 must not
   be rolled into 06. -> re-query the three big brands with `display_format=carousel`.
8. **Formats 11, 12, 20, 21, 24, 27:** no matches. 20 Gift is closest via U0593 (LSKD Mother's Day
   bundle) but that reads as 18 Bundles.
9. **FIGS has only 4 cached units, all the same ScrubLegging launch.** It is a strong, visually clean
   05 source and a good brand-diversity pick. -> brand_id query for FIGS, min 60 days, to see whether
   anything beyond the launch set exists.
10. **Single-unit brands** (Berlook, Forme, Incrediwear, Loony Legs, Merino Country, OYSHO, Slimove,
    Sweat Shaper, FunAvocado It, GORNATION, Needream, Petalura). Each contributes at most one
    reference, which is thin for a 30-brand library. -> one `getAdsByBrandId` call per brand that
    survived eligibility (Berlook, Forme, Incrediwear, Loony Legs, Slimove, Sweat Shaper, OYSHO),
    `running_duration_min_days=60`, small limit.
11. **Brand-count caution.** Of my 33 advertiser pages only 19 produced any leggings creative, and two
    of those (22 Things, LightInTheBox) are publisher or marketplace pages rather than leggings brands.
    My slice contributes roughly **17 genuine leggings brands**, not 33.

## Other notes for the coordinator

- **Duplicate risk:** `dup_group` is `null` on every unit in my slice and `dup_ids` holds a single id
  for all 283, so I could not do SHA-level grouping beyond what you already did. Visually, several
  near-duplicate pairs exist and should be grouped before any 15-ad set is built:
  U0001/U0004 (identical AI illustration), U0070/U0075 (same layout, different model),
  U0225/U0237/U0240 (same football-lace print), U0227/U0239/U0264 (same four-icon feature template),
  U0249/U0256 (same three-claim side panel), U0260/U0262 (same heart line-up),
  U0276/U0277/U0280/U0282 (same "Unlock 20% back" template), U0529/U0530, U0532/U0533,
  U0742/U0743/U0747 (same Sweaty Betty sale card), U0763/U0767/U0775 (same typographic card),
  U0292/U0293 and U0294/U0295 (colour variants of the FIGS launch).
- **Low-confidence calls I would want a second reviewer on:** U0635 (Merino Country - both the leggings
  eligibility and the 17 label), U0228/U0253/U0268/U0529/U0530/U0624 (single-image collages - I filed
  the first five as 05 with a `grid_collage` tag and rejected U0624), U0734 (STRONGER set flat-lay),
  U0770 and U0756 (Sweaty Betty, where the promoted item is the brand app).
- **Claims hygiene:** nothing in my slice is described as proven, profitable or winning. The longest
  recorded runs in my eligible set are U0224 (483d), U0534 (467d, live), U0300 (456d), U0738 (444d,
  live) and U0559 (426d, live) - recorded duration only.
