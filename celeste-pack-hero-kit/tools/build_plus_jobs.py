"""Build plus_jobs.json + prompts/PL-*.txt for the PLUS (1X-4X) pack page.

Everything here is derived, not typed twice:

  * the pack line-ups come from custom.pack_config on product 8003770712115 - a snapshot of it is
    embedded below and the script REFUSES to build if the live metafield has changed, so the kit can
    never ship a line-up the page no longer offers;
  * every hex comes from refs/celeste/plus/MEASURED.json, which tools/plus_refs.py measured from the
    photographs. custom.pdp_swatch_hex_map is never read: on this product it is 3.5 - 27.5 dE00 from
    the photo on EVERY colour (it calls Aura Orange #E8743B, an orange; the garment is red #AF222F);
  * the prompt text in jobs.json and the matching prompts/<JOB>.txt are written from the same string,
    so they cannot drift - the failure build_phase5.py was written to stop.

Phase order is deliberate and is the reason this kit has two zips:

  phase 2  PL-GHOST - one product-only (invisible-mannequin) render per colour in a preset.
           This product's library has ZERO product-only frames; every photo is on-model. So the
           anchors that every pack prompt needs have to be made first, out of on-model frames.
  phase 1  PL-3PACK / PL-6PACK / PL-CUSTOM - the 11 pack heroes and the two Custom Pack bags.

Run
---
    python tools/build_plus_jobs.py            # dry run: print the plan, write nothing
    python tools/build_plus_jobs.py --write    # write plus_jobs.json and prompts/PL-*.txt
    python tools/build_plus_jobs.py --offline  # skip the Shopify pack_config check

Then build the zips, phase 2 first:

    python tools/make_kit_zip.py --jobs plus_jobs.json --product plus --phase 2 --write
    python tools/make_kit_zip.py --jobs plus_jobs.json --product plus --phase 1 --write
"""
import argparse
import json
import os
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOP = os.path.dirname(KIT)
sys.path.insert(0, os.path.join(DESKTOP, "celeste-pdp-rebuild", "tools"))
sys.path.insert(0, os.path.join(DESKTOP, "celeste-qty-break", "audit", "heroqc"))

PRODUCT_GID = "gid://shopify/Product/8003770712115"
HANDLE = "ultrasculpt-plus-pocket-legging-packs"
BUILT = "2026-10-08"
BG = "#DEDDDB"
CAP = 8          # ChatGPT: files per message
R = "refs/celeste/plus/"

# ---------------------------------------------------------------- the line-ups, as configured
# Snapshot of custom.pack_config on the product, read 2026-10-08. --offline trusts it; otherwise the
# live metafield is re-read and must still match.
PACK_CONFIG = {
    "presets": [
        {"colours": ["Black", "Mood Indigo", "Dawn Brown"], "badge": "Top Seller"},
        {"colours": ["Black"]},
        {"colours": ["Black", "Volcanic Ash", "Carbon"]},
        {"colours": ["Black", "Carbon", "Deep Woodland Green"]},
        {"colours": ["Black", "Carbon", "Iceberg Green"]},
        {"colours": ["Dawn Brown", "Hazelnut Black", "Evening Red"]},
    ],
    "presets6": [
        {"colours": ["Black", "Carbon", "Mood Indigo", "Dawn Brown", "Volcanic Ash", "Deep Woodland Green"], "badge": "Top Seller"},
        {"colours": ["Black", "Black", "Black", "Iceberg Green", "Iceberg Green", "Iceberg Green"]},
        {"colours": ["Black"]},
        {"colours": ["Black", "Black", "Carbon", "Carbon", "Volcanic Ash", "Volcanic Ash"]},
        {"colours": ["Dawn Brown", "Dawn Brown", "Hazelnut Black", "Hazelnut Black", "Evening Red", "Evening Red"]},
    ],
}
# Slot names: position for position with the straight page's clx-pack-us-* set, so the two pages'
# tiers line up. Verified against theme/snippets/clx-pack.liquid L400-411 on 2026-10-08.
SLOT3 = ["top-seller", "all-black", "core", "stealth", "classic", "earth"]
SLOT6 = ["staple", "black-light", "all-black", "classic", "earth"]
TITLE3 = {"top-seller": "3-Pack Top Seller", "all-black": "3-Pack All Black", "core": "3-Pack Core",
          "stealth": "3-Pack Stealth", "classic": "3-Pack Classic", "earth": "3-Pack Earth"}
TITLE6 = {"staple": "6-Pack The Staple", "black-light": "6-Pack Black + Iceberg",
          "all-black": "6-Pack All Black", "classic": "6-Pack Classic", "earth": "6-Pack Earth"}

# The ghost run order: adjacent jobs are far apart in colour, because the recorded failure mode is a
# colour drifting toward the image before it in the same chat.
GHOST_ORDER = ["Black", "Iceberg Green", "Hazelnut Black", "Mood Indigo", "Dawn Brown",
               "Carbon", "Evening Red", "Volcanic Ash", "Deep Woodland Green"]
