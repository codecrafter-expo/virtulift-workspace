"""Build data/workflow.json for the Higgsfield Workflow tab.

Prompts are EXTRACTED FROM THE SCRIPTS that generated each render rather than
retyped, so the page always shows what was actually sent. Two shapes are
handled: a heredoc assigned to PROMPT, and an inline --prompt "...".

usage: build-workflow-json.py <batches_dir> <out.json>
"""
import io
import json
import os
import re
import sys

BATCHES, OUT = sys.argv[1], sys.argv[2]


def read(name):
    p = os.path.join(BATCHES, name)
    return io.open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""


def heredoc(src, var="PROMPT"):
    """The text between `read -r -d '' VAR <<'EOF'` and a lone EOF."""
    m = re.search(r"read -r -d '' " + var + r" <<'(\w+)'\n(.*?)\n\1\n", src, re.S)
    return m.group(2).strip() if m else ""


def inline(src, marker):
    """The first --prompt "..." that follows a marker line."""
    i = src.find(marker)
    if i < 0:
        return ""
    m = re.search(r'--prompt "(.*?)" *\\?\n', src[i:], re.S)
    return m.group(1).strip() if m else ""


def blockquote(src, heading):
    """The blockquote under a `### heading` in a markdown brief, unquoted."""
    i = src.find(heading)
    if i < 0:
        return ""
    out = []
    for line in src[i + len(heading):].split(chr(10)):
        if line.startswith("> "):
            out.append(line[2:].rstrip())
        elif out and not line.strip():
            continue
        elif out:
            break
    return " ".join(out).strip()


def case_block(src, label):
    """A heredoc-free VAR_A / VAR_B style block."""
    m = re.search(r"read -r -d '' " + label + r" <<'(\w+)'\n(.*?)\n\1\n", src, re.S)
    return m.group(2).strip() if m else ""


R = "workflow/img/"
V = "workflow/video/"
P = "workflow/poster/"

hero = read("leggings-hero-12s-generate.sh")
ident = read("leggings-identity-20s-generate.sh")
elev = read("leggings-elevator-generate.sh")
unbox_desk = read("leggings-unboxing-desk-generate.sh")
unbox_self = read("leggings-unboxing-generate.sh")
hyper = read("leggings-hypermotion-generate.sh")
ugc = read("leggings-ugc-generate.sh")
stat3 = read("statics-final-generate.sh")
oct12 = read("2026-10-12-work-gym-travel.md")
statA = read("statics-article-layouts-generate.sh")
assets = read("unboxing-assets-generate.sh")
modelv3 = read("model-v3-real-generate.sh")

REF = {
    "model_real": {"name": "Model — phone-real", "img": R + "ref-model-phone-real.jpg",
                   "role": "identity, build and real skin texture"},
    "model_ath": {"name": "Model — athletic recast", "img": R + "ref-model-athletic.jpg",
                  "role": "identity and build, studio render"},
    "flat": {"name": "Legging — flat product sheet", "img": R + "ref-legging-flat.jpg",
             "role": "waistband V-seam, side pocket, seams — the construction lock"},
    "box": {"name": "Packaging — branded box", "img": R + "ref-box-branded.jpg",
            "role": "closed and open, CL monogram and CELESTE L'AMOUR"},
    "cblack": {"name": "Colourway — Black", "img": R + "ref-colour-black.jpg", "role": "folded, front and back"},
    "cred": {"name": "Colourway — Tibetan Red", "img": R + "ref-colour-red.jpg", "role": "folded, front and back — NOT offered on the page"},
    "calmond": {"name": "Colourway — Almond Milk", "img": R + "ref-colour-almond.jpg", "role": "folded, front and back — NOT offered on the page"},
    "photofudge": {"name": "Hot Fudge — real product photo", "img": R + "ref-colour-hotfudge.jpg", "role": "pins the colour; a name alone rendered as white"},
    "photosage": {"name": "Grass Grey Green — real photo", "img": R + "ref-colour-sage.jpg", "role": "pins the colour"},
    "photocarbon": {"name": "Carbon — real photo", "img": R + "ref-colour-carbon.jpg", "role": "pins the colour; photographs navy, not grey"},
    "photoevered": {"name": "Evening Red — real photo", "img": R + "ref-colour-evered.jpg", "role": "pins the colour"},
    "o_home": {"name": "Look sheet — home", "img": R + "ref-oct12-home.jpg", "role": "outfit and location"},
    "o_gym": {"name": "Look sheet — gym", "img": R + "ref-oct12-gym.jpg", "role": "outfit and location"},
    "o_trav": {"name": "Look sheet — travel", "img": R + "ref-oct12-travel.jpg", "role": "outfit and location"},
}

