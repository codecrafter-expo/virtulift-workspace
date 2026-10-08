# -*- coding: utf-8 -*-
"""Create COLLECTION metafield definitions custom.collection_heading +
custom.collection_subheading and push collection-specific, target-audience
subheadings (and a heading override where the title leaks the source brand).

The Halara Style Collection section reads these metafields (heading: metafield >
collection.title > section setting; subheading: metafield > section setting >
description), so each collection page is on-brand without per-template edits.

Usage:
    PYTHONUTF8=1 python set_collection_headings.py --dry-run
    PYTHONUTF8=1 python set_collection_headings.py
"""
import json
import sys

import halara_common as hc
import upload_shopify_draft as U

DEF_CREATE = """mutation($def:MetafieldDefinitionInput!){
  metafieldDefinitionCreate(definition:$def){createdDefinition{id} userErrors{field message code}}
}"""

DEFS = [
    {"name": "Collection Heading", "key": "collection_heading", "type": "single_line_text_field"},
    {"name": "Collection Subheading", "key": "collection_subheading", "type": "multi_line_text_field"},
]

# Skip SEO/system duplicate collections (each = whole catalogue).
SKIP = {"avada-best-sellers", "all-product", "empty", "optimize", "all"}

# Heading overrides only where the raw title needs fixing (e.g. drops "Halara").
HEADINGS = {
    "halara-ultrasculpt™-leggings": "UltraSculpt™ Leggings",
}

SUBHEADINGS = {
    "best-sellers": "The styles everyone's obsessed with — our most-loved leggings, shorts, and more.",
    "leggings": "Buttery-soft, sculpting leggings designed to smooth, shape, and move with you.",
    "shorts": "From bike-short basics to flowy favorites — comfort that keeps up with every move.",
    "joggers": "Relaxed, do-anything joggers and pants for workouts, errands, and everything between.",
    "joggers-1": "Soft, tapered joggers that take you from lounging to leaving the house in seconds.",
    "dresses-skirts": "Effortless dresses and skirts with built-in comfort for wherever the day takes you.",
    "tops": "Breathable, flattering tops that layer perfectly over every Celeste fit.",
    "denim": "Denim that feels like leggings and fits like a dream — stretch, shape, and all-day ease.",
    # Offers
    "buy-2-get-32-off": "Mix, match, and save — grab 2 and take 32% off your new favorites.",
    "buy-2-get-1-free": "Stock up and save: buy 2, get 1 completely free on bestselling styles.",
    "buy-2-for-59": "Two for $59 — build your everyday rotation for less.",
    "buy-2-for-69": "Two for $69 — pair up your favorites and save.",
    "buy-3-for-59": "Three for $59 — the easiest way to refresh your whole drawer.",
    "buy-3-for-99": "Three for $99 — premium styles, bundled to save.",
    "buy-1-get-1-free": "Buy 1, get 1 free — double up on the styles you love.",
    # Leggings styles
    "halara-ultrasculpt™-leggings": "Our firmest, most sculpting compression leggings for a smooth, lifted silhouette.",
    "high-waisted-leggings": "High-rise coverage that holds you in and never rolls down — your everyday go-to.",
    "tummy-control-leggings": "Targeted core compression that smooths and supports from waist to hip.",
    "seamless-flow-leggings": "Seamless, second-skin leggings with zero digging and total freedom of movement.",
    "crossover-leggings": "The flattering crossover waistband that hugs your curves and flatters every shape.",
    "flare-leggings": "Elongating flare leggings that take you from studio to street in one sleek line.",
    "softlyzero™-leggings": "Weightless SoftlyZero™ fabric so light you'll forget you're wearing them.",
    "pocket-leggings": "Deep side pockets that actually hold your phone — function meets flattering fit.",
    "butt-lifting-leggings": "Lift, shape, and define with our signature booty-sculpting seam.",
    "leggings-similar-styles": "More leggings you'll love — handpicked styles with the same sculpting feel.",
    "ultrasculpt™-training": "High-support UltraSculpt™ training pieces built to power through your toughest sessions.",
    # Occasion / activity
    "all-whats-new": "Just dropped — the newest arrivals to refresh your activewear rotation.",
    "sales": "Limited-time markdowns on fan-favorite styles — shop the deals before they're gone.",
    "work-commute": "Polished, comfortable pieces that move from your commute to your desk with ease.",
    "city-commute": "Street-ready styles that keep up with busy days and city miles.",
    "daily-casual": "Easy, everyday essentials for errands, coffee runs, and lazy Sundays.",
    "party": "Standout styles with built-in comfort — dress up without giving up ease.",
    "wedding": "Guest-ready looks that feel as good as they look, all night long.",
    "dance": "Flexible, breathable pieces that move with every leap, turn, and beat.",
    "yoga-pilates": "Soft, squat-proof styles that flow through every pose and stretch.",
    "running-workout": "Sweat-wicking, stay-put gear engineered for high-impact miles and reps.",
    "golf": "Polished performance styles with the stretch and coverage your round demands.",
    "swim": "Flattering, supportive swim styles made to move from sand to surf.",
    "tennis-pickleball": "Court-ready sets with built-in coverage and freedom to swing, serve, and sprint.",
    "sport-wear": "Performance-driven activewear built to keep up with every workout.",
    "casual-chic": "Elevated everyday pieces that blur the line between comfy and put-together.",
    # Fabric / feel
    "linen-feel": "Lightweight, breezy linen-feel styles for warm days and easy movement.",
    "linen-feel-pants": "Airy, linen-feel pants with a relaxed drape and all-day breathability.",
    "denim-style": "Denim-inspired looks with the stretch and comfort of your favorite leggings.",
    # Pants
    "active-pants": "Versatile active pants made to stretch, breathe, and move with you.",
    "work-pants": "Tailored, comfortable work pants with a flattering fit and all-day stretch.",
    "wide-leg-pants": "Flowy, elongating wide-leg pants that feel as relaxed as they look.",
    "straight-leg-pants": "Clean, classic straight-leg pants that pair with everything.",
    "cargo-pants": "Utility-meets-comfort cargo pants with pockets for everything you carry.",
    "flare-pants": "Retro-inspired flare pants that lengthen your legs and turn heads.",
    "high-waisted-pants": "High-rise pants that smooth, support, and stay put all day.",
    # Jeans
    "denim-leggings": "The look of denim with the comfort of leggings — stretch you'll live in.",
    "wide-leg-jeans": "Effortlessly cool wide-leg jeans with a flattering, elongating fit.",
    "straight-leg-jeans": "Timeless straight-leg jeans with just-right stretch and shape.",
    "super-flare-jeans": "Statement super-flare jeans that elongate and elevate any look.",
    "skinny-jeans": "Sculpting skinny jeans that hug your curves and never dig in.",
    "high-waisted-jeans": "High-rise jeans that smooth your waist and lift in all the right places.",
    "low-rise-jeans": "Throwback low-rise jeans with modern stretch and an easy fit.",
    # Shorts
    "biker-shorts": "Smooth, squat-proof biker shorts for workouts and off-duty days alike.",
    "active-shorts": "Lightweight, stay-put active shorts built for sweat and speed.",
    "5-shorts": "Mid-length 5\" shorts that balance coverage and freedom to move.",
    "crossover-shorts": "Flattering crossover-waist shorts that hug your curves and stay put.",
    "jean-shorts": "Stretchy denim shorts with the comfort of your favorite leggings.",
    "flowy-shorts": "Breezy, flowy shorts with a relaxed fit for effortless warm-weather days.",
    "butt-lifting-shorts": "Sculpting shorts with a lifting seam that shapes and defines.",
    "casual-shorts": "Easygoing everyday shorts for errands, lounging, and warm-weather wins.",
    "3-shorts": "Cheeky 3\" shorts for max range of motion and a confident fit.",
    "7-shorts": "Versatile 7\" shorts with extra coverage that still move freely.",
    "9-shorts": "Longer 9\" shorts for full coverage without sacrificing comfort.",
    # Other
    "shop-all": "Everything in one place — browse the full Celeste L'Amour collection.",
    "plus-size": "Inclusive, flattering styles designed to fit and flatter every body.",
}


