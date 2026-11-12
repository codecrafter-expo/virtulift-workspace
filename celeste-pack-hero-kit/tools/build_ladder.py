"""Build the FULL pack ladder for the straight UltraSculpt pack page: Singles + 2/3/4/5/6-pack.

What this produces
------------------
    prompts/LD-*.txt      every message, already written out
    ladder_jobs.json      chats + jobs in the kit's standard shape (make_kit_zip.py reads it)
    tracker-ladder.csv    the run order, with a -SETUP row at the head of each chat

Why a builder and not 60 hand-written files: the geometry sentence, the colour-provenance suffix and
the "ONE single image" wording are what make the renders consistent. Written by hand 60 times they
drift, and a drifted prompt is only visible as a bad image hours later.

Every hex comes from refs/celeste/ultrasculpt/MEASURED.json - measured off the garment body in the
product's own front frame (tools/us_refs.py). NEVER from custom.pdp_swatch_hex_map.

Geometry
--------
Measured from True Classic: 3-pack 27%/21%/4% spanning 70%, 6-pack 22%/12%/3% spanning 82%,
10-pack 14%/7.5%/2% spanning 82%. Those three fit span = width + (N-1) * step exactly, so 2, 4 and
5-pack are interpolated on the same curve. True Classic sells no 2/4/5-pack to measure - this is the
documented interpolation, not a measurement, and it is flagged as such in the jobs file.

Run
---
    python tools/build_ladder.py            # dry run: print the plan and the message maths
    python tools/build_ladder.py --write    # write prompts/, ladder_jobs.json, tracker-ladder.csv
"""
import argparse
import csv
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, "C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/heroqc")

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEASURED = os.path.join(KIT, "refs", "celeste", "ultrasculpt", "MEASURED.json")
PROMPTS = os.path.join(KIT, "prompts")
REFS = "refs/celeste/ultrasculpt"
ANCHORS = "refs/celeste/_style-anchors"
TC = "refs/true-classic"
BG = "#DEDDDB"
PRODUCT = "ultrasculpt"

# ---------------------------------------------------------------- geometry
# width / step-right / step-down / span, all as a share of the image width (height for step-down).
# "measured" entries come from True Classic's own tiles; "interpolated" sit on the same
# span = width + (N-1) * step curve.
GEOM = {
    1: {"w": 34.0, "step": 0.0,  "down": 0.0, "span": 34.0, "src": "measured (single, centred)"},
    2: {"w": 34.0, "step": 27.0, "down": 5.0, "span": 61.0, "src": "interpolated"},
    3: {"w": 27.0, "step": 21.0, "down": 4.0, "span": 70.0, "src": "measured on TC's chino 3-pack"},
    4: {"w": 25.0, "step": 18.0, "down": 4.0, "span": 79.0, "src": "interpolated"},
    5: {"w": 23.0, "step": 14.5, "down": 3.0, "span": 81.0, "src": "interpolated"},
    6: {"w": 22.0, "step": 12.0, "down": 3.0, "span": 82.0, "src": "measured on TC's 6-pack"},
}


def overlap_phrase(n):
    g = GEOM[n]
    if n == 1:
        return ""
    covered = 1.0 - g["step"] / g["w"]
    if n == 2:
        return "covers only about a fifth of the legging behind it, so the back one stays mostly visible"
    if covered < 0.3:
        return "covers only about a quarter of the legging behind it, so the rear leggings stay mostly visible"
    if covered < 0.45:
        return "covers roughly a third of the legging behind it"
    return "covers roughly half of the legging behind it"


