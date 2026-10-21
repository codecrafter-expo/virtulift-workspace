#!/usr/bin/env bash
# Reference stills for the three 60s UGC testimonial films.
#
# WHY THIS EXISTS. The three packages each open with an ACTIVE REFERENCES block
# naming a character plate, a product plate, a room plate and (for V3) a props
# plate. Most of those did not exist: of the 32 reference ids used across the
# older batch scripts, only 17 still resolve, and the character sheet and the
# 4-panel product flat are both among the 15 that have aged out.
#
# Two of the survivors are actively unsafe to use as references:
#   370d9304 "live PDP hero"  - a PDP INFOGRAPHIC with burned-in marketing text
#                               ("Flat Tummy Effect", "Shape & Support") and inset
#                               panels. Feeding it to a film whose rules forbid all
#                               readable text invites the model to render text, and
#                               imports claim language we are deliberately not making.
#   bcb3f073 "colourway lineup" - contains a cream/almond pair. Almond Milk is NOT
#                               sold and has already shipped into two finished ads.
# Clean survivors that ARE used: 9c2a3d16 (black legging, plain ground, no text).
#
# BUILD. The character is regenerated rather than taken from the surviving slim
# sheets, because the model was explicitly recast earlier in this project to a
# fuller, athletic build and those recast plates have expired.
#
#   usage: ugc-refs-generate.sh [name]
#   cost:  gpt_image_2_5 high/2k, 2.75 credits each - 13.75 for all five
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

ONLY="${1:-}"
LEG=9c2a3d16-4ac2-402f-9586-d5793ad96ca0   # black legging, plain ground, NO text

SHARED="Photographic, real, unretouched. Matte skin with visible pores and texture.
No logos, no wordmarks, no readable text, no printed graphics, no tags, no brand marks
anywhere in frame. No watermark. Plain generic objects only. Natural light, deep depth
of field, everything in focus front to back. No shallow depth of field, no bokeh, no
cinematic colour grade, no beauty filter."

fire () {
  name="$1"; ratio="$2"; shift 2
  [ -n "$ONLY" ] && [ "$ONLY" != "$name" ] && return 0
  echo "### $name"
  higgsfield generate create gpt_image_2_5 \
    --prompt "$1" --aspect-ratio "$ratio" --quality high --resolution 2k \
    ${2:+--image "$2"} 2>&1 | tail -2
}

# ---------------------------------------------------------------- 1 CHARACTER
fire character 3:4 "Three-panel character reference sheet of ONE woman on a plain
mid-grey seamless studio backdrop, evenly lit, no shadows on the backdrop.

Panel 1, left: full body, front, standing relaxed, arms at her sides.
Panel 2, centre: full body, back, same stance.
Panel 3, right: head and shoulders, front, neutral expression, looking at the lens.

THE WOMAN: 28 to 32 years old, warm medium skin tone, dark brown hair worn long, loose
and slightly wavy, centre parted. A full, strong, athletic build - broad through the
hips and thighs, a defined waist, visible muscle in the legs, a rounded seat. She is
fit and solid, not slim and not thin. Real body: soft skin texture on the thighs and
upper arms, natural asymmetry, a few freckles, faint redness at the knees and elbows,
flyaway baby hairs at the hairline. Natural minimal makeup. Short unpainted nails.
Real adult hands, five fingers each.

WARDROBE, identical in all three panels: a plain fitted black scoop-neck tank top with
no print, and plain black high-rise full-length leggings with no logo and no side seam
detail. Barefoot.

This is a neutral identity plate. Keep the pose plain and the expression neutral.
$SHARED"

# ---------------------------------------------------------------- 2 V1 ROOM
fire v1-bedroom 9:16 "Empty room plate, no people anywhere in frame.

An ordinary lived-in bedroom on a weekday afternoon, photographed from standing height
with a phone. A low wooden dresser against the right wall with a stack of four or five
plain hardback books on it, spines unreadable. An unmade double bed on the left with a
heaped pale duvet and two dented pillows. A soft oatmeal flat-weave rug covering most of
the floorboards. A window out of frame to the CAMERA-LEFT throwing soft overcast
late-afternoon daylight across the room from that side; the right side of the room falls
away into gentle shade. A plain cardigan over the end of the bed, a water glass and a
paperback with a blank cover on the dresser, a pair of socks on the rug.

Nothing in the room carries any printing, lettering, logo or pattern. No mirror. No
television. No photographs with faces. Exposure set for the room, no blown highlights.
$SHARED"

# ---------------------------------------------------------------- 3 V3 ROOM
fire v3-kitchen 9:16 "Empty room plate, no people anywhere in frame.

An ordinary small kitchen on a weekday morning, photographed from standing height with a
phone. A plain wooden counter running along the left at hip height, a shallow sink, a
kettle and two plain mugs. A doorway on the RIGHT opening into a short hallway with a
coat hook and a closed front door beyond. A window above the counter on the CAMERA-LEFT
throwing soft daylight across the counter and the floor; the hallway on the right is
dimmer. Worn pale floorboards. A folded tea towel over the oven handle.

Nothing in the kitchen carries any printing, lettering, label, logo or pattern - no
packaging, no jars with labels, no magnets, no calendar, no notes. Exposure set for the
room, no blown highlights.
$SHARED"

# ---------------------------------------------------------------- 4 V3 PROPS
fire v3-props 1:1 "Props reference, laid out on worn pale floorboards in soft daylight,
photographed from above. No people, no hands.

A raw unpeeled wicker oval laundry basket, knee high, half full of pale folded unprinted
laundry. A plain wooden kitchen stool with three legs. A large matte dark-grey slab
smartphone, face down, completely blank back, no camera lettering, no logo, no emblem.
A plain folded cotton tea towel in a solid oatmeal colour. Two plain clear glass jars
with no labels and plain metal lids.

Every object is a generic unbranded version of itself in one solid matte colour. No
printing, no lettering, no logo, no pattern anywhere. $SHARED"

# ---------------------------------------------------------------- 5 V3 POCKET
fire v3-pocket 1:1 "Product detail photograph, no face in frame.

Close detail of the upper thigh and hip of a woman wearing plain matte black high-rise
leggings, shot from the side at thigh height in soft daylight. A large matte dark-grey
slab smartphone is seated in the flat side pocket on the thigh, sitting deep with about
a third of its length above the pocket opening, the fabric taut around it but holding it
flush against the leg. The pocket is a smooth flat panel set into the side of the leg
with a plain topstitched opening, no zip, no flap, no contrast stitching.

Above it, the wide two-layer high-rise waistband is visible, sitting flat with no roll
and no gather, with NO seam running up the centre front. The seat is smooth and flat -
no ruching, no gathered centre seam, no scrunch.

The phone back is completely blank: no logo, no lettering, no camera emblem. The leggings
carry no logo and no printed text. $SHARED" "$LEG"