# The two Custom Pack bags mirror the two Top Seller tiers, stacked lightest at the bottom.
CUSTOM3 = ["Dawn Brown", "Mood Indigo", "Black"]
CUSTOM6 = ["Dawn Brown", "Volcanic Ash", "Deep Woodland Green", "Mood Indigo", "Carbon", "Black"]

GARMENT = (
    "PRODUCT: Celeste L'Amour UltraSculpt Plus Pocket Legging - women's plus-size (1X-4X) high-rise "
    "training leggings. Everything in this description is visible in the attached Celeste photos: a wide, "
    "smooth, high-rise waistband sitting at the natural waist, with a shallow V-shaped seam running across "
    "the front just below it; one side pocket on the outer thigh of each leg (two pockets, both visible "
    "from the front); no front seam - the front is smooth; a skinny leg tapering to a plain ankle cuff; "
    "7/8 length, ending just above the ankle. The fabric is smooth, opaque 68% nylon / 32% elastane with a "
    "soft matte-to-satin sheen and gentle compression contours.")
PROPORTIONS = (
    "PROPORTIONS - the thing that is easiest to get wrong: this is a PLUS-SIZE legging. Take its shape "
    "from the attached Celeste plus photos and never from the straight-size style anchor: a full, rounded "
    "hip and seat, generous thighs, a wide waistband span, and a leg that narrows gradually from the thigh "
    "to the ankle. A slim straight-size legging is the wrong garment.")
PRESENTATION = (
    "PRESENTATION: every legging is shown front-on, upright and three-dimensional as if worn by an "
    "invisible plus-size body - waistband at the top, both legs straight down and slightly apart, the whole "
    "garment visible from waistband to ankle cuff. No person, no skin, no head, no arms, no hands, no feet, "
    "no shoes, no visible mannequin, no hanger. Every legging in an image is the SAME size, shape and pose "
    "- only the colour changes.")
BACKGROUND = ("BACKGROUND: seamless, perfectly flat warm light grey %s from edge to edge. No gradient, no "
              "vignette, no floor line, no props." % BG)
LIGHT = ("LIGHT: soft, even, diffused studio light with a gentle key from the upper right, so each legging "
         "casts a faint, soft shadow onto the legging behind it. Clean fabric: no wrinkles, lint or stray "
         "threads.")
COLOUR_RULE = (
    "COLOUR: match every colour to the Celeste photo attached for it. The hex code is a guide; the photo is "
    "the truth. Colours must not drift toward each other or toward the colours of earlier images in this chat.")
# Deliberately generic. Two of this product's own photos have wording burnt into them, but those
# frames are excluded from refs/ - so naming the words here would be the ONLY way ChatGPT ever saw
# them, and would create the very failure it warns about. PLUS-START-HERE.md names them for the
# human instead.
NEVER = (
    "NEVER add text, letters, words, numbers, logos, labels, size tags, price tags, watermarks, badges, "
    "borders, people, or extra garments, and never reproduce any wording, mark or graphic that appears "
    "anywhere on an attached photo. The image must contain no writing of any kind. Every reply must be "
    "ONE single image - never a collage, a grid, or several options.")
ANCHOR_WARNING = (
    "STRAIGHT-SIZE STYLE ANCHOR (attached): a Celeste ghost-mannequin product shot of the straight-size "
    "version of this legging. Use it ONLY for the presentation - how a legging is lit, floated and framed as "
    "a product-only shot. Its BODY is a straight size and must not be copied: the body in your image is the "
    "plus-size body in the Celeste plus photos.")
TC_WARNING = (
    "TRUE CLASSIC REFERENCES (attached): use them ONLY for the layout and the look - the background tone, "
    "the soft even light, the invisible-mannequin presentation, the diagonal back-left-to-front-right "
    "cascade, the spacing and the margins. NEVER copy their garments (they are shirts and chinos), their "
    "colours, labels, text, logo or branding.")
CANVAS = (
    "CANVAS: portrait 2:3 (1024 x 1536). Keep the group centred: leave about 24% empty background above it "
    "and about 24% below it, and keep it within the central 85% of the width. The image is cropped later to "
    "the shape of the store's other product photos (2414 x 2800) and shown in 4:5 frames, so nothing may sit "
    "near any edge.")


def slug(name):
    return name.lower().replace("'", "").replace(" ", "-")


def load_measured():
    p = os.path.join(KIT, R.replace("/", os.sep), "MEASURED.json")
    if not os.path.isfile(p):
        raise SystemExit("build_plus_jobs: %s is missing - run tools/plus_refs.py --write first" % p)
    return json.load(open(p, encoding="utf-8"))


def check_live_pack_config():
    from shopify_api import gql
    q = """query($id: ID!){ product(id:$id){ handle metafield(namespace:"custom", key:"pack_config"){ value } } }"""
    p = gql(q, {"id": PRODUCT_GID})["product"]
    if p["handle"] != HANDLE:
        raise SystemExit("build_plus_jobs: product %s is now %r, not %r" % (PRODUCT_GID, p["handle"], HANDLE))
    live = json.loads(p["metafield"]["value"])
    for key in ("presets", "presets6"):
        if live.get(key) != PACK_CONFIG[key]:
            raise SystemExit(
                "build_plus_jobs: custom.pack_config.%s has changed on the product since this script was\n"
                "            written. Update PACK_CONFIG (and SLOT3/SLOT6) to the live value and re-run -\n"
                "            do NOT ship a kit whose line-ups the page no longer offers.\n  live: %s\n  here: %s"
                % (key, json.dumps(live.get(key)), json.dumps(PACK_CONFIG[key])))
    print("custom.pack_config on %s matches this script's snapshot." % HANDLE)


