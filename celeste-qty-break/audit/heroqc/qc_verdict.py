"""Turn measure.json + the visual review into qc.json (verdict per image). Read-only on everything outside audit/heroqc/.

Colour rule used for the verdicts (every legging, against Celeste's own references: the on-model photo / ghost and,
where it exists, the store swatch; the SAME sampler on both sides):
  REGENERATE  - the colour reads as a different colour: hue/chroma error (L*-matched dE00) >= 6 against the photo AND
                the swatch; or a known gotcha fails (Carbon chroma under half its photo's, C* < 4 vs 8.0-8.7 = charcoal not navy; browns that should differ
                rendered < 7 dE00 apart while the refs are > 12 apart; Almond Milk L* < 78 = greige not cream);
                or count / garment / glitch / framing failure.
  NOTE        - same colour name but a visible shade difference (best-ref dE00 >= 5), or framing off the batch norm.
  SHIP        - everything else.
Lightness alone is reported (dL) but only noted: ghost renders are lit brighter than the on-model photos (Black reads
+0..+5 L* in most renders)."""
import json, os
import numpy as np
import heroqc_lib as L

HERE = L.HERE
M = json.load(open(os.path.join(HERE, "measure.json")))
REFS = M["refs"]

RUNBOOK_RETRY = "RUNBOOK-FOR-CLAUDE.md section 4, 'Colour drift' wording"