# ---------------------------------------------------------------- the bundle matrix
# Slot roles are True Classic's, cast with Celeste's colours. Carbon photographs as a deep navy so
# it plays TC's Navy; Almond Milk plays TC's White. "Top Seller" is backed by units sold since
# 2025-10-01 (Black 9, Mood Indigo 3, Hot Fudge 2, Volcanic Ash 1 of 16).
# 3-pack and 6-pack are the line-ups ALREADY LIVE in snippets/clx-pack.liquid - kept identical so a
# rebuild refreshes the pixels without changing a single preset.
BUNDLES = {
    2: [
        ("Top Seller", ["Black", "Mood Indigo"], "TC 'Top Seller', the two best sellers by units"),
        ("All Black", ["Black", "Black"], "TC 'All Black'"),
        ("Classic", ["Black", "Carbon"], "TC 'Classic' black/navy"),
        ("Core", ["Black", "Almond Milk"], "TC 'Core' dark + light neutral"),
        ("Earth", ["Hot Fudge", "Dawn Brown"], "Celeste-only earth tones"),
    ],
    3: [
        ("Top Seller", ["Black", "Mood Indigo", "Hot Fudge"], "LIVE line-up, unchanged"),
        ("All Black", ["Black", "Black", "Black"], "LIVE line-up, unchanged"),
        ("Core", ["Black", "Volcanic Ash", "Almond Milk"], "LIVE line-up, unchanged"),
        ("Stealth", ["Black", "Carbon", "Deep Woodland Green"], "LIVE line-up, unchanged"),
        ("Classic", ["Black", "Carbon", "Almond Milk"], "LIVE line-up, unchanged"),
        ("Earth", ["Hot Fudge", "Dawn Brown", "Almond Milk"], "LIVE line-up, unchanged"),
    ],
    4: [
        ("Top Seller", ["Black", "Mood Indigo", "Hot Fudge", "Volcanic Ash"], "the four best sellers by units"),
        ("All Black", ["Black"] * 4, "TC 'All Black'"),
        ("Classic", ["Black", "Black", "Carbon", "Carbon"], "TC 2+2"),
        ("Core", ["Black", "Carbon", "Volcanic Ash", "Almond Milk"], "dark to light neutral run"),
        ("Earth", ["Chocolate Torte", "Hot Fudge", "Dawn Brown", "Almond Milk"], "Celeste-only earth tones, dark to light"),
    ],
    5: [
        ("Top Seller", ["Black", "Mood Indigo", "Hot Fudge", "Volcanic Ash", "Carbon"], "the five best sellers by units"),
        ("All Black", ["Black"] * 5, "TC 'All Black'"),
        ("Classic", ["Black", "Black", "Carbon", "Carbon", "Almond Milk"], "TC 2+2+1"),
        ("Staple", ["Black", "Carbon", "Mood Indigo", "Volcanic Ash", "Almond Milk"], "five different, dark to light"),
        ("Earth", ["Chocolate Torte", "Hot Fudge", "Thick Earthy Brown", "Dawn Brown", "Almond Milk"], "Celeste-only earth tones, dark to light"),
    ],
}

# ---------------------------------------------------------------- the Amazon 6-Pack set
# The 6-Pack is NOT built from the store's palette. It reproduces the sixteen colourways on the
# Amazon 6-pack listing (B0DHG8KP5L), sampled out of the variant-grid screenshots - see
# AMAZON-6PACK-COLOURS.md for the method and its limits.
#
# Each colour is (name, hex, confidence):
#   "sampled"   measured off the tile with the heroqc trimmed-mean sampler
#   "repeat"    the sampler could not separate adjacent identical darks; the tile does show a
#               repeated garment there, so the neighbour's value is reused
#   "estimated" read by eye from the 3x upscale because the sampled run was a shadow artifact.
#               THESE ARE THE ONES TO CORRECT FIRST if the owner supplies the real names.
#
# There is no reference PHOTOGRAPH for any of these, so the prompts invert the usual rule: the hex
# becomes the truth and nothing is attached per colour. The colour gate loosens accordingly.
S, R, E = "sampled", "repeat", "estimated"
AMZ_6PACK = [
    ("Amazon 01", [("Black", "#1B1B1B", S), ("Black", "#1F1E21", S), ("Navy", "#3C4562", S),
                   ("Brown", "#4B3B3B", S), ("Cassis", "#3E1324", S), ("Army Green", "#555A4B", S)],
     "the one named variant: black, black, navy, brown, army Green, cassis - all six re-sampled"),
    ("Amazon 02", [("Black", "#171717", S), ("Grey", "#535465", S), ("Periwinkle", "#8691B9", S),
                   ("Crimson", "#73273D", S), ("Brown", "#503D40", S), ("Olive", "#575B4D", S)], ""),
    ("Amazon 03", [("Black", "#1C1C1C", S), ("Black", "#1C1C1C", R), ("Black", "#1C1C1C", R),
                   ("Grey", "#504F54", S), ("Dark Olive", "#444736", S), ("Camo Olive", "#1A1B12", S)], ""),
    ("Amazon 04", [("Black", "#1B1B1B", S), ("Black", "#1E1E1E", S), ("Black", "#252525", S),
                   ("Grey", "#757277", S), ("Dark Maroon", "#4C3D40", S), ("Burgundy", "#3E182A", S)],
     "re-sampled 2026-11-11 per-column: grey and maroon are 20 dE00 apart, not 0.8"),
    ("Amazon 06", [("Black", "#1B1B1B", S), ("Black", "#1F1F1F", S), ("Black", "#252525", S),
                   ("Black", "#2B2B2B", S), ("Grey", "#7C7980", S), ("Light Grey", "#AFACB6", S)],
     "re-sampled: FOUR blacks then two greys - there is no charcoal/dark-grey pair"),
    ("Amazon 07", [("Black", "#171717", S), ("Grey", "#535566", S), ("Wine", "#823950", S),
                   ("Red", "#BF545A", S), ("Olive", "#58594A", S), ("Dark Olive", "#383A2E", S)], ""),
    ("Amazon 08", [("Black", "#191919", S), ("Black", "#191919", R), ("Grey", "#6A686E", S),
                   ("Grey", "#6A686E", R), ("Blue", "#444E6D", S), ("Navy", "#1F2B4F", S)], ""),
    ("Amazon 09", [("Black", "#1D1C1E", S), ("Grey", "#6D6C71", S), ("Light Blue", "#AFCAE9", S),
                   ("Pink", "#FDA6D3", S), ("Mint", "#A1D8C8", S), ("Teal", "#2E6051", S)], ""),
    ("Amazon 11", [("Black", "#1B1B1B", S), ("Grey", "#6B676F", S), ("Navy", "#3D4867", S),
                   ("Periwinkle", "#8A94BF", S), ("Red", "#BE525A", S), ("Sage", "#A0B99A", S)],
     "re-sampled: a navy sits between the grey and the periwinkle"),
    ("Amazon 12", [("Black", "#181818", S), ("Black", "#181818", R), ("Black", "#181818", R),
                   ("Pink", "#F57187", S), ("Teal", "#347187", S), ("Teal Grey", "#516A74", S)], ""),
    ("Amazon 13", [("Black", "#181818", S)] * 6, "the all-black tile"),
    ("Amazon 14", [("Black", "#1B1B1B", S), ("Grey", "#6C6871", S), ("Navy", "#3F4D6A", S),
                   ("Rose Pink", "#C699A8", S), ("Teal Green", "#5D7880", S), ("Periwinkle", "#8F9AC3", S)],
     "re-sampled: the first pass missed a rose pink and a teal green entirely"),
    ("Amazon 15", [("Black", "#1B1B1B", S), ("Black", "#1F1F1F", S), ("Black", "#282828", S),
                   ("Grey", "#75747A", S), ("Navy", "#424E70", S), ("Dark Brown", "#4A3D3D", S)],
     "re-sampled: the navy is a real blue, not the brown the first pass returned"),
    ("Amazon 16", [("Black", "#1A1A1A", S), ("Black", "#1E1E20", S), ("Grey", "#6D6B6B", S),
                   ("Navy", "#484F70", S), ("Bright Blue", "#3A81F0", S), ("Pink", "#E1568C", S)],
     "re-sampled: one navy + one bright blue + ONE pink, not two blues and two pinks"),
]

