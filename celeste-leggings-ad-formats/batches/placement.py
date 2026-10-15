"""Where each film's text sits, in both of the placements we need.

TWO PLACEMENTS, AND THEY GENUINELY CONFLICT.

  BAND lifts every line into y 288-1248 (15%-65%), clear of the Meta profile
  bar above and the Reels caption and button column below. Nothing is covered
  by platform chrome.

  ORIG is where each film's text was composed to sit, chosen frame by frame
  against the footage so it does not cover the product or the model. On a
  legging ad the lower two thirds IS the product, which is exactly where the
  band wants to put nothing - so lifting the copy into the band pushes it onto
  the model's torso and face.

Neither wins outright, so they split the timeline: the films open in BAND for
the first SWITCH seconds, where the hook has to survive chrome and be read,
then return to ORIG for the rest, where the product has to be seen. The band
placements below are the ones already reviewed and approved; the orig values
are recovered from the renders that were composed against the footage.

HOW THE SPLIT IS APPLIED (see the apply-*.sh scripts):
  - A plate that runs continuously is hard-split at SWITCH: band before,
    orig after.
  - A discrete timed card takes the placement of its START time, whole. A card
    running 0.3-2.3s stays in band for all of it rather than jumping position
    0.3s before it leaves, which reads as a glitch rather than a design.
"""

SWITCH = 2.0

# ---------------------------------------------------------------- hero films
# Four lines: BUY 1 / GET 1 FREE / 2 PAIRS FOR $49.95 / SHOP NOW, as cap tops.
# "low" is the source jersey ad's own geometry; "high" lifts it clear of the
# legs for films whose lower third is the garment.
HERO = {
    "orig": {
        "low": [0.650, 0.732, 0.808, 0.842],
        "high": [0.045, 0.127, 0.203, 0.237],
        "scrim_low": (0.56, 1.00),
    },
    "band": {
        "low": [0.430, 0.512, 0.588, 0.622],
        "high": [0.165, 0.247, 0.323, 0.357],
        "scrim_low": (0.34, 0.70),
    },
}

# ------------------------------------------------------------------ elevator
# y_label is the top line; the rest of the block is derived from it in the
# plate script, so only the origin and the scrim move.
# y_hero1 is a SECOND origin, not derived from y_label: the hero lines, the
# lead-in and the offer are all stacked off it, so moving y_label alone leaves
# the block stretched across both placements.
ELEVATOR = {
    "orig": {"y_label": 0.030, "y_hero1": 0.058, "scrim": (None, 0.205, 0.335)},
    "band": {"y_label": 0.165, "y_hero1": 0.193, "scrim": (0.152, 0.200, 0.645)},
}

# -------------------------------------------------- UGC multi-look graphics
# headline baseline, pill centre, offer baseline - in pixels at 1080x1920.
GRAPHICS = {
    "orig": {"headline": 245, "pill_cy": 1365, "offer": 1483},
    "band": {"headline": 330, "pill_cy": 1070, "offer": 1168},
}

# ------------------------------------------------------------ selfie unboxing
# The two yellow headline lines plus the emoji row, then the subtitle block.
SELFIE = {
    "orig": {"head": [0.088, 0.133, 0.176], "sub_top": 0.740},
    "band": {"head": [0.165, 0.210, 0.253], "sub_top": 0.560},
}

# -------------------------------------------------------------- desk unboxing
# Six rows: hook x2, lead-in, offer, attribute, CTA - as fractions of H.
UNBOXING = {
    "orig": {"rows": [0.600, 0.633, 0.700, 0.727, 0.810, 0.844],
             "scrim": (0.500, 1.000)},
    "band": {"rows": [0.370, 0.403, 0.470, 0.497, 0.580, 0.614],
             "scrim": (0.300, 0.645)},
}

# ----------------------------------------------------------------- hypermotion
# card_top / card_bottom are the anchors for top- and bottom-cornered cards;
# label, kicker and hero are the standing label and the two full-frame cards.
#
# offer_pill: the 58% pill moves BELOW the plinth in orig. Measured off the
# closing frame at 1080x1920 - the leggings end at y~1300, the lit plinth rim
# at y~1395 and its reflection fades by y~1470, so a pill centred at 1540 sits
# in clean dark and covers neither. It also clears the phone in the pocket
# shot the same card plays over, which the old 660 and 790 positions did not.
HYPERMOTION = {
    "orig": {"card_top": 250, "card_bottom": 1510, "label": 82,
             "kicker_title": 296, "hero_title": 350,
             "kicker_offer": 286, "hero_offer": 338,
             "title_pill": 1010, "offer_pill": 1540},
    "band": {"card_top": 310, "card_bottom": 1070, "label": 300,
             "kicker_title": 372, "hero_title": 426,
             "kicker_offer": 372, "hero_offer": 426,
             "title_pill": 1010, "offer_pill": 790},
}


def mode(argv, index, default="band"):
    """Read a band|orig mode off argv, rejecting anything else loudly.

    A typo that silently fell back to the default would render a whole film in
    the wrong placement and look like the change had simply not worked.
    """
    m = argv[index] if len(argv) > index else default
    if m not in ("band", "orig"):
        raise SystemExit("placement must be 'band' or 'orig', got %r" % m)
    return m
