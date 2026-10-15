#!/usr/bin/env bash
# Resize every finished static for the feed, Stories and Reels.
#
# The article's own step: "Resize these creatives for the feed, Stories, and
# Reels. Adjust the layout so the text and product stay fully visible."
#
# METHOD. This reflows FROM THE FINISHED CREATIVE, passed as the image
# reference, rather than re-rendering from the original generating prompt.
# That matters: placing copy by coordinate from scratch failed twice on
# nano_banana_2 - the model kept pinning the eyebrow line to the top edge and
# the price block to the bottom, whatever the prompt said. Handed the finished
# layout and asked to reflow it, gpt_image_2_5 keeps the wording, the typeface
# and the product and only moves things, which is a far easier instruction to
# honour. Verified on the callout diagram before committing to the batch.
#
# TWO DELIVERIES per creative:
#   feed   4:5   1080x1350   margins on all four sides
#   story  9:16  1080x1920   all copy inside y 15%-65%, clear of the Meta
#                            profile chrome above and the Reels chrome below
# Stories and Reels share the 9:16 master; the band is the tighter Reels one,
# so a single render serves both placements.
#
# Quality tier was measured, not assumed: medium 2k reflowed the copy correctly
# but balanced the columns poorly and left the button almost on the bottom
# edge; high 2k produced symmetric columns and real margins. 2.75 vs 1 credit.
#
#   usage: statics-resize-generate.sh <feed|story> [name]
#   cost:  gpt_image_2_5 high 2k, 2.75 credits each - 30.25 per ratio, 60.5 all
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

SRC=C:/Users/keita/OneDrive/Desktop/leggings-ad-library/workflow/img
RATIO="${1:?usage: statics-resize-generate.sh <feed|story> [name]}"
ONLY="${2:-}"

case "$RATIO" in
  feed)  AR=4:5  ;;
  story) AR=9:16 ;;
  *) echo "ratio must be feed or story"; exit 2 ;;
esac

# ---------------------------------------------------------------- invariants
# What must survive the reflow unchanged, for every creative.
KEEP="This is a RESIZE of the attached advertising creative, not a new design.

KEEP IDENTICAL: every word of copy and its exact spelling, the typeface and type
weights, the colour palette, the background treatment, and the product
photography of the leggings. Do not invent, add, remove or reword any text. Do
not restyle the type. Do not change the product, its colour or its shape."

FINISH="Sharp e-commerce product photography, realistic knit texture, clean
finish. No watermarks, no logos, no extra text of any kind."

# ---------------------------------------------------------------- the frames
if [ "$AR" = "4:5" ]; then
  FRAME="Resize to a 4:5 vertical frame for the Instagram and Facebook feed.

RELAYOUT for a canvas that is much shorter and relatively wider: elements
stacked vertically in the original should be rearranged side by side, and the
type set at a size that fits the new proportions comfortably. Nothing may be
cropped, squeezed, overlapped or pushed off an edge.

MARGINS: leave a clear margin of at least 7% of the frame on all four sides.
Every line of copy, every badge and the whole call-to-action button must sit
completely inside that margin. The leggings must be fully visible, never cut
off by the frame edge and never hidden behind type.

Three specific margin failures to avoid, because they are the ones that keep
happening: the headline must NOT sit flush against the top edge - its cap line
starts at least 7% down. The call-to-action button must NOT sit flush against
the bottom edge - at least 7% of the frame is left below it. And no line of
copy may run into the left or right margin; wrap it onto another line instead."
else
  FRAME="Resize to a 9:16 vertical frame for Instagram Stories and Reels.

PLACEMENT is the single most important requirement. Divide the frame into three
horizontal zones and respect them absolutely:

  TOP ZONE, 0% to 15% of the frame height - background and product photography
  only. NO text, NO badge, NO button. Instagram draws its own profile bar here.

  MIDDLE BAND, 15% to 65% - EVERY piece of copy lives here and nowhere else:
  the headline, any eyebrow or label line, body copy, prices, review quotes,
  badges, and the call-to-action button.

  BOTTOM ZONE, 65% to 100% - background and product photography only. NO text,
  NO badge, NO button. Instagram draws its caption and its button column here
  and anything placed in this zone is covered up and lost.

THE CALL-TO-ACTION BUTTON IS THE ELEMENT THAT IS GOT WRONG MOST OFTEN. Do not
anchor it to the bottom of the frame out of habit. It is the last line of the
copy block, sitting directly beneath the copy above it, and its lower edge must
finish ABOVE the 65% line with room to spare. The same goes for any attribution
line, review card or small print that normally trails at the foot of a layout.

