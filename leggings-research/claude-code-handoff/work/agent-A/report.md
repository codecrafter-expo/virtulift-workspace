# Agent A - visual classification report (cache-only, 2026-10-11)

Slice: `work/agent-A/assignment.json`, 283 visual units across 34 advertiser pages.
No network calls, no API calls, no downloads, no image generation. Everything below was read off
local pixels.

## Counts

| | |
|---|---|
| Units assigned | 283 |
| Units reviewed (contact-sheet triage, all 15 sheets) | 283 |
| Leggings-eligible entries | 131 |
| Rejected | 152 |
| Reviewed at full size before committing a call | 29 |
| Distinct advertiser pages with >=1 eligible unit | 14 |
| Distinct verified product brands with >=1 eligible unit | 13 (Coptionruise and Appetiteh share one dropship creative; "22 Words Presents" is undetermined) |

Every unit appears exactly once across `entries` and `rejections` in `classifications.json`.

Evidence label on every entry is **longevity-based candidate**. `days` / `live` / `started` are the
provider's recorded run duration and status only - they do not establish spend, ROAS, purchases or
profit. Every review count, rating or customer number quoted below is a **source claim** lifted off a
competitor's pixels, not a verified fact.

## Best 05 Product-focused hero candidates, ranked

Ranked on (1) how cleanly the leggings and their fit own the frame, (2) recorded run duration,
(3) usability as a recreation reference. All of the top eight were opened at full size.

| # | Code | Brand | Days / live | Why |
|---|---|---|---|---|
| 1 | U0662 | PACT | 523 / not live | Studio fit shot, pocket detail in use, six-colour chip row, product name, one positioning line ("Your new go-to for going places"). Textbook Dohn-Ash structure translated to apparel. |
| 2 | U0670 | Ryderwear | 501 / not live | Full-length fit shot on a plain concrete wall with **zero** overlay text. Purest 05 in the slice. |
| 3 | U0847 | Zasuwa | 410 / not live | Faux-leather pair on a bright studio backdrop, brand mark + product name only; seams and panels fully readable. |
| 4 | U0844 | Zasuwa | 457 / not live | Leopard print full length on a textured grey studio wall, single caption bar. Same system as U0845/U0848 - pick one per set. |
| 5 | U0417 | Ionix Labs | 139 / not live | Close side-on crop of the seamless knit on a warm seamless backdrop, one line ("Say Goodbye to Cellulite") + IONIX wordmark. The knit structure is the hero. |
| 6 | U0646 | Muscle Nation | 1 / live | Named product, a technical flat of the garment *and* a fit shot in one clean interior frame. Best "show the actual garment" execution - but only 1 recorded day, so reserve, not evidence. |
| 7 | U0696 | Ryderwear | 292 / not live | Editorial golden-hour fit shot against a classic car, no overlay text at all. Styled-backdrop variant. |
| 8 | U0453 | Ionix Labs | 105 / not live | Three pairs on a rail in raking daylight, one positioning line, three small checkmarks in the footer. Strongest "no model" 05. |
| 9 | U0848 | Zasuwa | 248 / not live | Rear crop of the black PU pair, brand mark + one line. Near-duplicate system to U0847. |
| 10 | U0109 | Dog and Country | 591 / not live | Longest-running 05 in the slice: tight crop of the branded legging, pocket/seam/logo, no text. Low production value, niche NZ rural brand - strong on longevity, weak on polish. |

Honourable mentions, lower confidence: U0845 (second Zasuwa leopard pose), U0692 / U0708 / U0713
(Ryderwear fit shots, no overlay), U0091 + U0659 (the *same* capri creative under two dropship
advertisers - count once), U0383 / U0384 / U0401 / U0446 / U0468 (Ionix styled product stacks that
each carry a small offer line), U0427 (un-captioned UGC fabric close-up - product owns the frame but
it is a phone photo, not a hero), U0006 / U0008 (22 Words affiliate cut-outs), U0056 (Bhumi, 1 day).

Brand-diversity note: of the 26 units I classified 05, **10 are Ionix Labs and 6 are Ryderwear**.
Under the one-brand-per-set rule my slice contributes at most 9 distinct brands to the hero set:
PACT, Ryderwear, Zasuwa, Ionix Labs, Muscle Nation, Dog and Country, Bhumi Organic Cotton,
Coptionruise/Appetiteh (one creative, two storefronts), and the undetermined 22 Words advertiser.

## Best 13 Social proof candidates, ranked - plainly: only two, and they are the same brand

**I found no clean, brand-diverse 13 set in this slice.** Two units clear the Moon Magic bar, and
both are Ionix Labs, so at most **one** can enter a no-repeated-brand 15.

| # | Code | Brand | Days / live | Why it clears the bar |
|---|---|---|---|---|
| 1 | U0436 | Ionix Labs | 122 / live | A five-star row reading "4.9 Rating \| 150,000+ Reviews" is set at headline level directly beneath the hook, over a single styled product hero. An aggregate rating **with a count**, rendered as a designed device, is the trust mechanism carrying the ad. A one-line BOGO sits at the foot and does not take top billing. |
| 2 | U0463 | Ionix Labs | 1 / live | Full-width Trustpilot badge with the "Great - 4.1" score at headline level above a three-colour product shot. Genuine third-party aggregate badge, but a "60% OFF + 90-DAY GUARANTEE" bar shares the footer and the unit has only 1 recorded day. Weaker of the two. |