def expand(colours, n):
    """pack_config lists one colour when every slot is that colour."""
    return list(colours) if len(colours) > 1 else list(colours) * n


def hexes(M):
    return {k: v["hex"] for k, v in M["colours"].items()}


def confusable(M, names, limit=8.0):
    """Pairs inside one pack that sit closer than `limit` dE00 - the ones that must be called out."""
    import numpy as np
    import heroqc_lib as L
    out = []
    uniq = []
    for n in names:
        if n not in uniq:
            uniq.append(n)
    for i, a in enumerate(uniq):
        for b in uniq[i + 1:]:
            d = float(L.de2000(np.array(M["colours"][a]["lab"]), np.array(M["colours"][b]["lab"])))
            if d < limit:
                out.append((round(d, 1), a, b))
    return sorted(out)


SEPARATION_WORDS = {
    ("Carbon", "Mood Indigo"): "Carbon is a cool slate blue-grey with almost no violet in it; Mood Indigo is a deeper, bluer navy with a faint violet cast.",
    ("Hazelnut Black", "Volcanic Ash"): "Hazelnut Black is a very dark warm brown-black; Volcanic Ash is a neutral charcoal grey with no brown at all.",
    ("Black", "Hazelnut Black"): "Black is a near-neutral jet black; Hazelnut Black is clearly browner and lighter.",
    ("Deep Woodland Green", "Hazelnut Black"): "Deep Woodland Green is a dark olive with a green cast; Hazelnut Black is a warm brown-black with no green.",
    ("Carbon", "Volcanic Ash"): "Carbon is blue; Volcanic Ash is a neutral grey.",
    ("Deep Woodland Green", "Volcanic Ash"): "Deep Woodland Green is olive; Volcanic Ash is a neutral grey.",
    ("Black", "Carbon"): "Black is neutral; Carbon is visibly blue next to it.",
    ("Carbon", "Hazelnut Black"): "Carbon is blue-grey; Hazelnut Black is brown.",
    ("Black", "Deep Woodland Green"): "Black is neutral; Deep Woodland Green reads olive next to it.",
    ("Black", "Mood Indigo"): "Black is neutral; Mood Indigo reads navy next to it.",
}


def separation_note(pairs):
    if not pairs:
        return ""
    bits = []
    for d, a, b in pairs:
        w = SEPARATION_WORDS.get((a, b)) or SEPARATION_WORDS.get((b, a)) or ""
        bits.append("%s and %s are the closest two colours in this pack. %s They must read as two different colours side by side." % (a, b, w))
    return "\nCOLOURS THAT COLLIDE: " + " ".join(bits)


