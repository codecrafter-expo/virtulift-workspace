#!/usr/bin/env python3
"""resolve_swatch_map.py
Merge swatch-color sources into the final custom.pdp_swatch_hex_map value.

Precedence per color label (highest wins):
  1. manual_overrides.json  -- human eyedropper-verified. ABSOLUTE truth.
  2. sampled high|med        -- measured from the swatch image.
  3. interpreted map         -- brand interpretation (clearly labeled, not source-verified).
  4. sampled low             -- measured but uncertain (ranked BELOW a decent interpretation).
  5. (none)                  -- omitted -> Liquid `case` fallback handles + logs it.

Measured is allowed, invented is not: nothing is written without provenance.

Emits to runs/main/output/pdp/:
  pdp_swatch_hex_map.json        (resolved, sorted, _note header)
  swatch_resolution_report.csv   (label, chosen_hex, chosen_source, sampled_hex,
                                  sampled_confidence, interpreted_hex, image_url)
  swatch_review_queue.csv        (only rows needing human eyes: sampled-low | none | ERROR)

Usage:
  python resolve_swatch_map.py --sample   # live-sample the 15 source JSONs then resolve
  python resolve_swatch_map.py            # resolve from cached sample data (no network);
                                          # if none, degrade to interpreted-only + warn
"""
import sys
import os
import csv
import json
import glob

import halara_common as hc
import sample_swatch_hex as sampler
import build_pdp_metafields as bp     # for the canonical 15-slug PDP batch list

LOG = hc.setup_logger("resolve_swatch_map")

INTERPRETED = hc.CONFIG / "pdp_swatch_hex_map_interpreted.json"
OVERRIDES = hc.ROOT / "manual_overrides.json"
OUTDIR = hc.OUTPUT / "pdp"
CACHE = hc.RUN_DIR / "cache" / "swatch"


def source_files(extra_slugs=None):
    """next_data.json files to sample: the 15 PDP-batch slugs plus any extra
    slugs passed in (e.g. a preview set), deduped. NOT the whole catalog."""
    slugs = list(bp.SLUGS) + list(extra_slugs or [])
    seen, out = set(), []
    for s in slugs:
        if s in seen:
            continue
        seen.add(s)
        p = hc.RAW / s / "next_data.json"
        if p.exists():
            out.append(str(p))
    return out

RESOLVED_NOTE = (
    "custom.pdp_swatch_hex_map (RESOLVED). Per-label precedence: "
    "manual_override > sampled(high|med) > interpreted > sampled(low) > omitted. "
    "Measured pixels supersede name interpretations; low-confidence samples rank "
    "below interpretations on purpose. Labels absent here fall through to the "
    "theme's Liquid `case` fallback (grey-proof) and are logged. No hex without "
    "provenance; see swatch_resolution_report.csv."
)