# A chat longer than this saturates colour (the runbook's "two drifts in a row = new chat" rule),
# so a pack size with more bundles than this is split across lettered chats.
BUNDLES_PER_CHAT = 8

# The Custom Pack tile: one generic folded-stack-in-a-bag image per tier. True Classic makes NO
# image per custom colour combination - the builder's slots show single-colour photos instead.
CUSTOM_TIERS = [2, 3, 4, 5, 6]
CUSTOM_STACK = {2: ["Almond Milk", "Black"],
                3: ["Almond Milk", "Hot Fudge", "Black"],
                4: ["Almond Milk", "Hot Fudge", "Mood Indigo", "Black"],
                5: ["Almond Milk", "Buckskin", "Hot Fudge", "Mood Indigo", "Black"],
                6: ["Almond Milk", "Buckskin", "Dawn Brown", "Hot Fudge", "Mood Indigo", "Black"]}

SINGLES_PER_CHAT = 8     # keeps a chat short enough that colour does not saturate


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


# ---------------------------------------------------------------- prompt text
GARMENT = ("Celeste L'Amour UltraSculpt High-Rise Pocket Legging - women's high-rise training "
           "leggings: a wide, smooth, high-rise waistband sitting at the natural waist; one side "
           "pocket on the outer thigh of each leg (two pockets, both visible from the front); no "
           "front seam - the front is smooth; a skinny fit that tapers to the ankle; full length. "
           "Fabric is smooth, opaque nylon/elastane with a soft matte-to-satin sheen and gentle "
           "compression contours.")