def ensure_defs(sp):
    for d in DEFS:
        res = sp.call(DEF_CREATE, {"def": {
            "name": d["name"], "namespace": "custom", "key": d["key"],
            "type": d["type"], "ownerType": "COLLECTION",
        }})
        errs = res["metafieldDefinitionCreate"]["userErrors"]
        if errs and not all(e.get("code") == "TAKEN" for e in errs):
            raise SystemExit("def create failed (%s): %s" % (d["key"], errs))
        print("definition ready: custom.%s (%s)%s" % (
            d["key"], d["type"], " [existed]" if errs else ""))


def main(argv):
    dry = "--dry-run" in argv
    cols = json.loads((hc.OUTPUT / "collections_all.json").read_text(encoding="utf-8"))
    by_handle = {c["handle"]: c for c in cols}

    # coverage check
    missing = [h for h in by_handle if h not in SKIP and h not in SUBHEADINGS]
    if missing:
        print("WARNING: no subheading authored for:", missing)

    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    targets = []
    for handle, sub in SUBHEADINGS.items():
        c = by_handle.get(handle)
        if not c:
            print("  skip (not in store):", handle)
            continue
        mfs = [{"ownerId": c["id"], "namespace": "custom", "key": "collection_subheading",
                "type": "multi_line_text_field", "value": sub}]
        if handle in HEADINGS:
            mfs.append({"ownerId": c["id"], "namespace": "custom", "key": "collection_heading",
                        "type": "single_line_text_field", "value": HEADINGS[handle]})
        targets.append((handle, mfs))

    print("collections to update: %d" % len(targets))
    if dry:
        for h, mfs in targets:
            print("  %-30s sub=%r%s" % (h, SUBHEADINGS[h][:48] + "...",
                  "  +heading=%r" % HEADINGS[h] if h in HEADINGS else ""))
        print("\n[dry-run] no changes. Re-run without --dry-run to apply.")
        return

    ensure_defs(sp)
    ok, failed = 0, []
    for handle, mfs in targets:
        res = sp.call(U.Q_METASET, {"mf": mfs})
        errs = res["metafieldsSet"]["userErrors"]
        if errs:
            failed.append((handle, errs)); print("  FAIL", handle, errs)
        else:
            ok += 1; print("  set ", handle)
    print("\ndone: %d set, %d failed" % (ok, len(failed)))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
