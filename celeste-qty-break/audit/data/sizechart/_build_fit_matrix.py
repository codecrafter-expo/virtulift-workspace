"""Turn the raw Halara sizeChart payloads into the canonical fit_matrix shape, with provenance,
and record which garments have NO matrix at all.

Reads  audit/data/sizechart/halara_matrix_probe.json  (written by _probe_halara5.py)
Writes audit/data/sizechart/halara_fit_matrix.json

halara.com is not a Celeste host, so the CelesteQAbot UA rule does not apply to those requests.
Nothing here invents a band: a product with an empty bodySizeGuide gets matrix = null.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# Which Halara garment is the counterpart of which Celeste product. Measured, not assumed:
# the straight candidate's own length groups are "7/8 Length" / "Full Length", exactly Celeste's
# straight pack axis, and its Body Measurements match Celeste's straight pack metafield row for row.
GARMENTS = {
    "straight_163228": {
        "halara_product_id": 163228,
        "halara_name": "Halara UltraSculpt High Waisted Tummy Control Pocket Shaping Training Leggings",
        "halara_url": "https://www.halara.com/products/everyday-leggings-high-rise-full-length-side-pocket",
        "halara_length_groups": ["7/8 Length", "Full Length"],
        "celeste_counterpart": "straight pack 7999863226419 (and its donor PDP)",
    },
    "plus_187337": {
        "halara_product_id": 187337,
        "halara_name": "Halara High Waisted Side Pocket Plus Size Shaping Training 7/8 Leggings",
        "halara_url": "https://www.halara.com/products/High-Waisted-Side-Pocket-Plus-Size-Shaping-Training-7-8-Leggings",
        "halara_length_groups": ["7/8 Length", "Full Length"],
        "celeste_counterpart": "plus pack 8003770712115 (and donor 7988999553075)",
    },
    "bootcut_303582": {
        "halara_product_id": 303582,
        "halara_name": "Halara UltraSculpt SoCinched High Waisted Tummy Control Side Pocket Shaping Yoga Slight Flare Leggings 10-642",
        "halara_url": "https://www.halara.com/products/SoCinched-High-Waisted-Tummy-Control-Side-Pocket-Shaping-Yoga-UltraSculpt-Slight-Flare-Leggings-10-642",
        "halara_length_groups": ["Regular", "Extra Petite", "Petite", "Tall", "Extra Tall", "Ultra Tall"],
        "celeste_counterpart": "bootcut 7844806590515 (LIVE - read only)",
    },
}


def to_canonical(rows, in_sort, cm_sort, source):
    """Halara ships one flat row list carrying BOTH units (row.unit == 'in' | 'cm')."""
    if not rows:
        return None
    out = {"source": source}
    for unit, sort in (("in", in_sort), ("cm", cm_sort)):
        cols = [c for c in (sort or []) if c not in ("Height", "Length")]
        band = []
        for r in rows:
            if str(r.get("unit", "")).lower() != unit:
                continue
            cells = {}
            for c in cols:
                v = str(r.get(c, "") or "").strip()
                cells[c] = v
            band.append({"height": str(r.get("height", "") or "").strip(),
                         "group": str(r.get("length", "") or "").strip(),
                         "cells": cells})
        if not band:
            continue
        out[unit] = {
            "axis_y": "Height (in)" if unit == "in" else "Height (cm)",
            "axis_x": "Weight (lbs)" if unit == "in" else "Weight (kg)",
            "columns": cols,
            "rows": band,
            "empty_cell": "-",
        }
    if "in" not in out and "cm" not in out:
        return None
    return out


def main():
    probe = json.load(open(os.path.join(HERE, "halara_matrix_probe.json"), encoding="utf-8"))
    res = {
        "_what": "The Height x Weight fit matrix, per garment, in the canonical fit_matrix shape "
                 "consumed by snippets/clx-pack-sizechart.liquid and tools/normalise_size_chart.py.",
        "_captured": "2026-10-08",
        "_method": "https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart?productId=<pid>"
                   "&bodyInseam=<groupName>&productInseam=<groupName>, body.data.data.bodySizeGuide, "
                   "column order from inBodySizeGuideSort / cmBodySizeGuideSort. halara.com is not a "
                   "Celeste host so no CelesteQAbot tag applies.",
        "_rule": "A garment whose bodySizeGuide is empty has NO matrix. The Size Guide section must "
                 "not render for it, and no band may be borrowed from another garment.",
        "garments": {},
    }
    for key, meta in GARMENTS.items():
        calls = probe["api"].get(key) or []
        best = None
        for c in calls:
            if c.get("bodySizeGuide_rows"):
                best = c
                break
        entry = dict(meta)
        entry["sizeGuideType"] = (calls[0].get("sizeGuideType") if calls else None)
        entry["groups_probed"] = [c.get("group") for c in calls]
        entry["matrix_rows_returned"] = max([c.get("bodySizeGuide_rows") or 0 for c in calls] or [0])
        if best:
            source = {"brand": "Halara", "product_id": meta["halara_product_id"],
                      "product_name": meta["halara_name"], "url": meta["halara_url"],
                      "length_group": best.get("group"), "captured": "2026-10-08",
                      "api": "mall-goods-rest/api/v1/sizeChart -> bodySizeGuide"}
            entry["matrix"] = to_canonical(best["bodySizeGuide"], best.get("inBodySizeGuideSort"),
                                           best.get("cmBodySizeGuideSort"), source)
            m = entry["matrix"]
            entry["shape"] = {"rows": len(m["in"]["rows"]), "columns": len(m["in"]["columns"]),
                              "groups": [r["group"] for r in m["in"]["rows"]]}
        else:
            entry["matrix"] = None
            entry["why_no_matrix"] = ("Halara returns sizeGuideType=%s and an EMPTY bodySizeGuide for "
                                      "every length group probed. There is no matrix to port."
                                      % entry["sizeGuideType"])
        res["garments"][key] = entry

    res["verdict"] = {
        "straight_pack": "NO fit matrix. Halara 163228 - the garment that matches it on every axis - "
                         "ships sizeGuideType=2 but an empty bodySizeGuide. Size Guide must not render.",
        "plus_pack": "NO fit matrix. Halara 187337 ships sizeGuideType=0 (the type that suppresses the "
                     "section on Halara's own PDP). Size Guide must not render.",
        "bootcut": "The ONLY matrix Halara publishes in this family (303582): 5 rows x 11 weight bands, "
                   "no Ultra Tall row. Its rows are Halara BODY-HEIGHT fit groups (Extra Petite .. Extra "
                   "Tall) tied to a 31 in inseam garment Celeste does not sell under that axis, so it "
                   "cannot be attached to the straight or plus pack without asserting another garment's "
                   "fit. Kept here as the owner's reference, not wired in.",
    }
    with open(os.path.join(HERE, "halara_fit_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    for k, v in res["garments"].items():
        print("%-18s sizeGuideType=%-4s matrix_rows=%-3s %s"
              % (k, v["sizeGuideType"], v["matrix_rows_returned"],
                 json.dumps(v.get("shape")) if v.get("matrix") else "NO MATRIX"))
    print()
    for k, v in res["verdict"].items():
        print("%s: %s" % (k, v))


if __name__ == "__main__":
    main()
