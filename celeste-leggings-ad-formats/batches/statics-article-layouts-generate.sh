#!/usr/bin/env bash
# The article's three finished static layouts, translated to the leggings.
#
#   A  FLOATING PAIR     two garments floating on a white-to-charcoal fade
#   B  MIRROR SELFIE     full-bleed candid, WARNING: hook, one word in lime
#   C  FOLDED STACK      four folded colourways on sand-beige, two-colour type
#
# Layout specs - the percentage positions, margins, fades and type hierarchy -
# are kept exactly as the originals state them. Only the garment, the palette
# where it must change, and the copy are Celeste's.
#
# COPY, every line from the page or the review pool:
#   A  hook from pockets being the most mentioned feature in the reviews (1,263)
#      attribute line from 80.9% of reviews saying it runs true to size
#   B  "I want them in every color" is a real five-star review (Maya Powell);
#      the WARNING hook is built on it rather than invented
#   C  the live offer - Buy 1 Get 1 Free, 2 pairs for $49.95
#
#   usage: statics-article-layouts-generate.sh [a|b|c]
#   cost:  nano_banana_2, 2 credits each, 6 total
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # live PDP hero
FLAT=cd1e4c6e-d45f-4e65-b667-34a054955c2a    # flat sheet: front/back/waistband/pocket
MODEL=d151e571-636d-43c7-8247-d8c2fc370fa3   # model v3, phone-real
BLACK=34d196b7-3af4-41c9-898e-67b1bdc4d622   # folded black
RED=dc13b5f3-8393-41d7-b7da-95fc24ccc368     # folded Tibetan Red
SAGE=5b131bc0-70c2-471b-a19c-e267def76b0a    # Grass Grey Green, real product photo
CARBON=5e0550a9-5844-4a3e-a65c-c2f5255310a0  # Carbon, real product photo
EVERED=eb24cb63-d92c-426f-89c4-d9ad5f214144  # Evening Red, real product photo
HOTFUDGE=b4cdb7d2-5f8c-4208-ae44-ec5bd80ddbe3 # Hot Fudge, the real product photo

ONLY="${1:-}"

# ---------------------------------------------------------------- A
gen_a () {
  [ -n "$ONLY" ] && [ "$ONLY" != "a" ] && return 0
  echo "### A  FLOATING PAIR"
  higgsfield generate create nano_banana_2 \
    --prompt "Create a finished 1080 x 1920 vertical 9:16 fashion advertising image for high-waisted training leggings. Use premium, photorealistic studio product photography with crisp matte four-way-stretch knit, realistic seams and natural folds. The palette is jet black, charcoal grey, acid yellow-lime and warm white.

Leave approximately the top quarter of the canvas entirely white. Below this generous empty space, display two floating, fully shaped black leggings without hangers, mannequins or bodies, each holding the shape of a worn garment. The larger pair on the left is shown from the BACK, beginning around 25% down the canvas, with its waistband near the left edge; its centre back rise seam and the curved seat shaping seams are clearly readable. The FRONT-facing pair overlaps it in the foreground on the right, starting around 35% down and ending around 75% down the canvas, its ankle close to the right edge.

Both pairs have a wide flat sandwich waistband with a shallow centre-front V-seam, a side pocket on each thigh with visible flatlock stitching, streamlined shaping seams down each leg, full ankle length, and realistic black matte textured performance knit. Fine acid-lime topstitching traces the side seam and the pocket openings on both pairs.

Fade the white background through medium grey behind the products into deep charcoal across the lower half, so the copy band at 24-57% has a dark bed to sit on.

Overlay all advertising copy in the lower-left area, aligned to a consistent margin of about 6% of the canvas width. Use very heavy, tall condensed uppercase sans-serif type in warm white for the headline, with exactly these two lines:
LOOKING FOR LEGGINGS
WITH REAL POCKETS?
Place the first headline line at 24% down and the second immediately below it at 30%, overlapping the rear pair. Beneath the headline, add the smaller regular white uppercase line BUY ONE PAIR AND GET. Beneath that, set ONE FREE in exceptionally large, heavy condensed acid-lime lettering, occupying the left half of the image. At 55% down, place True to size. in smaller white sentence-case sans-serif on the left and SHOP NOW with a northeast arrow in white uppercase sans-serif farther right, aligned on the same baseline. NOTHING - no text, no button, no badge - appears below 62% of the frame height or above 17%. The CTA is plain text with the arrow, without a button container. Keep the remaining bottom area dark and uncluttered.

Render every specified word, number and punctuation mark clearly and exactly, with no additional copy, no logos and no watermarks.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$LEG" --image "$FLAT" 2>&1 | tail -2
  echo
}