ITEMS = [
 # ---------------------------------------------------------------- VIDEO
 {"id": "hero-12s", "group": "Video", "n": 1,
  "title": "The Early Hour — hero", "kind": "video",
  "meta": "9:16 · 12s · 1080p full render · seedance_2_5 · 192 credits",
  "asset": V + "hero-12s.mp4", "poster": P + "hero-12s.jpg",
  "refs": ["model_real", "flat"], "prompt": heredoc(hero),
  "note": "Sells an identity rather than a spec sheet. An earlier cut of this film read as a "
          "render because the prompt asked for “shallow depth of field” and opened on "
          "“premium brand film… cinematic”. Phones have DEEP depth of field; the fix was "
          "phone-UGC language, everything in focus, and a named camera operator."},
 {"id": "hero-20s", "group": "Video", "n": 2,
  "title": "The Early Hour — 20s cut", "kind": "video",
  "meta": "9:16 · 20s · draft · seedance_2_5 · 60 credits",
  "asset": V + "hero-20s.mp4", "poster": P + "hero-20s.jpg",
  "refs": ["model_ath", "flat"], "prompt": heredoc(ident),
  "note": "The long form adds four beats the 12s has no room for: a private smile at the mirror, "
          "stepping out of her own door, catching her reflection in dark glass, and a street with "
          "other life in it. Those four are what move it from discipline to desire."},
 {"id": "elevator", "group": "Video", "n": 3,
  "title": "Elevator — colourway film", "kind": "video",
  "meta": "9:16 · 15s · 1080p full render · seedance_2_5 · 240 credits",
  "asset": V + "elevator.mp4", "poster": P + "elevator.jpg",
  "refs": ["flat"], "prompt": heredoc(elev),
  "note": "Six colourways change behind floor slabs that fully occlude her, so the film has ZERO "
          "visible cuts. The cut is the constant and only the colour changes, which makes "
          "“pick your colour for the free pair” the native CTA."},
 {"id": "unboxing-desk", "group": "Video", "n": 4,
  "title": "Desk unboxing", "kind": "video",
  "meta": "9:16 · 15s · 1080p full render · with voiceover · 240 credits",
  "asset": V + "unboxing-desk.mp4", "poster": P + "unboxing-desk.jpg",
  "refs": ["box", "cblack", "cred", "calmond", "flat"], "prompt": heredoc(unbox_desk),
  "note": "A jersey hangs from one shoulder in a diagonal; leggings held by the waistband hang as "
          "a LONG NARROW COLUMN. Copying the shirt’s drape would have rendered it wrong. "
          "“Look at the crest” becomes “look at the pockets”, and a phone goes in."},
 {"id": "unboxing-selfie", "group": "Video", "n": 5,
  "title": "Selfie unboxing", "kind": "video",
  "meta": "9:16 · 14s · 1080p full render · yellow captions",
  "asset": V + "unboxing-selfie.mp4", "poster": P + "unboxing-selfie.jpg",
  "refs": ["flat"], "prompt": heredoc(unbox_self),
  "note": "Four proof tests in one take — shake open, stretch for opacity, phone in the pocket, "
          "waistband fold. Captions are the film’s own spoken lines, one short phrase at a time "
          "in #FCD000, with a white header that swaps to the offer in the final shot."},
 {"id": "hypermotion", "group": "Video", "n": 6,
  "title": "Hyper-motion durability", "kind": "video",
  "meta": "9:16 · 15s · 1080p full render · seedance_2_5 · 240 credits",
  "asset": V + "hypermotion.mp4", "poster": P + "hypermotion.jpg",
  "refs": ["flat"], "prompt": heredoc(hyper),
  "note": "Answers objections in order: we tried to break them, keeps its shape, holds your phone, "
          "stays up. Text cards are composited afterwards at 0 credits using mixed-weight runs so "
          "the payload word in each line is bold and underlined."},
 {"id": "ugc-multilook-1", "group": "Video", "n": 7,
  "title": "UGC multi-look", "kind": "video",
  "meta": "9:16 · 13s · 1080p full render · motion graphics + music bed",
  "asset": V + "ugc-multilook-1.mp4", "poster": P + "ugc-multilook-1.jpg",
  "refs": ["o_home", "o_gym", "o_trav", "flat"], "prompt": heredoc(ugc),
  "note": "One legging, four occasions. The lesson that fixed it: stage 2 kept losing its outfit, "
          "and the cure was not more words but REBALANCED WINDOWS plus an action only possible in "
          "that garment. Prompt attention is zero-sum."},
 {"id": "ugc-multilook-2", "group": "Video", "n": 8,
  "title": "UGC multi-look — second cut", "kind": "video",
  "meta": "9:16 · 13s · 1080p full render · motion graphics + music bed",
  "asset": V + "ugc-multilook-2.mp4", "poster": P + "ugc-multilook-2.jpg",
  "refs": ["o_home", "o_gym", "o_trav", "flat"], "prompt": heredoc(ugc),
  "note": "Same prompt, different seed. Kept as a pair because the two cuts differ in how the "
          "fit turn reads, which is the beat this product’s own purchase data says matters most."},

 # ---------------------------------------------------------------- STATIC, article layouts
 {"id": "static-floating", "group": "Static — article layouts", "n": 9,
  "title": "Floating pair", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-floating.jpg",
  "refs": ["flat"], "prompt": inline(statA, "### A  FLOATING PAIR"),
  "note": "Two garments floating with no hangers or bodies, back view left from 25% down, front "
          "view overlapping right 35–75%, white fading through grey to charcoal. The hook comes "
          "from pockets being the most mentioned feature in the reviews at 1,263 mentions."},
 {"id": "static-selfie", "group": "Static — article layouts", "n": 10,
  "title": "Mirror selfie", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-selfie.jpg",
  "refs": ["model_real", "flat", "photofudge"], "prompt": inline(statA, "### B  MIRROR SELFIE"),
  "note": "The source sells a boyfriend/girlfriend joke, which does not transfer. "
          "“I want them in every color” is a real five-star review, so the WARNING hook is "
          "built on that rather than invented. Rebuilt on Black + Hot Fudge after a first version "
          "showed Almond Milk — which the variant payload reports in stock but the page does not "
          "offer. The colour is now pinned by its real product photograph."},
 {"id": "static-stack", "group": "Static — article layouts", "n": 11,
  "title": "Folded stack", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-stack.jpg",
  "refs": ["flat", "photosage", "photocarbon", "photoevered", "photofudge"], "prompt": inline(statA, "### C  FOLDED STACK"),
  "note": "Four colourways on sand-beige with the source’s forest-green and burgundy type. "
          "A first pass rendered the folded pairs as SHORTS — naming the folded-over ankle cuffs "
          "and banning cropped lengths outright fixed that. Rebuilt again on Grass Grey Green, "
          "Carbon, Evening Red and Hot Fudge, the only four of the page’s six that read apart "
          "when stacked. All six are mid-to-dark, so this has no light tone to ladder against."},

 # ---------------------------------------------------------------- STATIC, three formats
 {"id": "static-callout", "group": "Static — the three formats", "n": 12,
  "title": "Type 1 — Callout diagram", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-callout.jpg",
  "refs": ["flat"], "prompt": inline(stat3, "### 1  CALLOUT DIAGRAM"),
  "note": "Connects each construction detail to what it does for the buyer. Every callout is from "
          "the landing page’s own table — sandwich waistband, two side pockets, no front seam, "
          "double-layered gusset, streamlined seams."},
 {"id": "static-review", "group": "Static — the three formats", "n": 13,
  "title": "Type 2 — Review card", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-review.jpg",
  "refs": ["flat"], "prompt": inline(stat3, "### 2  REVIEW CARD"),
  "note": "Whitney’s quote, verbatim and five stars, from the 2,602-row pool. It answers the "
          "pocket question the feature list leaves open, and the image shows a phone in the pocket "
          "so the claim and the picture agree."},
 {"id": "static-offer", "group": "Static — the three formats", "n": 14,
  "title": "Type 3 — Offer card", "kind": "image",
  "meta": "9:16 · nano_banana_2 · 2 credits",
  "asset": R + "static-offer.jpg",
  "refs": ["flat", "photofudge"], "prompt": inline(stat3, "### 3  OFFER CARD"),
  "note": "Reason to buy, the deal and the next step in one image. Two colourways stand together "
          "because the offer is “same colour, or pick a different one for the free pair”. "
          "This card had shipped with “Was $59.99 each”; the compare-at is $59.95, confirmed in "
          "the variant data and on the rendered page."},

 # ---------------------------------------------------------------- STATIC, 12 Oct
 {"id": "oct12-callout-pockets", "group": "Static — 12 Oct batch", "n": 15,
  "title": "Callout — pockets", "kind": "image", "meta": "9:16 · 12 Oct 2026",
  "asset": R + "oct12-callout-pockets.jpg", "refs": ["flat"], "prompt": blockquote(oct12, "### Ad 1 — Callout Diagram · pockets"),
  "note": "First batch, built straight from the article’s callout skeleton before the flat "
          "product sheet existed — which is why the pocket reads as a seam rather than a pocket."},
 {"id": "oct12-callout-three-days", "group": "Static — 12 Oct batch", "n": 16,
  "title": "Callout — three days", "kind": "image", "meta": "9:16 · 12 Oct 2026",
  "asset": R + "oct12-callout-three-days.jpg", "refs": ["o_home", "o_gym", "o_trav"], "prompt": blockquote(oct12, "### Ad 2 — Callout Diagram · work / gym / travel"),
  "note": "The work / gym / travel framing the product is positioned on, as one static."},
 {"id": "oct12-review-true-to-size", "group": "Static — 12 Oct batch", "n": 17,
  "title": "Review — true to size", "kind": "image", "meta": "9:16 · 12 Oct 2026",
  "asset": R + "oct12-review-true-to-size.jpg", "refs": ["flat"], "prompt": blockquote(oct12, "### Ad 3"),
  "note": "80.9% of the review pool says it runs true to size, which is the single most answerable "
          "objection for a legging bought online."},
 {"id": "oct12-stretch-opacity", "group": "Static — 12 Oct batch", "n": 18,
  "title": "Stretch and opacity", "kind": "image", "meta": "9:16 · 12 Oct 2026",
  "asset": R + "oct12-stretch-opacity.jpg", "refs": ["flat"], "prompt": blockquote(oct12, "### Ad 4"),
  "note": "The squat-proof objection, shown rather than claimed. Note the landing page does not "
          "make this claim in words, so the static shows the fabric under tension instead."},
 {"id": "oct12-offer-b1g1f", "group": "Static — 12 Oct batch", "n": 19,
  "title": "Offer — Buy 1 Get 1 Free", "kind": "image", "meta": "9:16 · 12 Oct 2026",
  "asset": R + "oct12-offer-b1g1f.jpg", "refs": ["flat"], "prompt": blockquote(oct12, "### Ad 5"),
  "note": "The first offer card of the project, and the one the later offer blocks were measured "
          "against for type scale and hierarchy."},
]