If honouring this leaves the lower third of the frame with no copy in it, that
is correct and intended - fill it with the product photography, enlarged or
extended as needed.

Nothing may be cropped, squeezed or pushed off an edge, and the leggings must
stay fully visible and never hidden behind type."
fi

# ---------------------------------------------------------------- the eleven
# Per-creative note: what the layout is, and the one thing to watch.
hint () {
  case "$1" in
    static-floating)
      echo "A dark charcoal gradient with two pairs of black leggings floating one above the other, and a copy block reading LOOKING FOR LEGGINGS WITH REAL POCKETS? over BUY ONE PAIR AND GET over ONE FREE in lime green, with True to size. and SHOP NOW on one line below." ;;
    static-selfie)
      echo "A mirror selfie of two women in sports bras and leggings, one navy and one brown, with WARNING: in coral red over YOU WILL WANT THESE IN EVERY COLOUR where EVERY COLOUR is lime green, then BUY ONE - GET ONE FREE and an underlined SHOP NOW. Keep both women fully in frame from the head to below the knee." ;;
    static-stack)
      echo "A warm tan background with BUY 1 over GET 1 FREE in deep forest green and deep burgundy, then 2 PAIRS FOR \$49.95 and SHOP NOW with an arrow, and a neat folded stack of leggings in olive, navy, burgundy and brown. Keep the whole stack in frame." ;;
    static-callout)
      echo "A white infographic with the headline FLAT TUMMY. STAYS UP. HOLDS YOUR PHONE., two light grey rounded panels carrying numbered markers 1 to 5 on the garment with their matching captions, and a black SHOP NOW button.

THE NUMBERING MUST CORRESPOND, and it came out crossed over last time. Markers 1 and 2 sit on the SAME garment as the captions 1 Sits flat and stays up. and 2 Carries your phone through a session., in one panel. Markers 3, 4 and 5 sit on the OTHER garment, in the panel with the captions 3 Nothing cutting in at the front., 4 Comfortable coverage. and 5 Shapes without restricting movement. A marker must never appear in a panel whose captions carry different numbers." ;;
    static-review)
      echo "A warm off-white review card with a photograph of a woman from the waist down in black leggings with a phone in the thigh pocket, a row of five black stars, the quote These leggings spoiled me, plus the side pockets actually hold my phone and perfect for spin class., the line Whitney, verified buyer, and a black SHOP NOW button." ;;
    static-offer)
      echo "A near-black frame with SAME COLOUR OR PICK ANOTHER in small tracked caps, BUY 1 over GET 1 FREE large in white, two pairs of leggings in black and brown standing on a pale plinth, then 2 pairs for \$49.95 over Was \$59.95 each, and a white SHOP NOW button." ;;
    oct12-callout-pockets)
      echo "A white infographic headed POCKETS THAT ACTUALLY FIT YOUR PHONE, with an upper panel showing a woman from the waist down carrying markers 1 and 2, a lower panel showing a folded waistband detail carrying markers 3 and 4, their captions, and a black SHOP NOW button." ;;
    oct12-callout-three-days)
      echo "A cream layout headed ONE LEGGING. over THREE DAYS., with three small circular lifestyle photographs labelled DESK, GYM and TRAVEL, a large flat-lay of folded black leggings with thin leader lines running to the notes Cool-touch four-way stretch, 68% nylon / 32% elastane and 7/8 and full length, and SHOP NOW with an arrow. Keep all three circles and all three leader-line notes." ;;
    oct12-review-true-to-size)
      echo "A white frame with a black Buy 1 Get 1 Free pill, a pair of black leggings, the line Finally, leggings that actually fit, a struck-through compare-at price beside \$49.95, the line 2 pairs - \$24.98 each, and a bordered five-star review card from Chloe Chen reading My new favorite leggings, period. Got three compliments the first day I wore them. Plus finally leggings with pockets that work. ONE CORRECTION, apply it exactly: the struck-through compare-at price must read \$59.95 - NOT \$59.99." ;;
    oct12-stretch-opacity)
      echo "A pale grey frame with the headline STRETCHED TO THE LIMIT. over STILL NOT SEE-THROUGH., two hands pulling the waistband of a pair of black leggings wide against a lightbox, the quote Finally leggings with pockets that work, and completely squat-proof. with - Mariana, verified buyer, and a black SHOP NOW button. Keep both hands and the whole stretched garment in frame." ;;
    oct12-offer-b1g1f)
      echo "A slate blue frame headed DESK. GYM. over DEPARTURE GATE., with the line Two pairs, pockets that hold a phone, one bag., BUY 1 GET 1 FREE large in white, 2 pairs \$49.95 - \$24.98 each, a neat flat-lay grid of a phone, laptop, folded leggings, water bottle, shoes and pouches, and a white SHOP NOW button. Keep the flat-lay grid complete." ;;
  esac
}

