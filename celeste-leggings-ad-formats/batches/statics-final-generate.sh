#!/usr/bin/env bash
# The article's three static formats, customised to the live landing page.
#
#   1  CALLOUT DIAGRAM  construction details + what each does for the buyer
#   2  REVIEW CARD      a real verified five-star quote from the 2,602-row pool
#   3  OFFER CARD       Buy 1 Get 1 Free, the price, the next step
#
# Every claim is taken from the page or the review pool - nothing invented:
#   price $49.95, compare-at $59.99, Buy 1 Get 1 Free = 2 pairs for $49.95
#   callouts from the page's own construction table
#   the review is Whitney's, verbatim, five stars
#
#   usage: statics-final-generate.sh [callout|review|offer]
#   cost:  nano_banana_2, 2 credits each, 6 total
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # live PDP hero
FLAT=cd1e4c6e-d45f-4e65-b667-34a054955c2a    # flat sheet: front/back/waistband/pocket
HOTFUDGE=b4cdb7d2-5f8c-4208-ae44-ec5bd80ddbe3 # Hot Fudge, the real product photo

ONLY="${1:-}"

# ------------------------------------------------------------ 1 CALLOUT
gen_callout () {
  [ -n "$ONLY" ] && [ "$ONLY" != "callout" ] && return 0
  echo "### 1  CALLOUT DIAGRAM"
  higgsfield generate create nano_banana_2 \
    --prompt "Vertical 9:16 product feature infographic ad, clean minimalist layout on a white background with bold black sans-serif typography in a Helvetica Neue Bold style.

At 18% down, centred: bold black all-caps headline on one line: FLAT TUMMY. STAYS UP. HOLDS YOUR PHONE.

Upper panel: a large rounded-corner light cool-grey card. Inside, a studio product shot of a pair of true black high-waisted full-length training leggings in three-quarter front view, positioned on the right and slightly cropped by the right edge, showing the wide flat sandwich waistband with its shallow centre-front V-seam, a side pocket on the thigh, streamlined shaping seams and flatlock stitching, with a soft shadow beneath. Small white circular numbered markers with thin black outlines sit on the garment: 1 on the waistband, 2 on the side pocket. On the left, matching markers with bold black text:
1  Sits flat and stays up.
2  Carries your phone through a session.

Lower panel: a second rounded light-grey card. On the left, a close detail view of the flat sandwich waistband and the front of the leggings. Numbered markers on the garment: 3 at the centre front, 4 at the inner leg, 5 along a side seam. On the right, a vertical list with matching markers and bold black text:
3  Nothing cutting in at the front.
4  Comfortable coverage.
5  Shapes without restricting movement.

At 56% down, a full-width black rounded-rectangle button with bold white all-caps text SHOP NOW. NOTHING appears below 62% of the frame height or above 17% - the lower third is product and background only.

Soft diffused studio lighting, realistic knit texture and stitching, sharp e-commerce product photography, clean technical infographic aesthetic. Spell every word exactly as written above. No other text anywhere, no logos, no watermarks.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$LEG" --image "$FLAT" 2>&1 | tail -2
  echo
}

# ------------------------------------------------------------ 2 REVIEW
gen_review () {
  [ -n "$ONLY" ] && [ "$ONLY" != "review" ] && return 0
  echo "### 2  REVIEW CARD"
  higgsfield generate create nano_banana_2 \
    --prompt "Vertical 9:16 customer review ad, clean editorial layout on a warm off-white background with black sans-serif typography in a Helvetica Neue style.

From 24% to 44% down: a rounded-corner photograph of a woman from the waist down, standing on a pale studio floor in true black high-waisted full-length training leggings, three-quarter view, the wide flat sandwich waistband and one thigh side pocket clearly visible, with a smartphone sitting in that side pocket so it reads as holding the phone. Soft daylight, realistic knit texture, natural shadow.

At 46% down, on the off-white: a row of five small solid black five-pointed stars, left aligned.

Beneath the stars, a large black quotation set in bold on three lines, exactly this wording:
These leggings spoiled me, plus the
side pockets actually hold my phone
and perfect for spin class.

Beneath the quote, smaller and lighter: Whitney, verified buyer

At 56% down, a full-width black rounded-rectangle button with bold white all-caps text SHOP NOW. NOTHING appears below 62% of the frame height or above 17% - the lower third is product and background only.

Clean editorial e-commerce aesthetic, generous white space, sharp focus. Spell every word exactly as written above, including the name. No other text anywhere, no logos, no watermarks.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$LEG" --image "$FLAT" 2>&1 | tail -2
  echo
}

# ------------------------------------------------------------ 3 OFFER
gen_offer () {
  [ -n "$ONLY" ] && [ "$ONLY" != "offer" ] && return 0
  echo "### 3  OFFER CARD"
  higgsfield generate create nano_banana_2 \
    --prompt "Vertical 9:16 offer ad, bold minimalist layout on a deep charcoal background with crisp white sans-serif typography in a Helvetica Neue Bold style.

Centre: a studio product photograph of TWO pairs of high-waisted full-length training leggings standing side by side on a pale plinth, one pair true black and one pair DEEP DARK CHOCOLATE-BROWN leggings in the Hot Fudge colourway shown in the attached colour reference - a rich cocoa brown with warmth in it, clearly dark: never beige, never tan, never cream, never white, both showing the wide flat sandwich waistband with its shallow centre-front V-seam and a side pocket on the thigh, lit softly from above with a gentle shadow beneath.

At 18% down, centred, a small white all-caps line with wide letterspacing: SAME COLOUR OR PICK ANOTHER

Below that, centred, a very large white all-caps headline on two lines, tight leading:
BUY 1
GET 1 FREE

Below the product, centred, a single white line in medium weight: 2 pairs for \$49.95

Beneath it, smaller and lighter grey, on one line: Was \$59.95 each

At 56% down, a full-width white rounded-rectangle button with bold black all-caps text SHOP NOW. NOTHING appears below 62% of the frame height or above 17%.

Premium e-commerce aesthetic, deep rich blacks, realistic matte knit texture, sharp focus, soft studio lighting. Spell every word and every price exactly as written above. No other text anywhere, no logos, no watermarks.

Leave the top 15% and the bottom 35% of the frame free of all text, badges and buttons - background imagery only. Place the headline, all copy and the SHOP NOW button within the central band." \
    --aspect-ratio 9:16 \
    --image "$LEG" --image "$FLAT" --image "$HOTFUDGE" 2>&1 | tail -2
  echo
}

gen_callout
gen_review
gen_offer