# ---- visual review (full-res crops + 2x tile renders), one entry per file ----
REVIEW = {
    "celeste-ultrasculpt-3pack-top-seller.png": ("SHIP-WITH-NOTE",
        "Clean, 3 leggings, pockets + V waistband. Mood Indigo a shade lighter/bluer (denim) than the photo, Hot Fudge slightly redder; both still read right. Group narrower than TC (54% vs 71-86% of tile width), height on TC's standard."),
    "celeste-ultrasculpt-3pack-all-black.png": ("SHIP", "Clean; three identical black leggings, pockets visible."),
    "celeste-ultrasculpt-3pack-core.png": ("SHIP-WITH-NOTE",
        "Volcanic Ash renders mid grey (L* 42) vs the charcoal photo/swatch (L* 31): same name, visibly lighter side by side. Almond Milk cream (dE 2)."),
    "celeste-ultrasculpt-3pack-stealth.png": ("SHIP",
        "Carbon reads navy-slate (b* -6.3). Deep Woodland Green matches its ghost anchor (dE 1.6); lighter than the on-model photo (dE 7.7)."),
    "celeste-ultrasculpt-3pack-classic.png": ("SHIP", "Carbon navy (dE 3.2), Almond Milk cream (dE 2.6). Clean."),
    "celeste-ultrasculpt-3pack-earth.png": ("REGENERATE",
        "Dawn Brown rendered as a warm cocoa brown (hue-only dE 6.1, chroma +7.7): it matches Thick Earthy Brown's hue (0.7), not the greyish taupe of the Dawn Brown photo. Hot Fudge and Almond fine."),
    "celeste-ultrasculpt-6pack-staple.png": ("SHIP-WITH-NOTE",
        "Six distinct colours in order. Carbon dark navy-slate (chroma 5.4, 7.6 from Black) passes; Volcanic Ash a shade light; Hot Fudge slightly red. Tallest group: kit fit_to_site flags 'bottom 15%', but the simulated bar clears it by 3.1px (390) / 10.8px (1440)."),
    "celeste-ultrasculpt-6pack-black-light.png": ("REGENERATE",
        "Superseded: the group is tiny at tile size (50% wide x 43% tall vs TC 89% x 60%, 28px of empty band above the bar). Colours fine. Use '(1)'."),
    "celeste-ultrasculpt-6pack-black-light (1).png": ("SHIP",
        "Best-framed image in the batch (75% x 67% of the tile, 3.7px above the bar). Black dE <= 0.5, Almond Milk cream dE 3.7-4.3. BUILD agent already uses this one (outputs/raw md5 2d6f51cc68)."),
    "celeste-ultrasculpt-6pack-all-black.png": ("SHIP-WITH-NOTE",
        "Six identical black leggings, but no side pockets visible (like the black ghost anchor) and a faint centre-front seam visible only when brightened; invisible at tile size. Group a little short (58% tall, 13px above the bar at 390)."),
    "celeste-ultrasculpt-6pack-classic.png": ("REGENERATE",
        "Carbon x2 reads charcoal grey, not navy (chroma 2.9 vs 8.7 in the photo; only 6-7 dE from the Blacks). Almond Milk also leans beige (dE 5.4-6.4)."),
    "celeste-ultrasculpt-6pack-earth.png": ("REGENERATE",
        "Hot Fudge rust-red (hue-only 8.0/8.3); Dawn Brown warm brown (hue-only 8.5; 3.5 from Thick Earthy Brown's swatch); Thick Earthy Brown too dark (L* -13); Almond Milk greige (L* 75, dE 9.5). Hot Fudge vs Thick Earthy Brown only 6.6 apart (refs 17.4). Chocolate Torte matches its swatch; Buckskin a darker camel (dE 5.9 swatch)."),
    "celeste-scrunch-3pack-top-seller.png": ("REGENERATE",
        "Top Seller tile: Hot Fudge reads chestnut (hue-only 7.0 photo / 6.1 swatch, +5.7 L*) and Mood Indigo a light denim blue (dE 9.6/10.6, +12 L*). Both visibly off their swatches at tile size."),
    "celeste-scrunch-3pack-all-black.png": ("SHIP", "Clean; V waistband and pockets visible."),
    "celeste-scrunch-3pack-core.png": ("SHIP-WITH-NOTE",
        "Volcanic Ash the lightest in the batch (L* 46 vs 30; dE 13.8/13.1, hue fine): reads mid grey, as the kit describes it, but lighter than the photos. Blue Flower Gray matches the swatch (2.9)."),
    "celeste-scrunch-3pack-stealth.png": ("SHIP", "Carbon navy-slate (dE 4.7), Deep Woodland Green olive (dE 4.7/4.4). Clean."),
    "celeste-scrunch-3pack-classic.png": ("SHIP", "Carbon navy (dE 3.5), Blue Flower Gray (dE 3.0). Clean."),
    "celeste-scrunch-3pack-earth.png": ("SHIP", "Hot Fudge dE 1.0, Thick Earthy Brown 2.0, Dawn Brown a true taupe (swatch dE 3.6). Browns distinct."),
    "celeste-scrunch-6pack-staple.png": ("REGENERATE",
        "6-Pack Top Seller: Carbon reads charcoal, not navy (chroma 3.7 vs 8.0 in the photo, 6.0 from Black). Volcanic Ash a shade light; rest fine."),
    "celeste-scrunch-6pack-black-light.png": ("SHIP-WITH-NOTE",
        "Blue Flower Gray a touch bluer/periwinkle (hue-only 5.1 photo / 4.3 swatch); Blacks fine."),
    "celeste-scrunch-6pack-all-black.png": ("SHIP", "Clean; six identical black leggings."),
    "celeste-scrunch-6pack-classic.png": ("SHIP-WITH-NOTE",
        "Carbon leans teal-slate (chroma 5.4, hue 237 vs 267; legging 4 sits as close to Volcanic Ash's refs as to Carbon's) but reads blue next to the greys; Volcanic Ash mid grey (L* 40-42, dE 9-11)."),
    "celeste-scrunch-6pack-earth.png": ("SHIP-WITH-NOTE",
        "Hue identities right, all lighter: Thick Earthy Brown caramel (+6/+9 L*), Dawn Brown light taupe (+9/+15 L*; the two Dawn Browns differ by 5.8). Group smallest of the SC 6-packs (59% x 56%, 15px above the bar)."),
    "celeste-ultrasculpt-custom-pack.png": ("SHIP",
        "Four folded leggings in a clear bag, bottom to top Almond Milk / Hot Fudge / Mood Indigo / Black; no text; wordmark (13%) and label (86%) bands empty and flat. With fit_to_site's crop the bag top sits ~1.4px under the wordmark at 390; BUILD's re-framed tile (bag 23-75%) clears both by ~7px."),
    "celeste-scrunch-custom-pack.png": ("SHIP",
        "Same composition with Blue Flower Gray at the bottom; order right, no text, bands clear (same framing note as the UltraSculpt tile)."),
}