Both numbers are the advertiser's own on-image claims.

### 13 near-misses I deliberately demoted, and where they went

| Code | Moved to | Why it is not 13 |
|---|---|---|
| U0451 | **14 Combination** (testimonial + trust badge + guarantee) | A large "Trusted by thousands" Trustpilot block *is* prominent, but it shares the frame co-equally with a buy-back-guarantee headline and a named customer comment. Co-equal devices -> 14, per the boundary rule. |
| U0440 | **16 Product comparison** | The Trustpilot "Trusted by over 150,000+ women" strip is a header band; the body of the ad is an illustrated comparison of the old routine (roller, pills, cream) against the leggings. |
| U0397 | **01 Features / benefits** | "BACKED BY 75,000+ WOMEN" is one bold line; four icon-and-label benefit rows are the structure of the ad. |
| U0398 | **21 Founder story** | "I accidentally made 150,000 women obsessed with these leggings" is an *attributed founder statement* ("- Sarah, Founder"), not an aggregate trust device. |
| U0383 | **05 Product-focused hero** | "That's what 75,000+ women experienced" is a sentence inside three lines of body copy; a styled six-colour stack owns the frame. |
| U0449 | **22 Viral-style UGC** | The "4.8 \| 2,847 reviews" star pill is a real aggregate rating but sits bottom-right under a mirror-selfie hook and three benefit bullets; it supports rather than leads. |
| U0413 | **28 Urgency** | "THE LEGGINGS WOMEN ARE STOCKPILING / Sold out 4 times in 2026" is a scarcity + popularity *claim sentence*, not a badge, count device or rating. |
| U0386 | **19 Special offer** | "5,000 sold this month" is a highlighter line inside a cart screenshot whose subject is the BOGO mechanic. |
| U0452, U0454 | **11 Samples / trial** | "trusted by 150,000+ women" sits inside the recruitment paragraph; the ad's job is trial recruitment ("we are looking for 500 women ... to trial"). |
| U0411, U0408, U0441, U0460, U0379, U0385 | 18 / 01 / 10 / 24 / 19 / 19 | Classic weak-footer cases - "25,000+ Verified Buyers", "Trusted by 25,000+ women", "150,000+ five-star reviews", a black Trustpilot footer strip, a bare five-star row. All tagged `weak_social_proof` or `star_row_weak`. |

## Per-brand coverage

Format codes are the 28-entry taxonomy in `references/FORMAT_GUIDE.md`.
"not found in reviewed sample" means exactly that - not that the brand has no such ad.

| Advertiser page | Eligible | Rejected | Formats actually found |
|---|---|---|---|
| Ionix Labs | 85 | 34 | 01, 03, 05, 08, 10, 11, 13, 14, 16, 18, 19, 20, 21, 22, 23, 24, 25, 27, 28 |
| Ryderwear | 13 | 33 | 05, 08, 19, 22 |
| VivaCuerpo | 10 | 0 | 01, 04, 07, 14, 19, 25 |
| Zasuwa | 5 | 0 | 05, 19 |
| 22 Words Presents (affiliate) | 5 | 0 | 05, 22 |
| Fabletics | 3 | 0 | 19 |
| Dog and Country | 2 | 2 | 05, 08 |
| Muscle Nation | 2 | 0 | 05, 07 |
| Analu Moda Feminina | 1 | 0 | 18 |
| Bhumi Organic Cotton | 1 | 0 | 05 |
| Coptionruise_H | 1 | 0 | 05 |
| DUKE the LABEL | 1 | 0 | 22 |
| Oratory06 (Appetiteh) | 1 | 0 | 05 |
| PACT | 1 | 0 | 05 |
| Jennah Organics | 0 | 35 | not found in reviewed sample (hormone supplements) |
| Tystrap | 0 | 10 | not found in reviewed sample (knee strap) |
| Sarah Reph | 0 | 9 | not found in reviewed sample (brain-health advertorial) |
| DeskBoard Buddy | 0 | 7 | not found in reviewed sample |
| Myhealthoutfit | 0 | 4 | not found in reviewed sample (graphic tees) |
| She Curve | 0 | 3 | not found in reviewed sample (underwear) |
| Dar ul Misk | 0 | 2 | not found in reviewed sample (perfume) |
| Capelle Miami, Forweardtapy, Genshin Impact, Gymwash, IrishSupply, Kawaii Pen Shop, Lumya, mishmash, Product Review Magazine, ShapellxOfficial, Stryde Recovery, The Fashion Ball, Tomavicci | 0 | 1 each | not found in reviewed sample |

### Brand-verification notes the coordinator should carry forward