# ---------------------------------------------------------------- chats
def chats(M):
    H = hexes(M)
    ghost_setup = (
        "Follow these rules for EVERY image I ask for in this chat only (do not save them to memory). "
        "I will ask for one image per message.\n\n"
        "WHAT THIS CHAT IS FOR: this legging has no product-only photograph anywhere - every photo I have is "
        "on a model. You are going to make the missing ones: one clean product-only shot per colour, all the "
        "same garment in the same pose, so they can be used as the reference for later images.\n\n"
        "CELESTE PLUS PHOTOS (attached): the real garment, on a model, in Black - a full-length front view and "
        "a close-up of the waistband, the V seam and a side pocket. This is the garment, the construction and "
        "the body shape.\n\n" + ANCHOR_WARNING + "\n\n" +
        TC_WARNING + " Attached here: the True Classic chino-pants pack, for background, light and margins only.\n\n" +
        GARMENT + "\n\n" + PROPORTIONS + "\n\n" + PRESENTATION + "\n\n" + BACKGROUND + "\n\n" + LIGHT + "\n\n" +
        "CANVAS: portrait 2:3 (1024 x 1536). ONE legging per image, centred: leave about 24% empty background "
        "above it and about 24% below it, and keep it within the central 85% of the width.\n\n" +
        COLOUR_RULE + "\n\n" + NEVER + " Reply \"Ready\" and wait for my first colour.")

    def pack_setup(kind, tc_line):
        return (
            "Follow these rules for EVERY image I ask for in this chat only (do not save them to memory). "
            "They define one consistent product-photo style. I will ask for one image per message.\n\n"
            "CELESTE PLUS PHOTOS (attached): the real garment on a model in Black - a full-length front view "
            "and a close-up of the waistband, the V seam and a side pocket, plus a flat Black colour square. "
            "This is the garment, the construction and the body shape.\n\n" + ANCHOR_WARNING + "\n\n"
            "IF I ALSO ATTACHED one or more plain grey pictures of a single legging with no model: those are "
            "my own finished plus ghost shots from the previous batch. When they are here they outrank "
            "everything else - copy that exact garment, pose, size and framing.\n\n" +
            TC_WARNING + " " + tc_line + "\n\n" +
            GARMENT + "\n\n" + PROPORTIONS + "\n\n" + PRESENTATION + "\n\n" + BACKGROUND + "\n\n" + LIGHT + "\n\n" +
            CANVAS + "\n\n" + COLOUR_RULE + "\n\n" + NEVER +
            " This chat is for %s hero images. Reply \"Ready\" and wait for my first pack." % kind)

    custom_setup = (
        "Follow these rules for every image I ask for in this chat only (do not save them to memory). "
        "I will ask for one image per message.\n\n"
        "CELESTE ANCHOR (attached: folded leggings in a clear bag): my existing Custom Pack image. Match its "
        "look EXACTLY - the same clear, slightly glossy resealable poly bag, the same crisp rectangular folds "
        "with the V-shaped waistband seam showing on each fold's front edge, the same soft studio light and "
        "gentle shadow under the bag, the same flat warm light grey background %s, the same bag size and the "
        "same place in the frame. Only the number and the colours of the folded leggings change.\n\n"
        "TRUE CLASSIC REFERENCE (attached): their Custom Pack tile - for the idea only. NEVER copy its text, "
        "logo, wordmark, the word CUSTOM or its shirts.\n\n"
        "COLOUR SQUARES (attached): flat squares of the colours I will ask for, named in each message.\n\n"
        "CANVAS: portrait 2:3 (1024 x 1536) - taller than the anchor: leave about 28%% empty background above "
        "the bag (a logo is added there later) and about 27%% below it (a caption is added there later), and "
        "keep the bag within the central 80%% of the width.\n\n" % BG + NEVER +
        " Reply \"Ready\" and wait.")

    seed = slug(GHOST_ORDER[0])
    anchors_if_present = ["outputs/plus/final/celeste-plus-ghost-%s.png" % slug(c) for c in GHOST_ORDER[:2]]
    return [
        {"chat": "PL-GHOST", "product": "plus", "phase": 2, "day": 1,
         "title": "Celeste plus ghost leggings (the anchors this product has none of)",
         "setup_prompt_file": "prompts/PL-GHOST__00-setup.txt",
         "setup_attach": [R + seed + "__front.jpg", R + seed + "__closeup.jpg", R + seed + "__swatch.png",
                          "refs/celeste/_style-anchors/ultrasculpt-black-ghost.png",
                          "refs/true-classic/tc-pants-3pack-cascade.jpg"],
         "setup_prompt": ghost_setup},
        {"chat": "PL-3PACK", "product": "plus", "phase": 1, "day": 2,
         "title": "Celeste plus 3-Pack heroes",
         "setup_prompt_file": "prompts/PL-3PACK__00-setup.txt",
         "setup_attach": [R + seed + "__front.jpg", R + seed + "__closeup.jpg", R + seed + "__swatch.png",
                          "refs/celeste/_style-anchors/ultrasculpt-black-ghost.png",
                          "refs/true-classic/tc-pants-3pack-cascade.jpg",
                          "refs/true-classic/tc-3pack-top-seller.jpg"],
         "setup_attach_if_present": anchors_if_present,
         "setup_prompt": pack_setup("3-Pack", "Attached here: the True Classic chino-pants 3-pack (the spacing to copy for leggings) and the True Classic shirt 3-pack (background and light).")},
        {"chat": "PL-6PACK", "product": "plus", "phase": 1, "day": 2,
         "title": "Celeste plus 6-Pack heroes",
         "setup_prompt_file": "prompts/PL-6PACK__00-setup.txt",
         "setup_attach": [R + seed + "__front.jpg", R + seed + "__closeup.jpg", R + seed + "__swatch.png",
                          "refs/celeste/_style-anchors/ultrasculpt-black-ghost.png",
                          "refs/true-classic/tc-pants-3pack-cascade.jpg",
                          "refs/true-classic/tc-6pack-the-staple.jpg"],
         "setup_attach_if_present": anchors_if_present,
         "setup_prompt": pack_setup("6-Pack", "Attached here: the True Classic chino-pants 3-pack (how bottoms are presented) and the True Classic shirt 6-pack (how six garments cascade).")},
        {"chat": "PL-CUSTOM", "product": "plus", "phase": 1, "day": 2,
         "title": "Celeste plus Custom Pack bags (3 and 6)",
         "setup_prompt_file": "prompts/PL-CUSTOM__00-setup.txt",
         "setup_attach": ["refs/true-classic/tc-custom-pack-tile.png",
                          "refs/celeste/p3/custom-pack-anchor.png"] +
                         [R + slug(c) + "__swatch.png" for c in CUSTOM6],
         "setup_prompt": custom_setup},
    ]