def setup_text(title, body_note):
    return """Follow these rules for EVERY image I ask for in this chat only (do not save them to memory). They define one consistent product-photo style. I will ask for one image per message.

CELESTE STYLE ANCHORS (attached): these show exactly how a single legging must look - an invisible-mannequin ("ghost mannequin") product shot, front view, upright, full length, on plain light grey. Copy that presentation and fabric rendering. Do not copy their colour unless I ask for it.

TRUE CLASSIC REFERENCES (attached): use them ONLY for the layout and the look - the background tone, the soft even light, the invisible-mannequin presentation, the diagonal back-left-to-front-right cascade, the spacing and the margins. NEVER copy their garments (they are shirts and chinos), their colours, labels, text, logo or branding. The garment in every image is the Celeste legging shown in the Celeste style anchors.

PRODUCT: %s

PRESENTATION: every legging is shown front-on, upright and three-dimensional as if worn by an invisible body - waistband at the top, both legs straight down and slightly apart, the whole garment visible from waistband to ankle cuff. No person, no skin, no visible mannequin, no hanger, no feet, no shoes. Every legging in an image is the SAME size, shape and pose - only the colour changes.

BACKGROUND: seamless, perfectly flat warm light grey %s from edge to edge. No gradient, no vignette, no floor line, no props.

LIGHT: soft, even, diffused studio light with a gentle key from the upper right, so each legging casts a faint, soft shadow onto the legging behind it. Clean fabric: no wrinkles, lint or stray threads.

CANVAS: portrait 2:3 (1024 x 1536). Keep the group centred: leave about 24%% empty background above it and about 24%% below it, and keep it within the central 85%% of the width. The image will be cropped to the shape of my other product photos (2414 x 2800) and shown in 4:5 frames, so nothing may sit near any edge.

COLOUR: match every colour to the Celeste photo attached for it. The hex code is a guide; the photo is the truth. Colours must not drift toward each other or toward the colours of earlier images in this chat.

NEVER add text, logos, labels, size tags, price tags, watermarks, badges, borders, people, or extra garments. Every reply must be ONE single image - never a collage, a grid, or several options. %s Reply "Ready" and wait for my first pack.""" % (GARMENT, BG, body_note)


CUSTOM_SETUP = """Follow these rules for every image in this chat only (do not save them to memory). I will ask for one image per message.

TRUE CLASSIC REFERENCE (attached): their "Custom Pack" tile. Use it ONLY for the idea and the look - a neat folded stack inside a clear poly bag, centred on flat light grey, soft studio light. NEVER copy its text, logo, wordmark, the word CUSTOM, or its shirts: my garments are folded women's leggings and my images contain NO text at all.

STYLE: studio product photo, portrait 2:3 (1024 x 1536), seamless flat warm light grey background %s. Leggings folded into crisp rectangles and stacked squarely, inside a clear, slightly glossy resealable poly bag with soft natural reflections on the plastic and a gentle shadow under the bag. The stack fills about 70%% of the image width, centred, slightly below the middle; leave about 28%% empty background above it (for a logo added later) and about 27%% below it (for a caption added later), and keep it within the central 80%% of the width - the image will be cropped to the shape of my other product photos (2414 x 2800).

NEVER add text, letters, logos, labels, price tags, watermarks, props or people. ONE single image per reply, never a collage. Reply "Ready" and wait.""" % BG