# ------------------------------------------------- dense layouts, 9:16 only
# Four creatives carry more copy than will fit legibly in half a 9:16 frame if
# the photography is left inside the band with it. A general rule does not
# solve that - the model either overflows the band or shrinks the type to
# nothing. Each of these gets an explicit division of labour instead: which
# picture goes in the top zone, which in the bottom, what is left for the band.
band_plan () {
  [ "$AR" = "9:16" ] || return 0
  case "$1" in
    oct12-callout-pockets)
      echo "

SPECIFIC PLAN. Three attempts have failed the same way on this layout: the
photography was made too tall and the copy flowed off the bottom of the frame.
So size it from the copy instead. Treat the headline, the four numbered
captions set as two columns side by side, and the SHOP NOW button as ONE
rectangular copy block. That block is CENTRED VERTICALLY IN THE FRAME - its
midpoint sits at 40% of the frame height, so its top edge is near 20% and its
bottom edge finishes by 60%. Only once that block is placed, fill the space
left above it and the larger space left below it with the two product
photographs, cropped to whatever height remains. The photographs give way to
the copy, never the other way round." ;;
    oct12-callout-three-days)
      echo "

SPECIFIC PLAN. Three attempts have failed the same way on this layout: the
imagery was made too tall and the copy flowed off the bottom of the frame. So
size it from the copy instead. Treat the ONE LEGGING. THREE DAYS. headline, the
three fabric notes set as a tidy list, and SHOP NOW with its arrow as ONE
rectangular copy block. That block is CENTRED VERTICALLY IN THE FRAME - its
midpoint sits at 40% of the frame height, so its top edge is near 20% and its
bottom edge finishes by 60%. Put the three small circular lifestyle photographs
in a row in the strip left above it, and the flat-lay of folded leggings in the
space left below it. The imagery gives way to the copy, never the reverse.

The three fabric notes belong INSIDE that centred copy block as a plain list.
Do not scatter them down the side of the flat-lay on leader lines as the
original does - set that way the lowest of them lands near the bottom edge of
the frame, where it is covered up. A short leader line from the list across to
the garment is fine; the words themselves stay in the block." ;;
    oct12-review-true-to-size)
      echo "

SPECIFIC PLAN. Three attempts have failed the same way on this layout: the
bordered review card ended up near the bottom edge of the frame. So size it
from the copy instead. Treat the Buy 1 Get 1 Free pill, the line Finally,
leggings that actually fit, the prices, and the whole bordered review card as
ONE rectangular copy block. That block is CENTRED VERTICALLY IN THE FRAME - its
midpoint sits at 40% of the frame height, so its top edge is near 18% and its
bottom edge, the foot of the review card, finishes by 62%. Keep the pair of
leggings SMALL, occupying only the narrow strip above the block - it was made
far too tall last time, which is what pushed the review card down the frame.
The space below the block is plain white background." ;;
    static-callout)
      echo "

The SHOP NOW button on this layout finished just below the line last time.
Bring the whole copy block up so the button's lower edge lands by 60% of the
frame height, and let the grey panels extend into the zones above and below." ;;
  esac
}

# ------------------------------------------------------------- last word
# Stated again at the very end of the prompt, after everything else. The price
# correction was applied correctly on two renders and then silently reverted to
# the wrong figure on a third, when it was buried mid-prompt. A compare-at that
# does not match the live product page is the one defect here that cannot ship,
# so it gets the last line as well as the first.
final_note () {
  case "$1" in
    oct12-review-true-to-size)
      echo "

LAST AND MOST IMPORTANT: the struck-through compare-at price reads \$59.95.
Five, nine point nine five. It must NOT read \$59.99. Check it before
finishing." ;;
  esac
}

NAMES="static-floating static-selfie static-stack static-callout static-review static-offer
oct12-callout-pockets oct12-callout-three-days oct12-review-true-to-size
oct12-stretch-opacity oct12-offer-b1g1f"

for n in $NAMES; do
  [ -n "$ONLY" ] && [ "$ONLY" != "$n" ] && continue
  echo "### $RATIO  $n"
  higgsfield generate create gpt_image_2_5 \
    --prompt "$KEEP

$FRAME

THE CREATIVE: $(hint "$n")$(band_plan "$n")

$FINISH$(final_note "$n")" \
    --aspect-ratio "$AR" --quality high --resolution 2k \
    --image "$SRC/$n.jpg" 2>&1 | tail -2
done