RETRY = {
    "celeste-ultrasculpt-3pack-earth.png": {
        "chat": "US-3PACK (job US-3PACK-06)",
        "attach": ["refs/celeste/ultrasculpt/dawn-brown__front.png"],
        "message": "Legging 2 must be Dawn Brown (#726458) like its attached Celeste photo; yours is too warm. Keep everything else exactly the same and fix that colour."},
    "celeste-ultrasculpt-6pack-classic.png": {
        "chat": "US-6PACK (job US-6PACK-04)",
        "attach": ["refs/celeste/ultrasculpt/carbon__front.png", "refs/celeste/ultrasculpt/carbon__swatch.png"],
        "message": "Leggings 3 and 4 must be Carbon (#263640) like its attached Celeste photo; yours are too grey. Keep everything else exactly the same and fix that colour."},
    "celeste-ultrasculpt-6pack-earth.png": {
        "chat": "US-6PACK (job US-6PACK-05); a fresh US-6PACK chat (setup first) is safer - this chat drifted twice",
        "attach": ["refs/celeste/ultrasculpt/hot-fudge__front.png", "refs/celeste/ultrasculpt/thick-earthy-brown__front.png",
                   "refs/celeste/ultrasculpt/dawn-brown__front.png", "refs/celeste/ultrasculpt/almond-milk__front.png"],
        "message": "Legging 2 must be Hot Fudge (#3A2B28) like its attached Celeste photo; yours is too red. Legging 3 must be Thick Earthy Brown (#725743) like its attached Celeste photo; yours is too dark. Legging 4 must be Dawn Brown (#726458) like its attached Celeste photo; yours is too warm. Legging 6 must be Almond Milk (#D6D0BD) like its attached Celeste photo; yours is too grey. Keep everything else exactly the same and fix those colours."},
    "celeste-scrunch-3pack-top-seller.png": {
        "chat": "SC-3PACK (job SC-3PACK-01)",
        "attach": ["refs/celeste/scrunch/mood-indigo__front.png", "refs/celeste/scrunch/hot-fudge__front.png"],
        "message": "Legging 2 must be Mood Indigo (#383D50) like its attached Celeste photo; yours is too light. Legging 3 must be Hot Fudge (#483B35) like its attached Celeste photo; yours is too red. Keep everything else exactly the same and fix those colours."},
    "celeste-scrunch-6pack-staple.png": {
        "chat": "SC-6PACK (job SC-6PACK-01)",
        "attach": ["refs/celeste/scrunch/carbon__front.png"],
        "message": "Legging 2 must be Carbon (#263640) like its attached Celeste photo; yours is too grey. Keep everything else exactly the same and fix that colour."},
    "celeste-ultrasculpt-6pack-black-light.png": {
        "chat": "none - superseded",
        "attach": [],
        "message": "No retry: ship 'celeste-ultrasculpt-6pack-black-light (1).png' (already the BUILD agent's raw/final for US-6PACK-02)."},
}

KIT_HEX_CONFLICTS = [
    {"colour": "Dawn Brown", "kit_hex": "#5C4033", "celeste_photo": "#726458 (US) / #706357 (SC)", "swatch": "#78695A (SC)", "why": "kit hex is a warm brown; the garment is a greyish taupe - both US Dawn Brown renders drifted warm"},
    {"colour": "Thick Earthy Brown", "kit_hex": "#4E382A", "celeste_photo": "#725743 (US) / #6A503F (SC)", "swatch": "#614838", "why": "kit hex ~10 L* too dark; US-6PACK-05 rendered at the hex"},
    {"colour": "Volcanic Ash", "kit_hex": "#5C5C5A", "celeste_photo": "#49494D (US) / #454547 (SC)", "swatch": "#484848", "why": "kit hex ~9 L* lighter than the charcoal photos; every VA render is mid grey"},
    {"colour": "Buckskin", "kit_hex": "#B68D4C", "celeste_photo": "#D89F6D", "swatch": "#D18F53", "why": "kit hex is a darker golden tan; render came out camel"},
    {"colour": "Hot Fudge", "kit_hex": "#3E2723", "celeste_photo": "#3A2B28 (US) / #483B35 (SC)", "swatch": "#493A36", "why": "kit hex is redder (a* ~10) than the garment (a* 5-6); renders lean red"},
    {"colour": "Mood Indigo", "kit_hex": "#42516B", "celeste_photo": "#3F4356 (US) / #383D50 (SC)", "swatch": "#343A4E", "why": "kit hex lighter and bluer than the garment"},
]


def worst(legs):
    if not legs:
        return None
    def best_de(e):
        vals = [e["vs_photo"]["dE00"]] + ([e["vs_swatch"]["dE00"]] if e.get("vs_swatch") else []) + ([e["vs_ghost"]["dE00"]] if e.get("vs_ghost") else [])
        return min(vals)
    w = max(legs, key=lambda e: e["vs_photo"]["dE00"])
    wb = max(legs, key=best_de)
    return {"by_photo": {"index": w["index"], "colour": w["expected"], **w["vs_photo"]},
            "by_best_ref": {"index": wb["index"], "colour": wb["expected"], "dE00": round(best_de(wb), 2)}}