- **22 Words Presents** (5 units) is a publisher affiliate page. `link_url` is
  `twentytwowords.com/wmdirect/...`; the image carries no product brand mark and the copy only calls
  the leggings a "$10 Walmart find". `brand_verified` is recorded as **undetermined** - do **not**
  count it as one of the 30 brands without a destination check.
- **Coptionruise_H** and **Oratory06** run the **same creative file** (U0091 / U0659) to
  `coptionruise.com` and `appetiteh.com`. One shared dropship asset, two storefronts - count once, and
  do not treat either as own photography.
- **Ionix Labs** runs hydrogen water bottles, safety shoes, a neck massager, a vibrating alarm band, a
  posture bra and a compression T-shirt from the **same advertiser page**. 34 of its 119 units are not
  leggings. Brand alone is never proof of a leggings ad here.
- **Dog and Country**'s provider `product_category` says "pet supplies"; U0109/U0110 are branded
  leggings with the Dog and Country logo printed on the thigh. The provider category is wrong.
- **Product Review Magazine** (`productreviewmagazine.com/compression-leggings/top-5`) and
  **The Fashion Ball** (`blog.productplusreview.com/.../capri-leggings-lp`) are affiliate funnels.
  Both were rejected on pixels (bike shorts only / text-only card), so neither contributes a brand.
- Regional duplicates counted once: Ryderwear (`www.` / `au.` / `uk.`), Fabletics (`.com` / `.co.uk`),
  VivaCuerpo (`vivacuerpofit.com` / `vivacuerpo-store.com`).

## Gaps in my slice, and the brand-specific query I would run if credits existed

**Not run. Zero credits, `FOREPLAY_API_KEY` unset. Listed for the coordinator only.**

1. **13 Social proof is effectively empty outside Ionix Labs.** Two usable units, one brand. This is
   the single biggest hole in the slice.
   - `/api/discovery/ads` - `query="leggings reviews"`, `display_format=image`,
     `running_duration_min_days=90`; then the same with `query="leggings trusted by"` and
     `query="leggings happy customers"`.
2. **Ryderwear: 46 units, zero social proof, zero reviews, 33 rejections.** The cached slice is almost
   entirely sitewide-sale creative plus shoes and sports bras; their review/UGC creative is missing.
   - `/api/brand/getAdsByBrandId` - Ryderwear `brand_id`, `display_format=image`,
     `running_duration_min_days=120`, walk the returned cursor. The cache clearly holds only a
     sale-season window.
3. **PACT, Muscle Nation, Fabletics, Bhumi, DUKE the LABEL, Analu Moda and Zasuwa have 1-5 units
   each.** Single-unit brands cannot support a format matrix.
   - `/api/brand/getAdsByBrandId` per `brand_id` for each, no query term, `limit=50`.
4. **Format 02 Benefits (Notes): no leggings example at all.** The only Notes-style creative in my
   slice (U0450) is a compression T-shirt and was rejected.
   - `/api/discovery/ads` - `query="leggings why I switched"` and `query="leggings notes"`,
     `display_format=image`.
5. **Formats 06 Product carousel, 09 PR/review, 12 Google screenshot, 15 #1 best seller,
   17 Press/magazine and 26 Product demos: not found in reviewed sample.** My slice is image-only
   (`fmt == "image"` for all 283 units), so carousels and video demos cannot appear by construction.
   - `/api/discovery/ads` - `query="leggings"`, `display_format=carousel`; separately
     `display_format=video` for 26; `query="bestselling leggings"` for 15;
     `query="leggings featured in"` for 17.
6. **Only 13 verified product brands are eligible here, and 85 of 131 eligible units come from one
   advertiser (Ionix Labs).** The 30-brand target cannot be met from this slice.
   - `/api/discovery/ads` - `query="leggings"`, `running_duration_min_days=180`, walk cursors and
     harvest new `brand_id`s rather than re-running broad text searches.
7. **U0665 (Product Review Magazine) and U0005-U0009 (22 Words) are affiliate funnels whose
   destination brand I could not establish from pixels or `link_url`.** Resolving them would add
   brands - but that needs a destination check, which is a network action I did not take.

## Confidence and limitations

- 29 of 283 units were opened at full resolution. The remaining 254 were called from 20-tile contact
  sheets, which are legible enough for leggings-vs-not and for the dominant device but **not** for
  small footer badges. Every 05 and 13 call that matters for the two priority sets was confirmed at
  full size; the Ionix long tail (formats 01 / 19 / 25 / 10) is recorded at `medium` confidence and
  should be re-checked before any of it enters a final selection.
- Ryderwear rejections lean conservative: where a sale creative's model wore ruched shorts, or a
  garment was cropped above the thigh, I rejected rather than guessed (U0675, U0676, U0682, U0690,
  U0698, U0700, U0702, U0704, U0706, U0707). Recovering those needs a second look, not a re-read of
  my file.
- U0438 / U0439 (Ionix cartoon creative) were rejected because the garment is drawn, not photographed.
  That is a judgement call - flag it if the coordinator's eligibility bar is looser.
- Zasuwa U0844/U0845 and U0847/U0848 are two near-duplicate pairs from the same shoots; treat each
  pair as one creative idea in any 15-ad set.