# ---------------------------------------------------------------- jobs
def ghost_jobs(M):
    H = hexes(M)
    out = []
    for i, name in enumerate(GHOST_ORDER, 1):
        s = slug(name)
        first = i == 1
        attach = [] if first else [R + s + "__front.jpg", R + s + "__closeup.jpg", R + s + "__swatch.png"]
        where = ("the Celeste plus photos attached at the start of this chat" if first
                 else "the Celeste plus photos attached in THIS message")
        lead = ("This is the first one, and every later image in this chat copies it, so take your time with "
                "the shape." if first else
                "Same garment, same pose, same size and same framing as the %s legging you made at the start of "
                "this chat - only the colour changes." % GHOST_ORDER[0])
        prompt = ("[PL-GHOST-%02d] ONE single legging, centred, front view, product-only - make ONE image (not a "
                  "collage, not several options).\n%s\nColour: %s (%s) - match %s exactly; the photo is the truth "
                  "and the hex is a guide.\nThe garment is the plus-size Celeste legging: full rounded hip and "
                  "seat, generous thighs, wide high-rise waistband with the V seam, a side pocket on each outer "
                  "thigh, smooth front, tapering to the ankle. No person, no skin, no hands, no shoes, no "
                  "mannequin, no hanger. Flat %s background, 2:3 canvas, no text anywhere."
                  % (i, lead, name, H[name], where, BG))
        out.append({
            "job": "PL-GHOST-%02d" % i, "chat": "PL-GHOST", "phase": 2, "product": "plus",
            "pack": "single ghost legging" + (" (the seed anchor)" if first else ""),
            "colours_back_to_front": [name], "attach": attach,
            "prompt_file": "prompts/PL-GHOST-%02d.txt" % i, "prompt": prompt,
            "output": "outputs/plus/raw/celeste-plus-ghost-%s.png" % s,
            "final": "outputs/plus/final/celeste-plus-ghost-%s.png" % s,
            "expect_leggings": 1,
            "kind": "ghost anchor",
            "fills": ("the style anchor every phase-1 chat attaches, and the bundle-slot photo for %s" % name),
            "mirrors": "True Classic's composite method; this product has no product-only frame to reuse",
            "finish": {"mode": "fit_to_site", "how": "pure crop to 2414:2800 -> 1024 x 1188 PNG in outputs/plus/final/; never upscale"},
            "qc": {
                "count": 1,
                "colour": "heroqc sampler on the render vs refs/celeste/plus/%s__closeup.jpg and __swatch.png; REGENERATE at >= 6 dE00 against both, NOTE at >= 5 against the nearer one" % s,
                "silhouette": "compare against %s__front.jpg: hip and thigh must read plus-size, not the straight-size anchor's slim leg" % s,
                "visual": ["no person, skin, hands, shoes, mannequin or hanger",
                           "two side pockets, smooth front, wide high-rise waistband with the V seam",
                           "flat %s background edge to edge" % BG,
                           "no text, no logo, no badge - especially not 'Flat Tummy Effect' or 'Halara' from the source photos"],
            },
            "retry": [
                "You returned several pictures in one. I need ONE single image: one legging, centred.",
                "That legging is a slim straight-size shape. It must be the PLUS-SIZE legging in the attached Celeste photo: fuller through the hip and thigh, a wider waistband, the same V seam and two side pockets.",
                "There is a person / skin / a hand / a shoe / a mannequin in the image. Show the legging alone, floating as a product-only shot, nothing else.",
                "The colour is too [light / dark / warm / blue / grey]: %s is %s, like the attached photo. Keep everything else exactly the same and fix only the colour." % (name, H[name]),
                "Remove every letter, word, label, badge and logo. The image must contain no text at all.",
            ],
        })
    return out