def main():
    out = {"generated": "2026-10-06", "agent": "image QC (read-only)",
           "inputs": {"renders": L.DL, "kit": L.KIT, "build_outputs_crosschecked": os.path.join(L.KIT, "outputs")},
           "method": {
               "colour_sampler": "left-leg hip/upper-thigh box per legging (calibrated on legging 1's silhouette, translated by each waistband step; front legging both legs), garment-mask pixels only, reject >14 dE76 from the box median, trimmed mean of the 35-90th L* percentile; identical sampler on Celeste's photos (hand-placed thigh boxes, see refs_rois.png).",
               "metrics": "dE00 overall; dE00_hue_only = L*-matched dE00 (hue+chroma error); dL; dC; dh. References: on-model photo / ghost (primary) and store swatch.",
               "count": "waistband 'staircase' (one flat top edge per legging in the cascade) + visual check",
               "background": "8 edge/corner 32px patches + 48px interior block medians away from the garments",
               "framing": "kit tools/fit_to_site.py crop (imported, replicated offset asserted pixel-identical; equals BUILD outputs/final) -> widget tile: cover into 79.7x100.6 (390) / 130.9x165.4 (1440), translateY(-13px), Customize bar 25/27px; Custom Pack: no lift, no bar.",
               "verdict_rule": __doc__.split("Colour rule used for the verdicts")[1].strip()},
           "tc_reference": M["tc"], "kit_hex_conflicts": KIT_HEX_CONFLICTS, "images": []}
    counts = {}
    for r in M["renders"]:
        v, note = REVIEW[r["file"]]
        counts[v] = counts.get(v, 0) + 1
        legs = r.get("leggings", [])
        item = {"file": r["file"], "job": r["job"], "product": r["product"], "pack": r["pack"], "verdict": v, "notes": note,
                "md5": r["md5"],
                "count": {"expected": r["expect"], "detected": r.get("count_detected", 4 if not legs else None),
                          "method": "staircase+visual" if legs else "visual (folded stack)"},
                "colours_back_to_front": r["colours_back_to_front"],
                "colours": [{"index": e["index"], "expected": e["expected"], "render_hex": e["hex"], "render_lab": e["lab"],
                             "photo_hex": e["photo_hex"], "swatch_hex": e.get("swatch_hex"), "ghost_hex": e.get("ghost_hex"),
                             "vs_photo": e["vs_photo"], "vs_swatch": e.get("vs_swatch"), "vs_ghost": e.get("vs_ghost"),
                             "vs_kit_hex": e["vs_prompt_hex"], "roi": e["roi"]} for e in legs],
                "worst_colour": worst(legs),
                "pairs_render_vs_refs": r.get("pairs"),
                "background": {k: r["background"][k] for k in ("bg_mean_hex", "bg_dE00_vs_DEDDDB", "patch_L_range", "patch_max_dE00_between",
                                                                "interior_block_L_range", "vertical_gradient_L", "horizontal_gradient_L",
                                                                "mid_edges_minus_corners_L", "bg_pixel_L_sd")},
                "background_patches": r["background"]["patches"],
                "group_box_pct_of_render": r["group_box_pct"],
                "fit_to_site": r["fit_to_site"],
                "tile": r["tile"]}
        if r["file"] in RETRY:
            item["retry"] = RETRY[r["file"]]
        if "custom_bands" in r:
            item["custom_bands"] = r["custom_bands"]
        out["images"].append(item)
    out["summary"] = {"judged": len(out["images"]), "phase1_jobs": 24, "verdicts": counts,
                      "regenerate": [i["file"] for i in out["images"] if i["verdict"] == "REGENERATE"]}
    out["black_light_decision"] = {
        "ship": "celeste-ultrasculpt-6pack-black-light (1).png",
        "reject": "celeste-ultrasculpt-6pack-black-light.png",
        "why": "Same colours (Black dE<=0.5, Almond Milk dE 3.5-4.3 in both) and both clean, but the plain file's group is tiny in the tile (49.8% x 42.9%, 28.3px empty band above the Customize bar at 390) while '(1)' sits on TC's standard (75.3% x 67.4%, 3.7px above the bar). The BUILD agent's raw/final already is '(1)' (md5 2d6f51cc68).",
        "plain": next(i["tile"] for i in out["images"] if i["file"] == "celeste-ultrasculpt-6pack-black-light.png"),
        "v1": next(i["tile"] for i in out["images"] if i["file"] == "celeste-ultrasculpt-6pack-black-light (1).png")}
    out["duplicates"] = {"celeste-ultrasculpt-3pack-core (1).png": "byte-identical to celeste-ultrasculpt-3pack-core.png (md5 4f932ef2c3...) - judged once"}
    out["sheets"] = {"tiles": os.path.join(HERE, "tiles_sheet.png"), "contact": os.path.join(HERE, "contact.png"),
                     "ref_rois": os.path.join(HERE, "refs_rois.png"), "ref_colours": os.path.join(HERE, "refs_check.png"),
                     "overlays": os.path.join(HERE, "overlays")}
    json.dump(out, open(os.path.join(HERE, "qc.json"), "w"), indent=1)
    print(json.dumps(out["summary"], indent=1))


if __name__ == "__main__":
    main()
