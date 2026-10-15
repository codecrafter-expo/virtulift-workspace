# Welcome Email 3 — customer proof and BOGO

Status: planning and prompt package, October 15, 2026. No images generated, email built, Klaviyo template created, or flow changed in this phase. User requested the game plan and image prompts first; the next deliverable is the full mobile email before proceeding to another email.

## Article findings

Source: [Panoramata: Best Practices for Onboarding Email Sequences](https://www.panoramata.co/benchmark-marketing/best-practices-for-onboarding-email-sequences), updated May 28, 2025; article text inspected October 15, 2026. Embedded creative images were not fully inspected.

The article recommends automation, a short sequence spread over time, deliberate subject/preheader copy, relevant personalization, a compelling offer, one clear action, brand storytelling, and product education. These are planning principles, not proof of a universally optimal cadence or conversion rate.

Its SKIMS example progresses from introduction to assortment, rewards, then reviews. Frank Body puts results/social proof in its third email alongside its offer. Eight Sleep progresses from founder rationale to a customer problem and product explanation. We will borrow the role of customer proof, not competitors' discounts, claims, copy, or exact sequence numbering. The article discusses both subscribers and customers; Celeste's intended audience here is subscribers considering their first purchase. Any urgency must reflect a real deadline. No deadline is supplied, so none is planned.

## Creative decision

Email 1 introduces Celeste and BOGO. Email 2 explains UltraSculpt and helps choose colors/fit. Email 3 should answer: "What do other shoppers say, and is this a useful pair for me?"

Working headline: **In their own words.**

Subject candidates (select after quotes are finalized):
- A closer look, in their words
- What shoppers say about their leggings
- Read the reviews. Choose your two.

Preheader: **Shop Buy 1, Get 1 Free: two UltraSculpt pairs for $49.95.**

One primary action, repeated at two useful points: **CHOOSE YOUR TWO PAIRS**.

Destination: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95

Offer instruction: Buy 1, Get 1 Free. Two pairs $49.95; free shipping on this offer. Recheck the current landing terms before freezing the email. Do not add a code, expiry, extra percentage discount, gift, free-return promise, or unsupported bestseller claim.

## Mobile section plan

| Order | Content and purpose | Image treatment |
|---|---|---|
| 1 | Existing Celeste logo and slim BOGO strip | Reuse brand asset; keep offer in HTML text |
| 2 | "In their own words." Brief introduction to selected store reviews | One existing, current product-gallery photo with a different stance from Email 2; label as product photography |
| 3 | Lead review: short original quote, stored reviewer name, source-aware attribution | Matching CSV photo only if inspection supports using it as a review attachment; otherwise quote alone |
| 4 | BOGO reminder and first shopping CTA | Forest background, cream text; no competing action |
| 5 | Two more reviews covering different useful themes | Alternate photo position on desktop; stack image above quote on mobile. Keep attached images paired with their original rows |
| 6 | "A pair for today. Another for tomorrow." | One generated two-pair product still life, visually separated from testimonial cards |
| 7 | Concise fit help: size guide and how selecting two colors works | Live text; do not repeat Email 2's complete six-color catalog |
| 8 | Closing BOGO statement and repeated shopping CTA | Two pairs $49.95; offer-qualified free shipping |
| 9 | Contact, returns-policy link, legal address and preference/unsubscribe links | Reuse established footer |

The exact section lengths follow the source material. Three concise reviews are the target, not a reason to pad weak evidence. No carousel, autoplay, tiny screenshot text, or giant montage on mobile. Aim for a readable 375px preview with 16px body copy, 22–24px side padding, 48px+ tap targets, and deliberate breathing room. Forest #0F3F1C, cream #F5F5F2, restrained sage #7FAE7D. Use the established Oswald/Jost stack with safe fallbacks. Keep quotes, names, offer and buttons as live text so image blocking does not remove the message.

## Review and photo source decisions

User explicitly instructed "please use the csv" after the source limitations were explained. Use the CSV as the supplied review source, preserve original wording, and retain row IDs internally. This instruction authorizes source selection; it does not independently authenticate imported records.

Inspected files: `celeste-ad-workflow/sources/reviews-batch-1.csv` and `reviews-batch-2.csv`. There are 4,000 rows total. Batch 2 contains 172 rows with 172 distinct image URLs. The rows use `csv_import`, a legacy product handle, and blank product IDs. Do not add verified-buyer badges, aggregate scores, customer counts, or a claim that every record concerns this exact UltraSculpt SKU.

Initial candidates and image checks are in `review-candidates.json`. Three attached images were inspected:
- rvw_b2_00047: image is studio/model photography in orange; row says Black. Reject as a named customer's photo.
- rvw_b2_00099: image is a studio pocket close-up in blue; row says Charcoal. Reject as a named customer's photo.
- rvw_b2_00274: small 188x250 brown-legging photograph, visually consistent with row's Mocha description. Candidate attachment only; image does not establish identity or exact SKU. Do not enlarge into a hero or synthesize detail.

Continue reviewing the remaining image-bearing rows before the mobile build. Prefer naturally usable photos with visible product relevance, no visible retailer marks from another brand, and adequate resolution. Keep quotations that describe subjective comfort, pocket utility, or everyday use. Exclude references to fleece, scrunch construction, medical effects, or absolute performance guarantees unsupported by this product. Do not silently correct damaged text inside a quotation: choose clean text or mark an excerpt with an ellipsis without changing meaning.

Use an editorial label such as **Selected reviews from our store**. Product imagery must be clearly separate from review attachments; do not attach a catalog model's face to a reviewer's name. No AI-generated customer, customer selfie, star rating, testimonial screenshot, or before/after result. If no suitable attachments remain after inspection, surface that concrete limitation and use quote cards with separately labeled product photography; do not claim the real-customer-photo requirement is fulfilled.

## Execution after this prompt-first phase

1. Complete the CSV quote/photo shortlist and preserve exact row-to-photo mapping.
2. Inspect product references; generate only asset G01 in IMAGE-PROMPTS.md. Reject any garment/color drift; retain source gallery composition if generation fails fidelity.
3. Assemble the complete responsive HTML and plain-text email, version the copy/asset manifest, and save a standalone Klaviyo draft. No flow activation or send.
4. Check every image and link, mobile wrapping, footer, accessible alt text, source attributions, and offer consistency. Confirm no horizontal scroll at 375px and 390px; inspect desktop as a secondary check.
5. Present the full scrollable mobile preview, including every section and footer, and stay on Welcome Email 3 for user review. Clearly distinguish browser/Klaviyo rendering from actual inbox-client testing.

The generated asset is a design supplement. The review content and customer-photo requirement are fulfilled only by the supplied evidence, not by image generation.
