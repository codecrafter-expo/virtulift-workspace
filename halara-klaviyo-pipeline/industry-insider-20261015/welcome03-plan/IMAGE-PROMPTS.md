# Welcome Email 3 — image prompts and asset briefs

Prompt-first package. Nothing has been generated. One new generated asset is planned; the remaining imagery comes from existing product photography and user-authorized CSV attachments. This keeps the email focused on customer evidence and avoids unnecessary decorative images.

## Shared direction

Premium, calm Celeste L'Amour apparel editorial. Cream #F5F5F2, forest #0F3F1C, restrained sage #7FAE7D. Photography should preserve garment construction and color. All customer quotes, ratings, names, headings, offer details and buttons are live email text, never generated inside an image. No SKIMS/Vuori logos or copied layouts.

## G01 — two-pair BOGO product still life

Placement: after the review cards, above the closing shopping block. This is branded product artwork, not a customer photo. Target master 1600x1600, square; serve an optimized roughly 750–1000px version for a 375px mobile slot. Keep both garments fully legible at mobile size.

**Production prompt**

> Use case: product-mockup. Create a photorealistic premium apparel still life for Celeste L'Amour's Welcome Email 3. Use the supplied UltraSculpt gallery photos as the exact garment and color references: Image 1 is Carbon construction/color reference, Image 2 is Hot Fudge construction/color reference, Image 3 shows the waistband, and Image 4 shows the pocket. These are product references only; do not reproduce the people or imply a customer endorsement.
>
> Scene: a clean warm-cream matte studio surface, close to #F5F5F2, photographed directly from above with soft daylight and gentle grounded shadows. Show exactly two separate pairs of the same UltraSculpt leggings: one Carbon and one Hot Fudge. Arrange them in a relaxed, balanced diagonal composition with a small clear gap. One pair may be folded once at the knee; keep both waistbands and at least one side-pocket opening visible. The arrangement should feel tactile and carefully styled, with realistic knit texture and natural folds. Leave generous clean breathing room around the garments. Avoid piles or overlap that makes the two-pair quantity ambiguous.
>
> Preserve the reference colors, high-rise waistband proportions, pocket shape and placement, seam paths, smooth matte fabric, and hem construction. Do not add fleece lining, scrunch seams, drawstrings, zippers, mesh, logos, tags, packaging, accessories, or unsupported garment features. Do not exaggerate compression or change garment proportions. Show no people, faces, hands, bodies, customer selfies, ratings, review cards, certificates, lettering, numbers, price tags, or watermarks. Do not render marketing copy. Square composition, crisp high-resolution detail, believable textile scale, polished apparel campaign photography.

Reference selection comes from `../welcome02-review/image-selection.json`:
- Image 1: Carbon, index 5, `celeste-gallery-mobile-carbon-photo-03-20261014.png`.
- Image 2: Hot Fudge, index 5, `celeste-gallery-mobile-hot-fudge-photo-03-20261014.png`.
- Image 3: Hot Fudge, index 7, `celeste-gallery-mobile-hot-fudge-photo-05-20261014.png`.
- Image 4: Hot Fudge, index 8, `celeste-gallery-mobile-hot-fudge-photo-06-20261014.png`.

Inspect all references before generation. Use their exact recorded URLs/local files, not guessed filenames. A reconstructed flat lay can introduce errors; compare output closely to those references. If seams or construction cannot be preserved, use the original product photos in a two-panel HTML composition instead. Proposed alt text after validation: **Two UltraSculpt leggings in Carbon and Hot Fudge, arranged on a cream background.**

**Targeted repair prompt, only if needed**

> Change only the mismatched [specific garment feature] to match reference Image [number]. Preserve the two garments, their colors and scale, the arrangement, backdrop, lighting, and empty space. Add no text, logos, props, people, or new garment details.

## R01–R03 — customer-review attachments, not generation prompts

Use each selected CSV row's original `image_1_url` only with that row's review. Preserve the original person, body, garment, pose, background and visible context. Use standard email crop/contain settings only. Do not regenerate a face, smooth a body, recolor leggings, change the pose, simulate an improvement, or invent a higher-resolution customer image. Never substitute a different reviewer's photo. An unattributed catalog image is not a portrait of the named reviewer.

Target placement: single image above its quote on mobile. Keep small originals small, using an inset presentation if needed. Choose another eligible source when resolution or relevance is poor. Quote, source attribution and name remain live HTML below the image. Alt text describes only what is visible; do not infer identity, size, ethnicity or health.

## P01 — hero product photograph, no generation needed

Choose an existing, inspected UltraSculpt image with a full-body or three-quarter stance not repeated from Email 2's Hot Fudge hero. Preserve the current product and color. Label the image as product photography, separate from testimonial attribution. Do not use a CSV studio photo in an unavailable orange/blue shade to advertise the current assortment. The headline and introductory text sit outside the image, maintaining legibility on mobile.

## R04 — review-card composition brief, HTML rather than a generated image

Cream canvas, forest heading, restrained rules and generous spacing. One clearly readable quote per card. Keep original spelling and punctuation; show the stored reviewer name without adding identity details. If stars are used, they must match the selected row; no aggregate rating. Source-aware label: **Selected reviews from our store**. Avoid chat bubbles, social-platform UI, fake purchase receipts, or badges that imply independent verification.

## Asset acceptance

- G01 is clearly product artwork and appears outside customer-review cards.
- R01–R03 retain exact CSV row/photo association and pass relevance/resolution checks.
- Every displayed color belongs to the current offer, or the image is excluded.
- No generated text or invented testimonial content.
- Mobile crops retain the important garment detail; no awkward head/limb cropping.
- Email remains understandable with all images blocked.
- Prefer optimized JPEG/PNG with descriptive alt text; avoid oversized full-resolution masters in the sent HTML.