def pack_jobs(M):
    H = hexes(M)
    out = []
    seen = {"PL-3PACK": {GHOST_ORDER[0]}, "PL-6PACK": {GHOST_ORDER[0]}}
    specs = ([("PL-3PACK", 3, SLOT3, TITLE3, PACK_CONFIG["presets"], "3pack")] +
             [("PL-6PACK", 6, SLOT6, TITLE6, PACK_CONFIG["presets6"], "6pack")])
    for chat, n, slots, titles, presets, kindslug in specs:
        for i, (preset, sl) in enumerate(zip(presets, slots), 1):
            cols = expand(preset["colours"], n)
            pairs = confusable(M, cols)
            # Every colour new to this chat travels as a flat swatch; the close-up photo goes too
            # wherever the 8-files-per-message cap allows, nearest-collision first - those are the
            # colours ChatGPT actually confuses.
            new = []
            for c in cols:
                if c not in seen[chat] and c not in new:
                    new.append(c)
            risk = {c: min([d for d, a, b in pairs if c in (a, b)] or [99.0]) for c in new}
            room = CAP - len(new)
            with_photo = set(sorted(new, key=lambda c: (risk[c], new.index(c)))[:max(room, 0)])
            attach = []
            for c in new:
                s = slug(c)
                if c in with_photo:
                    attach.append(R + s + "__closeup.jpg")
                attach.append(R + s + "__swatch.png")
            lines = []
            for k, c in enumerate(cols, 1):
                if c in new:
                    src = "Celeste photo(s) attached in THIS message"
                elif c == GHOST_ORDER[0]:
                    src = "the Celeste reference attached at the start of this chat"
                else:
                    src = "Celeste photo(s) attached earlier in this chat"
                lines.append("%d. %s (%s) - %s" % (k, c, H[c], src))
            seen[chat].update(new)
            if n == 3:
                geo = ("Exactly THREE leggings in a staggered diagonal row, like the True Classic pants reference: "
                       "legging 1 at the back, furthest left and highest; legging 2 in front of it, about 21% of the "
                       "image width further right and about 4% of the image height lower; legging 3 at the front, "
                       "shifted right and down by the same amount again, fully visible. Each legging is about 27% of "
                       "the image width wide and covers only about a quarter of the legging behind it, so the rear "
                       "leggings stay mostly visible. The whole group spans about 70% of the image width.")
            else:
                geo = ("Exactly SIX leggings in a staggered diagonal row, like the True Classic 6-pack reference but "
                       "spaced for leggings: legging 1 at the back, furthest left and highest; each next legging sits "
                       "in front of the previous one, about 12% of the image width further right and about 3% of the "
                       "image height lower. Each legging is about 22% of the image width wide, so each covers roughly "
                       "half of the legging behind it; the 6th legging (front) is fully visible. The whole group spans "
                       "about 82% of the image width.")
            jid = "%s-%02d" % (chat, i)
            prompt = ("[%s] %s - make ONE single image (not a collage, not a grid, not several options).\n%s\n"
                      "Colours from back (left) to front (right):\n%s\n"
                      "Every legging is the plus-size Celeste legging: full rounded hip and seat, generous thighs, "
                      "wide high-rise waistband with the V seam, a side pocket on each outer thigh, smooth front. All "
                      "%d are the same size, shape and pose - only the colour changes.%s\n"
                      "Background %s, flat. Follow every rule from the start of this chat. Exactly %s leggings, "
                      "nothing else, no text."
                      % (jid, titles[sl], geo, "\n".join(lines), n, separation_note(pairs), BG,
                         {3: "three", 6: "six"}[n]))
            asset = "clx-pack-pl-%s-%s" % (kindslug, sl)
            out.append({
                "job": jid, "chat": chat, "phase": 1, "product": "plus",
                "pack": titles[sl] + (" (Top Seller)" if preset.get("badge") else ""),
                "colours_back_to_front": cols, "attach": attach,
                "prompt_file": "prompts/%s.txt" % jid, "prompt": prompt,
                "output": "outputs/plus/raw/celeste-plus-%s-%s.png" % (kindslug, sl),
                "final": "outputs/plus/final/celeste-plus-%s-%s.png" % (kindslug, sl),
                "expect_leggings": n, "kind": "pack hero",
                "fills": "pack tile + gallery hero for the %s tier, preset %d of %d in custom.pack_config" % (kindslug, i, len(presets)),
                "mirrors": "the straight page's %s slot, position for position" % asset.replace("-pl-", "-us-"),
                "theme_assets": {"tile": asset + ".jpg", "hero": "clx-pack-pl-hero-%s-%s.jpg" % (kindslug, sl)},
                "finish": {"mode": "fit_to_site + make_tiles",
                           "how": "pure crop to 2414:2800 -> 1024 x 1188; hero JPEG q85; tile 600 x 696 JPEG q86 progressive 4:2:0 <= 120 KB"},
                "qc": {
                    "count": n,
                    "colour": "heroqc sampler per legging vs that colour's refs/celeste/plus/*__closeup.jpg and __swatch.png; REGENERATE at >= 6 dE00 against both",
                    "separation": ([("%s vs %s must stay at least %.1f dE00 apart (that is how far apart the photographs are)" % (a, b, d)) for d, a, b in pairs] or ["no two colours in this pack are within 8 dE00"]),
                    "framing": "after the crop every legging sits inside the central 4:5 window, and the bottom 15% stays clear of the tile's Customize bar",
                    "visual": ["flat %s background, nothing touching an edge" % BG,
                               "the garment is the Celeste plus legging, not a True Classic shirt or chino",
                               "no text, no logo, no badge anywhere"],
                },
                "retry": [
                    "You returned several pictures in one. I need ONE single image: exactly %d leggings in one cascade." % n,
                    "That has [X] leggings. Make it again with exactly %d leggings, nothing else." % n,
                    "Remove every letter, word, label and logo. The image must contain no text at all.",
                    "You drew a shirt/chino from the True Classic reference. The garment must be the Celeste plus legging from the Celeste photos; the True Classic pictures are only for layout, background and light.",
                    "Legging [k] must be [Colour] ([hex]) like its attached Celeste photo; yours is too [blue/purple/light/warm]. Keep everything else exactly the same and fix that colour.",
                    "The leggings are straight-size slim. They must be the plus-size shape in the attached Celeste photo: fuller hip and thigh, wider waistband.",
                    "The background must be one flat warm light grey %s from edge to edge: no gradient, vignette or floor line." % BG,
                ],
            })
    return out