def pack_prompt(job_id, n, name, colours, hexes, attached_now, first_is_anchor):
    g = GEOM[n]
    word = {2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE", 6: "SIX"}[n]
    lead = ("[%s] %d-Pack %s - make ONE single image (not a collage, not a grid, not several options).\n"
            % (job_id, n, name))
    if n == 2:
        geo = ("Exactly %s leggings in a staggered diagonal row, like the True Classic pants reference: "
               "legging 1 at the back, furthest left and highest; legging 2 at the front, about %.0f%% of "
               "the image width further right and about %.0f%% of the image height lower, fully visible. "
               "Each legging is about %.0f%% of the image width wide and %s. The whole group spans about "
               "%.0f%% of the image width.\n"
               % (word, g["step"], g["down"], g["w"], overlap_phrase(n), g["span"]))
    else:
        geo = ("Exactly %s leggings in a staggered diagonal row, like the True Classic pants reference: "
               "legging 1 at the back, furthest left and highest; each next legging sits in front of the "
               "previous one, about %.1f%% of the image width further right and about %.0f%% of the image "
               "height lower. Each legging is about %.0f%% of the image width wide, so each %s; the %dth "
               "legging (front) is fully visible. The whole group spans about %.0f%% of the image width.\n"
               % (word, g["step"], g["down"], g["w"], overlap_phrase(n), n, g["span"]))
    lines = ["Colours from back (left) to front (right):"]
    for i, c in enumerate(colours, 1):
        if c == "Black" and first_is_anchor:
            prov = "the Celeste style anchor attached at the start of this chat"
        elif c in attached_now:
            prov = "Celeste photo(s) attached in THIS message"
        else:
            prov = "Celeste photo(s) attached earlier in this chat"
        lines.append("%d. %s (%s) - %s" % (i, c, hexes[c], prov))
    tail = ("Background %s, flat. Follow every rule from the start of this chat. Exactly %s leggings, "
            "nothing else, no text." % (BG, word.lower()))
    return lead + geo + "\n".join(lines) + "\n" + tail + "\n"


def single_prompt(job_id, colour, hexc, is_anchor):
    prov = ("the Celeste style anchor attached at the start of this chat" if is_anchor
            else "match the Celeste photo(s) attached in THIS message exactly")
    return ("[%s] ONE single legging, centred, front view, in the style of the Celeste style anchors, "
            "same canvas, background %s and margins as the rules. Colour: %s (%s) - %s. "
            "One image, no text.\n" % (job_id, BG, colour, hexc, prov))


def custom_prompt(job_id, n, stack, hexes):
    names = ", ".join("%s (%s)" % (c, hexes[c]) for c in stack)
    return ("[%s] Custom Pack tile for the %d-Pack of the UltraSculpt High-Rise Pocket Legging - make "
            "ONE single image. A stack of %d folded leggings in these colours from bottom to top: %s - "
            "match the attached Celeste colour photos (colours attached earlier in this chat still "
            "apply). Inside the clear poly bag, exactly as the rules say. No text anywhere.\n"
            % (job_id, n, n, names))


def amz_pack_prompt(job_id, n, label, colours):
    """6-Pack prompt for an Amazon colourway: no reference photo exists, so the hex is the truth."""
    g = GEOM[n]
    lead = ("[%s] 6-Pack %s - make ONE single image (not a collage, not a grid, not several options).\n"
            % (job_id, label))
    geo = ("Exactly SIX leggings in a staggered diagonal row, like the True Classic pants reference: "
           "legging 1 at the back, furthest left and highest; each next legging sits in front of the "
           "previous one, about %.1f%% of the image width further right and about %.0f%% of the image "
           "height lower. Each legging is about %.0f%% of the image width wide, so each %s; the 6th "
           "legging (front) is fully visible. The whole group spans about %.0f%% of the image width.\n"
           % (g["step"], g["down"], g["w"], overlap_phrase(n), g["span"]))
    lines = ["Colours from back (left) to front (right). There is NO photo for these colours - "
             "render each hex exactly as given, as a solid even garment colour:"]
    for i, (cname, chex, _conf) in enumerate(colours, 1):
        lines.append("%d. %s - exactly %s" % (i, cname, chex))
    tail = ("Background %s, flat. Follow every rule from the start of this chat. Exactly six leggings, "
            "nothing else, no text. Do not let any colour drift toward the colours of earlier images "
            "in this chat." % BG)
    return lead + geo + "\n".join(lines) + "\n" + tail + "\n"


def refs_for(colour, measured):
    """The reference files to attach for a colour, in preference order."""
    rec = measured["colours"].get(colour) or {}
    files = rec.get("files") or {}
    out = []
    for kind in ("front", "closeup", "swatch"):
        f = files.get(kind)
        if f:
            out.append("%s/%s" % (REFS, f.split("  ")[0]))
    return out[:2] if out else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    m = json.load(open(MEASURED, encoding="utf-8"))
    hexes = {c: (r.get("hex") or "#000000") for c, r in m["colours"].items()}
    all_colours = list(m["colours"].keys())

    anchors = ["%s/ultrasculpt-black-ghost.png" % ANCHORS,
               "%s/ultrasculpt-deep-woodland-green-ghost.jpg" % ANCHORS]
    tc_pack = ["%s/tc-pants-3pack-cascade.jpg" % TC, "%s/tc-3pack-top-seller.jpg" % TC]
    tc_six = ["%s/tc-pants-3pack-cascade.jpg" % TC, "%s/tc-6pack-the-staple.jpg" % TC]

    chats, jobs = [], []

    # ---------------- Singles ----------------
    groups = [all_colours[i:i + SINGLES_PER_CHAT] for i in range(0, len(all_colours), SINGLES_PER_CHAT)]
    for gi, grp in enumerate(groups, 1):
        chat = "LD-SINGLE-%s" % chr(64 + gi)
        chats.append({"chat": chat, "product": PRODUCT, "pack_size": 1,
                      "title": "Celeste UltraSculpt Singles %d of %d" % (gi, len(groups)),
                      "setup_prompt_file": "prompts/%s__00-setup.txt" % chat,
                      "setup_attach": anchors,
                      "setup_prompt": setup_text(chat, "This chat is for SINGLE-legging product shots."),
                      "phase": 1})
        for ci, colour in enumerate(grp, 1):
            jid = "%s-%02d" % (chat, ci)
            is_anchor = (colour == "Black")
            att = [] if is_anchor else refs_for(colour, m)
            jobs.append({"job": jid, "chat": chat, "phase": 1, "product": PRODUCT, "pack_size": 1,
                         "pack": "Single - %s" % colour,
                         "colours_back_to_front": [colour],
                         "attach": att,
                         "prompt_file": "prompts/%s.txt" % jid,
                         "prompt": single_prompt(jid, colour, hexes[colour], is_anchor),
                         "output": "outputs/ladder/raw/celeste-%s-single-%s.png" % (PRODUCT, slug(colour)),
                         "final": "outputs/ladder/final/celeste-%s-single-%s.png" % (PRODUCT, slug(colour)),
                         "expect_leggings": 1,
                         "kind": "single ghost legging",
                         "fills": "the Singles tier photo and the bundle-slot photo for %s" % colour,
                         "hex": hexes[colour],
                         "geometry": GEOM[1],
                         "qc": {"count": 1,
                                "colour": "sampler vs %s; REGENERATE at >= 6 dE00, NOTE at >= 5" % (att or "the style anchor"),
                                "visual": ["no person, skin, hanger or mannequin",
                                           "two side pockets, smooth front, wide high-rise waistband",
                                           "flat %s background edge to edge" % BG,
                                           "no text, no logo, no badge"]},
                         "retry": [
                             "You returned several pictures in one. I need ONE single image: one legging, centred.",
                             "The colour is too [light/dark/warm/blue/grey]: %s is %s, like the attached photo. Keep everything else exactly the same and fix only the colour." % (colour, hexes[colour]),
                             "There is a person / skin / a hanger / a mannequin in the image. Show the legging alone, floating as a product-only shot, nothing else.",
                             "Remove every letter, word, label, badge and logo. The image must contain no text at all."]})

    # ---------------- 2 / 3 / 4 / 5 / 6-pack ----------------
    for n in (2, 3, 4, 5):
        allb = BUNDLES[n]
        parts = [allb[i:i + BUNDLES_PER_CHAT] for i in range(0, len(allb), BUNDLES_PER_CHAT)]
        for pi, part in enumerate(parts, 1):
            chat = "LD-%dPACK" % n if len(parts) == 1 else "LD-%dPACK-%s" % (n, chr(64 + pi))
            chats.append({"chat": chat, "product": PRODUCT, "pack_size": n,
                          "title": "Celeste UltraSculpt %d-Pack heroes%s"
                                   % (n, "" if len(parts) == 1 else " %d of %d" % (pi, len(parts))),
                          "setup_prompt_file": "prompts/%s__00-setup.txt" % chat,
                          "setup_attach": anchors + (tc_six if n >= 5 else tc_pack),
                          "setup_prompt": setup_text(chat, "This chat is for %d-Pack hero images." % n),
                          "phase": 1})
            seen = set()
            for bi, (name, colours, mirrors) in enumerate(part, 1):
                jid = "%s-%02d" % (chat, bi)
                new = [c for c in dict.fromkeys(colours) if c not in seen and c != "Black"]
                att = []
                for c in new:
                    att += refs_for(c, m)
                seen.update(new)
                seen.add("Black")
                jobs.append({"job": jid, "chat": chat, "phase": 1, "product": PRODUCT, "pack_size": n,
                             "pack": "%d-Pack %s" % (n, name),
                             "colours_back_to_front": colours,
                             "attach": att,
                             "prompt_file": "prompts/%s.txt" % jid,
                             "prompt": pack_prompt(jid, n, name, colours, hexes, set(new), True),
                             "output": "outputs/ladder/raw/celeste-%s-%dpack-%s.png" % (PRODUCT, n, slug(name)),
                             "final": "outputs/ladder/final/celeste-%s-%dpack-%s.png" % (PRODUCT, n, slug(name)),
                             "expect_leggings": n,
                             "kind": "pack hero",
                             "fills": "the %d-Pack tile and its gallery hero" % n,
                             "mirrors": mirrors,
                             "hexes": {c: hexes[c] for c in dict.fromkeys(colours)},
                             "geometry": GEOM[n],
                             "qc": {"count": n,
                                    "order": "back-left to front-right must read %s" % ", ".join(colours),
                                    "colour": "sampler per legging vs its ref; REGENERATE at >= 6 dE00",
                                    "visual": ["exactly %d leggings, nothing else" % n,
                                               "the Celeste legging, NOT a True Classic shirt or chino",
                                               "flat %s background edge to edge" % BG,
                                               "bottom 15%% clear (the tile's Customize bar covers it)",
                                               "no text, no logo, no badge"]},
                             "retry": [
                                 "You returned several pictures in one. I need ONE single image: exactly %d leggings in one cascade." % n,
                                 "That has the wrong number of leggings. Make it again with exactly %d leggings, nothing else." % n,
                                 "You drew a shirt/chino from the True Classic reference. The garment must be the Celeste legging from the style anchors; the True Classic photos are only for layout, background and light.",
                                 "Legging [k] must be [Colour] ([hex]) like its attached Celeste photo; yours is too [blue/purple/light/warm]. Keep everything else exactly the same and fix that colour.",
                                 "The background must be one flat warm light grey %s from edge to edge: no gradient, vignette or floor line." % BG,
                                 "Remove every letter, word, label and logo. The image must contain no text at all."]})

    # ---------------- 6-Pack: the Amazon colourways ----------------
    n = 6
    parts = [AMZ_6PACK[i:i + BUNDLES_PER_CHAT] for i in range(0, len(AMZ_6PACK), BUNDLES_PER_CHAT)]
    for pi, part in enumerate(parts, 1):
        chat = "LD-6PACK-%s" % chr(64 + pi)
        chats.append({"chat": chat, "product": PRODUCT, "pack_size": n,
                      "title": "Celeste UltraSculpt 6-Pack heroes (Amazon colourways) %d of %d"
                               % (pi, len(parts)),
                      "setup_prompt_file": "prompts/%s__00-setup.txt" % chat,
                      "setup_attach": anchors + tc_six,
                      "setup_prompt": setup_text(chat,
                          "This chat is for 6-Pack hero images. In this chat the HEX IS THE TRUTH: "
                          "I will give each colour as a hex and there is no photo for it. The Celeste "
                          "style anchors are for the GARMENT only - its shape, waistband, pockets and "
                          "taper - never for its colour."),
                      "phase": 1})
        for bi, (label, cols, note) in enumerate(part, 1):
            jid = "%s-%02d" % (chat, bi)
            jobs.append({"job": jid, "chat": chat, "phase": 1, "product": PRODUCT, "pack_size": n,
                         "pack": "6-Pack %s" % label,
                         "colours_back_to_front": [c[0] for c in cols],
                         "hexes": [{"name": c[0], "hex": c[1], "confidence": c[2]} for c in cols],
                         "attach": [],
                         "prompt_file": "prompts/%s.txt" % jid,
                         "prompt": amz_pack_prompt(jid, n, label, cols),
                         "output": "outputs/ladder/raw/celeste-%s-6pack-%s.png" % (PRODUCT, slug(label)),
                         "final": "outputs/ladder/final/celeste-%s-6pack-%s.png" % (PRODUCT, slug(label)),
                         "expect_leggings": n,
                         "kind": "pack hero (Amazon colourway)",
                         "fills": "the 6-Pack tile and its gallery hero",
                         "mirrors": note or "Amazon 6-pack listing B0DHG8KP5L, sampled from the variant grid",
                         "colour_source": "AMAZON thumbnail sample - NOT a Celeste colour and NOT a photograph",
                         "geometry": GEOM[n],
                         "qc": {"count": n,
                                "order": "back-left to front-right must read %s"
                                         % ", ".join(c[0] for c in cols),
                                "colour": "LOOSENED GATE: no reference photo exists. Check each legging "
                                          "reads as the right colour FAMILY in the right order. The usual "
                                          "6 dE00 per-legging check does not apply - see "
                                          "AMAZON-6PACK-COLOURS.md.",
                                "visual": ["exactly 6 leggings, nothing else",
                                           "the Celeste legging shape, NOT a True Classic shirt or chino",
                                           "flat %s background edge to edge" % BG,
                                           "bottom 15%% clear (the tile's Customize bar covers it)",
                                           "no text, no logo, no badge"]},
                         "retry": [
                             "You returned several pictures in one. I need ONE single image: exactly 6 leggings in one cascade.",
                             "That has the wrong number of leggings. Make it again with exactly 6 leggings, nothing else.",
                             "You drew a shirt/chino from the True Classic reference. The garment must be the Celeste legging from the style anchors; the True Classic photos are only for layout, background and light.",
                             "Legging [k] must be exactly [hex]. Keep everything else the same and fix only that colour.",
                             "The background must be one flat warm light grey %s from edge to edge: no gradient, vignette or floor line." % BG,
                             "Remove every letter, word, label and logo. The image must contain no text at all."]})

    # ---------------- Custom Pack tiles ----------------
    chat = "LD-CUSTOM"
    stack_colours = list(dict.fromkeys(sum((CUSTOM_STACK[n] for n in CUSTOM_TIERS), [])))
    setup_attach = ["%s/tc-custom-pack-tile.png" % TC]
    for c in stack_colours:
        if c != "Black":
            setup_attach += refs_for(c, m)[:1]
    chats.append({"chat": chat, "product": PRODUCT, "pack_size": 0,
                  "title": "Celeste UltraSculpt Custom Pack tiles",
                  "setup_prompt_file": "prompts/%s__00-setup.txt" % chat,
                  "setup_attach": setup_attach, "setup_prompt": CUSTOM_SETUP, "phase": 1})
    for n in CUSTOM_TIERS:
        jid = "%s-%02d" % (chat, n)
        jobs.append({"job": jid, "chat": chat, "phase": 1, "product": PRODUCT, "pack_size": n,
                     "pack": "Custom Pack tile - %d-Pack" % n,
                     "colours_back_to_front": CUSTOM_STACK[n],
                     "attach": [],
                     "prompt_file": "prompts/%s.txt" % jid,
                     "prompt": custom_prompt(jid, n, CUSTOM_STACK[n], hexes),
                     "output": "outputs/ladder/raw/celeste-%s-custom-%d.png" % (PRODUCT, n),
                     "final": "outputs/ladder/final/celeste-%s-custom-%d.png" % (PRODUCT, n),
                     "expect_leggings": n,
                     "kind": "custom pack tile",
                     "fills": "the Customize tile for the %d-Pack tier" % n,
                     "mirrors": "TC's one generic Custom Pack tile - TC makes NO image per combination",
                     "geometry": {"stack_width": 70, "top_clear": 28, "bottom_clear": 27},
                     "qc": {"count": n,
                            "visual": ["a folded stack inside a clear poly bag",
                                       "NO text anywhere - the wordmark and caption are drawn later",
                                       "flat %s background" % BG,
                                       "top of the bag near 22.5%% of the height"]},
                     "retry": [
                         "You returned several pictures in one. I need ONE single image of one folded stack in one bag.",
                         "Remove every letter, word, logo and wordmark. The image must contain no text at all.",
                         "The bag is too large for the frame: leave about 28%% empty above it and 27%% below it."]})

    # ---------------- report ----------------
    att_msgs = sum(1 for j in jobs if j["attach"]) + len([c for c in chats if c["setup_attach"]])
    print("chats: %d   jobs: %d" % (len(chats), len(jobs)))
    by = {}
    for j in jobs:
        by.setdefault(j["pack_size"], []).append(j)
    for k in sorted(by):
        label = "Singles" if k == 1 else ("Custom" if k == 0 else "%d-Pack" % k)
        print("  %-10s %2d images" % (label, len(by[k])))
    print("messages with attachments: %d  (ChatGPT Plus allows about 18 a day -> %d days)"
          % (att_msgs, (att_msgs + 17) // 18))
    # Guard: two adjacent Amazon colours sampling within 3 dE00 would render as one garment.
    # That is the sampler failing to separate overlapping garments, not a real repeat - it is
    # exactly where the owner's real colour names are needed.
    try:
        import heroqc_lib as _L
        dupes = []
        for j in jobs:
            hx = j.get("hexes")
            if not isinstance(hx, list):
                continue
            for p1, p2 in zip(hx, hx[1:]):
                if p1["name"] == p2["name"]:
                    continue
                de = _L.de2000(_L.srgb_to_lab(np.array(_L.hex_rgb(p1["hex"]), dtype=float)),
                               _L.srgb_to_lab(np.array(_L.hex_rgb(p2["hex"]), dtype=float)))
                if de < 3.0:
                    dupes.append((j["job"], p1["name"], p2["name"], round(float(de), 1)))
        if dupes:
            print("")
            print("NEAR-DUPLICATE adjacent colours (%d) - these need the real Amazon names:" % len(dupes))
            for d_ in dupes:
                print("  %-16s %s / %s  (%.1f dE00)" % d_)
    except Exception as _e:
        print("(adjacent-colour check skipped: %s)" % _e)

    missing = [j["job"] for j in jobs
               if j["pack_size"] not in (0,) and not j["attach"] and "Black" not in j["colours_back_to_front"]]
    if missing:
        print("WARNING - jobs with no attachment and no anchor colour: %s" % missing)

    if not a.write:
        print("\ndry run - nothing written. Add --write.")
        return

    os.makedirs(PROMPTS, exist_ok=True)
    for c in chats:
        open(os.path.join(KIT, c["setup_prompt_file"]), "w", encoding="utf-8").write(c["setup_prompt"])
    for j in jobs:
        open(os.path.join(KIT, j["prompt_file"]), "w", encoding="utf-8").write(j["prompt"])

    out = {"kit": "celeste-pack-hero-kit", "built": "2026-11-11", "background": BG,
           "max_files_per_message": 8,
           "_what": "The FULL pack ladder for the straight UltraSculpt pack page: Singles + 2/3/4/5/6-pack + Custom tiles.",
           "_hexes": "measured off the garment body in each colour's own front frame (tools/us_refs.py -> MEASURED.json)",
           "_geometry": {str(k): v for k, v in GEOM.items()},
           "chats": chats, "jobs": jobs}
    json.dump(out, open(os.path.join(KIT, "ladder_jobs.json"), "w", encoding="utf-8"), indent=2)

    with open(os.path.join(KIT, "tracker-ladder.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["order", "chat", "job", "pack", "colours", "attachments", "status", "note"])
        o = 0
        for c in chats:
            o += 1
            w.writerow([o, c["chat"], c["chat"] + "-SETUP", "(new chat + setup message)", "",
                        len(c["setup_attach"]), "", ""])
            for j in [x for x in jobs if x["chat"] == c["chat"]]:
                o += 1
                w.writerow([o, c["chat"], j["job"], j["pack"],
                            " / ".join(j["colours_back_to_front"]), len(j["attach"]), "", ""])
    print("\nwrote prompts/, ladder_jobs.json, tracker-ladder.csv")


if __name__ == "__main__":
    main()