def _load_json(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def load_interpreted():
    d = _load_json(INTERPRETED, {})
    return {k: v for k, v in d.items() if not k.startswith("_")}


def load_overrides():
    """manual_overrides.json -> (hex_overrides, crop_overrides)."""
    d = _load_json(OVERRIDES, {}) or {}
    return (d.get("hex", {}) or {}), (d.get("crop", {}) or {})


def resolve_maps(sampled, interpreted, overrides, labels):
    """Pure precedence merge (no IO). sampled[label] = {hex,confidence,error,image_url}.
    Returns (resolved_map, report_rows, queue_rows)."""
    resolved = {}
    report, queue = [], []
    for label in sorted(labels):
        s = sampled.get(label, {}) or {}
        s_hex = s.get("hex") or ""
        s_conf = (s.get("confidence") or "").lower()
        s_err = s.get("error") or ""
        s_url = s.get("image_url") or ""
        interp = interpreted.get(label) or ""
        ov = overrides.get(label) or ""

        if ov:
            chosen, src = ov, "override"
        elif s_hex and s_conf in ("high", "med"):
            chosen, src = s_hex, "sampled-%s" % s_conf
        elif interp:
            chosen, src = interp, "interpreted"
        elif s_hex and s_conf == "low":
            chosen, src = s_hex, "sampled-low"
        else:
            chosen, src = "", "none"

        if chosen:
            resolved[label] = chosen
        report.append([label, chosen, src, s_hex, s.get("confidence") or "",
                       interp, s_url])
        if src in ("sampled-low", "none") or s_conf == "error":
            queue.append([label, chosen, src, s_hex, s.get("confidence") or "",
                          interp, s_err or s_url])
    return resolved, report, queue


def _source_labels(extra_slugs=None):
    labels = set()
    for f in source_files(extra_slugs):
        for label, _url in sampler.load_colors(f):
            labels.add(label)
    return labels


def _read_cached_sampled():
    """Reconstruct sampled results from a prior raw review CSV (no network)."""
    csvp = OUTDIR / "pdp_swatch_sample_review.csv"
    out = {}
    if not csvp.exists():
        return out
    with open(csvp, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out[row["label"]] = {
                "hex": row.get("hex", ""),
                "confidence": row.get("confidence", ""),
                "image_url": row.get("image_url", ""),
                "error": "" if (row.get("confidence") or "").upper() != "ERROR"
                         else row.get("runner_up", ""),
            }
    return out


def run(do_sample=False, workers=8, extra_slugs=None):
    OUTDIR.mkdir(parents=True, exist_ok=True)
    interpreted = load_interpreted()
    overrides, crop_overrides = load_overrides()
    labels = _source_labels(extra_slugs)
    LOG.info("labels=%d interpreted=%d overrides=%d sample=%s extra_slugs=%d",
             len(labels), len(interpreted), len(overrides), do_sample,
             len(extra_slugs or []))

    sampled = {}
    degraded = False
    if do_sample:
        try:
            sampled = sampler.sample_products(
                source_files(extra_slugs), crop="center", out_dir=str(OUTDIR),
                cache_dir=str(CACHE), workers=workers, crop_overrides=crop_overrides,
                verbose=False)
            n_ok = sum(1 for d in sampled.values()
                       if (d.get("confidence") or "").lower() in ("high", "med"))
            if not sampled or n_ok == 0:
                LOG.warning("Sampling produced 0 high/med results; degrading to interpreted.")
                degraded = True
        except Exception as e:                      # network down etc.
            LOG.warning("Sampling failed (%s); DEGRADING to interpreted-only map.", e)
            sampled, degraded = {}, True
    else:
        sampled = _read_cached_sampled()
        if not sampled:
            LOG.warning("No cached sample data; resolving interpreted-only (no network).")
            degraded = True

    resolved, report, queue = resolve_maps(sampled, interpreted, overrides, labels)

    # resolved map (sorted, with _note)
    payload = {"_note": RESOLVED_NOTE}
    for k in sorted(resolved):
        payload[k] = resolved[k]
    hc.write_json(OUTDIR / "pdp_swatch_hex_map.json", payload)

    hdr = ["label", "chosen_hex", "chosen_source", "sampled_hex",
           "sampled_confidence", "interpreted_hex", "image_url"]
    with open(OUTDIR / "swatch_resolution_report.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(hdr); w.writerows(report)
    qhdr = hdr[:-1] + ["note"]
    with open(OUTDIR / "swatch_review_queue.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(qhdr); w.writerows(queue)

    from collections import Counter
    by_src = Counter(r[2] for r in report)
    summary = {"labels": len(labels), "resolved": len(resolved),
               "by_source": dict(by_src), "review_queue": len(queue),
               "degraded": degraded}
    LOG.info("RESOLVED %d/%d | by_source=%s | review_queue=%d | degraded=%s",
             len(resolved), len(labels), dict(by_src), len(queue), degraded)
    return summary


def main(argv):
    do_sample = "--sample" in argv
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 8
    extra = []
    if "--slugs" in argv:
        extra = [x for x in argv[argv.index("--slugs") + 1].split(",") if x]
    s = run(do_sample=do_sample, workers=workers, extra_slugs=extra)
    print("\n===== SWATCH RESOLUTION =====")
    print("labels: %d | resolved: %d | review queue: %d | degraded(no-network): %s"
          % (s["labels"], s["resolved"], s["review_queue"], s["degraded"]))
    print("by source:", s["by_source"])
    print("out:", OUTDIR)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