def custom_jobs(M):
    H = hexes(M)
    out = []
    for n, cols, tag in ((3, CUSTOM3, "3"), (6, CUSTOM6, "6")):
        jid = "PL-CUS-%02d" % n
        lines = "\n".join("%d. %s (%s)" % (k, c, H[c]) for k, c in enumerate(cols, 1))
        thick = ("slightly fuller folds, so the stack is about the same height as in the anchor" if n == 3
                 else "thinner folds than in the anchor, so the stack is about the same height")
        prompt = ("[%s] Custom Pack, %d-Pack - make ONE single image (not a collage, not several options).\n"
                  "The same bag as the anchor, the same size and the same place in the frame, holding exactly %s "
                  "folded leggings stacked squarely - %s. From bottom to top:\n%s\n"
                  "Match each colour to its attached flat colour square. Follow every rule from the start of this "
                  "chat. Exactly %s folds, no text."
                  % (jid, n, {3: "THREE", 6: "SIX"}[n], thick, lines, {3: "three", 6: "six"}[n]))
        out.append({
            "job": jid, "chat": "PL-CUSTOM", "phase": 1, "product": "plus",
            "pack": "%d-Pack Custom Pack image" % n, "colours_back_to_front": cols, "attach": [],
            "prompt_file": "prompts/%s.txt" % jid, "prompt": prompt,
            "output": "outputs/plus/raw/celeste-plus-custom-pack-%s.png" % tag,
            "final": "outputs/plus/final/celeste-plus-custom-pack-%s.png" % tag,
            "expect_leggings": n, "kind": "custom pack",
            "fills": "Custom Pack tile + gallery slot on the %d-Pack tier (custom.pack_config custom_image%s)" % (n, "" if n == 3 else "6"),
            "mirrors": "the straight page's clx-pack-us-custom%s" % tag,
            "theme_assets": {"tile": "clx-pack-pl-custom%s.jpg" % tag, "hero": "clx-pack-pl-hero-custom%s.jpg" % tag},
            "finish": {"mode": "make_tiles_custom",
                       "how": "make_tiles.custom_crop (bag top at 22.5%) -> 1024 x 1188 PNG; tile 600 x 696 JPEG q86 <= 120 KB"},
            "qc": {"count": n,
                   "bands": "the wordmark band (~13% of the tile) and the 'Custom Pack' label band (~86%) stay empty and flat after the custom crop",
                   "colour": "per fold, heroqc sampler on the fold's front face vs that colour's __closeup.jpg / __swatch.png",
                   "visual": ["same bag, light, background and position as the anchor",
                              "no text, no CUSTOM, no wordmark"]},
            "retry": ["That stack has [X] folds. Make it again with exactly %s, same bag, same place, same light." % {3: "three", 6: "six"}[n],
                      "Fold [k] must be [Colour] ([hex]) like its attached square; yours is too [blue / grey / red / light]. Keep everything else exactly the same.",
                      "Match the bag, the light and the position of the anchor image exactly."],
        })
    return out