# ---------------------------------------------------------------- B
gen_b () {
  [ -n "$ONLY" ] && [ "$ONLY" != "b" ] && return 0
  echo "### B  MIRROR SELFIE"
  higgsfield generate create nano_banana_2 \
    --prompt "Create a finished 1080 x 1920 vertical 9:16 activewear advertising image built around a photorealistic, candid mirror selfie of TWO young adult women wearing high-waisted training leggings. Fill the entire canvas with the photograph, with no border.

Frame them closely from their cropped heads at the top down to their ankles at the bottom, so the leggings dominate the composition; no shoes fully visible. The woman on the left wears TRUE BLACK leggings; the woman on the right wears DEEP DARK CHOCOLATE-BROWN leggings in the Hot Fudge colourway shown in the attached colour reference - a rich cocoa brown with warmth in it, clearly dark: never beige, never tan, never cream, never white. Both pairs have a wide flat sandwich waistband with a shallow centre-front V-seam, a side pocket on each thigh and streamlined shaping seams, and both wear a simple fitted cropped top in a matching tone - black on the left, warm stone on the right - that ends above the waistband so the whole waistband reads. Their builds are strong, curvy and athletic.

The woman on the right holds a dark smartphone vertically in front of her face near the upper centre-right, covering most of it while one eye remains visible; her fingers wrap naturally across the phone. The woman on the left stands close beside her, one hand relaxed at her side, her face mostly cropped out at the top edge. Use soft window daylight, muted neutral colours, authentic skin and fabric texture, a pale grey interior wall behind them.

Let the garments dominate the upper two thirds of the composition. Add a subtle dark gradient across the middle of the frame behind the copy, with slightly darkened outer edges, to support high-contrast copy while retaining visible leggings to the bottom edge.

Align all advertising copy left at approximately 7% of the canvas width. Begin at 22% down with WARNING: in small bold coral-red uppercase sans-serif. Immediately below, place an extremely bold, tall condensed uppercase headline over three tightly spaced lines:
YOU WILL WANT THESE
IN EVERY
COLOUR.
Use warm ivory for all headline words except EVERY, which must be bright acid lime. The first line extends approximately three quarters across the image; the headline block occupies roughly 25% to 44% of the image height. Beneath it, set BUY ONE - GET ONE FREE in medium-size warm ivory uppercase sans-serif, all on one line. Below that, add SHOP NOW in smaller warm ivory uppercase sans-serif with a thin underline, positioned at 56% down the canvas. NOTHING - no text, no button - appears below 62% of the frame height or above 17%. The CTA is underlined text without a button container or arrow. Preserve ample photographic space below the CTA, with the leggings continuing to the bottom edge.

Render the exact headline, offer and punctuation clearly, with no additional advertising copy, no branding and no watermarks.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$MODEL" --image "$FLAT" --image "$HOTFUDGE" 2>&1 | tail -2
  echo
}

# ---------------------------------------------------------------- C
gen_c () {
  [ -n "$ONLY" ] && [ "$ONLY" != "c" ] && return 0
  echo "### C  FOLDED STACK"
  higgsfield generate create nano_banana_2 \
    --prompt "Create a complete vertical 9:16 fashion advertisement for high-waisted training leggings, including the product photograph, all promotional typography and the call to action in one finished image. Use a premium natural studio photograph on a seamless warm sand-beige background. Real knit grain, accurate seams, soft folds, gentle shadows and sharp readable type. The whole layout is warm and restrained, with deep forest-green and dark burgundy advertising type.

COMPOSITION
Leave the upper third largely open for text. Photograph a substantial diagonal stack of FOUR neatly folded pairs of leggings, occupying the lower two thirds of the poster. The stack starts around 55% down the image and extends to about 97%, almost filling its width, so the copy above it is clear of the lower third. View it from above and slightly in front. The top pair has its waistband toward the upper right, with the folded body spreading toward the left. The folded garments below descend toward the bottom. Their staggered front edges expose each colour, each waistband and each side pocket. Soft light falls from the upper left. Cast believable soft contact shadows between the garments and onto the beige surface.

PRODUCT DETAILS
Colour order from top to bottom, and these are the ONLY four colours in the image, each matching its attached product-photo reference exactly: 1 GRASS GREY GREEN, a muted olive-sage; 2 CARBON, a dark slate navy-blue; 3 EVENING RED, a deep burgundy-red; 4 HOT FUDGE, a dark chocolate brown. No cream, no beige, no white, no tan and no pastel appears anywhere on any garment in this image. Every pair is the SAME garment in a different colour: a wide flat sandwich waistband with a shallow centre-front V-seam, a side pocket on each thigh with flatlock stitching, streamlined shaping seams and full ankle length in a matte four-way-stretch knit. Each folded pair shows its waistband uppermost and the folded-over ankle cuffs at the lower edge of its fold, so every one reads unmistakably as a FULL-LENGTH legging folded down and never as shorts. Front-facing folded garments only; no rear print, no labels, no tags.

ADVERTISING COPY AND TYPOGRAPHY
Align every advertising text line to the same left edge, approximately 6.5% from the canvas edge. Keep all copy in the open upper-left area without covering the product. Use an extremely bold, tall condensed sans-serif similar to Anton for the two headline lines, with crisp straight edges and tight spacing.
At approximately 18-27% of image height, in deep forest green, set:
BUY 1
Below, at approximately 29-38%, in deep burgundy, set:
GET 1 FREE
Make BUY 1 taller than the second line. Below the headline, at about 41%, use a much smaller regular clean sans-serif in forest green:
2 PAIRS FOR \$49.95
At about 48%, add a bold forest-green sans-serif call to action with a separated upward-right arrow. NOTHING - no text, no arrow - appears above 17% or below 62% of the frame height:
SHOP NOW

Preserve generous beige space around the headline and along the upper-right portion. Render the supplied wording exactly, including the price and the arrow. The four-garment stack remains the main photographic subject. No people, hangers, props, extra logos, extra slogans, badges, borders, watermarks, buttons or user-interface elements.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$FLAT" --image "$SAGE" --image "$CARBON" --image "$EVERED" --image "$HOTFUDGE" 2>&1 | tail -2
  echo
}

gen_a
gen_b
gen_c