for it in ITEMS:
    it["refs"] = [REF[k] for k in it.get("refs", []) if k in REF]

meta = {
    "title": "Higgsfield Workflow",
    "subtitle": "Every final render for the UltraSculpt™ legging, with the exact prompt and the "
                "reference assets each one was built from.",
    "product": "UltraSculpt™ High-Rise Pocket Legging · $49.95 · Buy 1 Get 1 Free",
    "source": "Format system reverse-engineered from “High-Performing Ads: 6 Formats for "
              "E-commerce and Services” by @adilinthewildtempo, higgsfield.ai, 3 Oct 2026.",
    "counts": {"video": sum(1 for i in ITEMS if i["kind"] == "video"),
               "image": sum(1 for i in ITEMS if i["kind"] == "image")},
}

io.open(OUT, "w", encoding="utf-8").write(
    json.dumps({"meta": meta, "items": ITEMS}, ensure_ascii=False, indent=1))

missing = [i["id"] for i in ITEMS if i["kind"] != "image" and not i["prompt"]]
print("wrote %s  — %d items (%d video, %d image)"
      % (OUT, len(ITEMS), meta["counts"]["video"], meta["counts"]["image"]))
print("prompts captured: %d / %d" % (sum(1 for i in ITEMS if i["prompt"]), len(ITEMS)))
if missing:
    print("NO PROMPT for:", ", ".join(missing))