def main():
    ap = argparse.ArgumentParser(description="Build plus_jobs.json + prompts/PL-*.txt")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--offline", action="store_true", help="skip the live custom.pack_config check")
    a = ap.parse_args()

    M = load_measured()
    if not a.offline:
        check_live_pack_config()

    cs = chats(M)
    js = ghost_jobs(M) + pack_jobs(M) + custom_jobs(M)

    used = sorted({c for j in js for c in j["colours_back_to_front"]})
    missing = [c for c in used if c not in M["colours"] or not M["colours"][c]["in_a_pack_preset"]]
    if missing:
        raise SystemExit("build_plus_jobs: no measured reference for " + ", ".join(missing))

    doc = {
        "kit": "celeste-pack-hero-kit",
        "built": BUILT,
        "background": BG,
        "max_files_per_message": CAP,
        "max_attachment_messages_per_day": 18,
        "product": "%s %s (template tc-pack-plus) - the plus-size (1X-4X) pack page, UNLISTED" % (PRODUCT_GID, HANDLE),
        "purpose": ("The pack heroes, Custom Pack bags and the ghost anchors for the plus pack page. This product's "
                    "library has ZERO product-only frames - every photo is on-model - so phase 2 makes the anchors "
                    "first and phase 1 uses them."),
        "phase_order": "phase 2 (PL-GHOST) first, then phase 1 (PL-3PACK, PL-6PACK, PL-CUSTOM). Two zips, two days.",
        "line_ups_from": "custom.pack_config on the product, read %s; tools/build_plus_jobs.py refuses to build if it has changed" % BUILT,
        "colour_hex": {k: {"hex": v["hex"], "source": v["measured_from"],
                           "store_swatch_map": v.get("store_swatch_map", {}).get("hex"),
                           "dE00_map_vs_photo": v.get("store_swatch_map", {}).get("dE00_vs_photo")}
                       for k, v in M["colours"].items() if v["in_a_pack_preset"]},
        "colour_hex_authority": ("refs/celeste/plus/MEASURED.json, measured from the photographs by "
                                 "tools/plus_refs.py. custom.pdp_swatch_hex_map is NOT used: on this product it is "
                                 "3.5 to 27.5 dE00 from the photo on every single colour."),
        "colours_in_no_preset": M["colours_in_no_preset"],
        "site_spec": {
            "product_photos": "2414 x 2800 (ratio 0.862) - 95 media on the plus pack product, all of them on-model",
            "display": "PDP gallery 4:5 with object-fit: cover (about 3.6% trimmed off each side); thumbnails are square",
            "renders": "2:3 prompts come back 1024 x 1536 -> pure crop to 1024 x 1188",
            "tiles": "600 x 696 JPEG q86, progressive, 4:2:0, <= 120 KB (tools/make_tiles.py rules)",
            "never": "never upscale, never detail-transfer, never 'enhance'",
            "theme_assets": "11 tiles clx-pack-pl-<3|6>pack-<slot>.jpg + 11 heroes clx-pack-pl-hero-… + clx-pack-pl-custom<3|6>.jpg and their heroes",
        },
        "claims": {
            "allowed_in_images": "none - no image in this kit contains any text at all",
            "never": [
                "'Flat Tummy Effect' and 'Stay-put, all-day comfort' (they are burnt into two source photos; those frames are excluded from refs/)",
                "the Halara name or mark (a Halara-branded feature card is media #2 of Dawn Brown; it is excluded from refs/)",
                "'1.5x the stretch' / 'perfected through over 50 tests' (unbacked)",
                "'petite, long and tall lengths' - inherited from the source copy; this page sells 7/8 and Full, 1X-4X only",
                "any customer count, rating or review number",
                "True Classic text or branding of any kind",
            ],
            "owner_approval_only": ["Tummy control", "Anti-slip", "Shaping / sculpting outcome claims"],
        },
        "qc": {
            "reuse": "celeste-qty-break/audit/heroqc/ (heroqc_lib Lab + CIEDE2000, refs.robust_colour, qc_measure)",
            "colour_rule": "REGENERATE at >= 6 dE00 from BOTH that colour's close-up and its swatch; NOTE at >= 5 from the nearer one",
            "separation_rule": "two colours in one pack must stay at least as far apart as their photographs are; the tightest pair on this product is Carbon / Mood Indigo at 5.4 dE00",
            "every_image": [
                "no text, letters, logos or marks anywhere (zoom at 100%)",
                "background flat %s" % BG,
                "count = expect_leggings",
                "plus-size proportions, not the straight-size anchor's slim leg",
                "framing inside the central 4:5 window after the finish crop",
            ],
            "max_retries": 2,
        },
        "runbook_delta": [
            "Run like RUNBOOK-FOR-CLAUDE.md, but from plus_jobs.json. PHASE 2 FIRST - phase 1's anchors are phase 2's output.",
            "Progress goes in this zip's tracker.csv. Never edit the straight kit's jobs.json, tracker.csv or retry.json.",
            "Save with __CL.arm(0, '<basename of output>'), then move the file from Downloads to outputs/plus/raw/. NEVER into outputs/raw/: that is the straight kit's phase-1 folder and fit_to_site.py re-crops everything there.",
            "After phase 2, copy the two best finals into refs/celeste/plus/_style-anchors/ and attach them to every phase-1 setup message (chats[].setup_attach_if_present names them). They outrank the straight-size anchor.",
            "ChatGPT never renders text. Every word, number, line, icon and measurement on these pages is drawn locally in headless Chromium afterwards.",
            "Never upload, publish or change anything on the store.",
        ],
        "chats": cs,
        "jobs": js,
    }

    n_att = sum(1 for c in cs if c.get("setup_attach")) + sum(1 for j in js if j.get("attach"))
    print("chats %d | jobs %d | messages %d | messages with attachments %d (cap ~18/day)"
          % (len(cs), len(js), len(cs) + len(js), n_att))
    for ph in (2, 1):
        pj = [j for j in js if j["phase"] == ph]
        pc = [c for c in cs if c["phase"] == ph]
        pa = sum(1 for c in pc if c.get("setup_attach")) + sum(1 for j in pj if j.get("attach"))
        print("  phase %d: %d chats, %d jobs, %d messages, %d with attachments"
              % (ph, len(pc), len(pj), len(pc) + len(pj), pa))
        for j in pj:
            over = len(j["attach"]) > doc["max_files_per_message"]
            print("     %-14s %-26s %d leggings, %d files%s" % (j["job"], j["pack"][:26], j["expect_leggings"], len(j["attach"]), "  <-- OVER CAP" if over else ""))
    for c in cs:
        if len(c["setup_attach"]) > doc["max_files_per_message"]:
            raise SystemExit("build_plus_jobs: %s setup attaches %d files, cap is %d"
                             % (c["chat"], len(c["setup_attach"]), doc["max_files_per_message"]))
    for j in js:
        if len(j["attach"]) > doc["max_files_per_message"]:
            raise SystemExit("build_plus_jobs: %s attaches %d files, cap is %d"
                             % (j["job"], len(j["attach"]), doc["max_files_per_message"]))

    if not a.write:
        print("\nDRY RUN - nothing written. Re-run with --write.")
        return 0

    with open(os.path.join(KIT, "plus_jobs.json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    pdir = os.path.join(KIT, "prompts")
    os.makedirs(pdir, exist_ok=True)
    written = 0
    for c in cs:
        with open(os.path.join(KIT, c["setup_prompt_file"]), "w", encoding="utf-8") as fh:
            fh.write(c["setup_prompt"] + "\n")
        written += 1
    for j in js:
        with open(os.path.join(KIT, j["prompt_file"]), "w", encoding="utf-8") as fh:
            fh.write(j["prompt"] + "\n")
        written += 1
    print("\nwrote plus_jobs.json and %d prompt files" % written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
