# Rebuild-Verification Harness — Phase-1 Gate Referee

Turns the Phase-1 advancement gate ("≥90% of sections rebuild visually faithfully
from the manifest alone, AND every section has a populated token-mapping") into an
objective, repeatable number. It reconstructs each captured section two ways,
renders them in the **same pinned Chromium** as capture, and pixel-diffs against
the original captured screenshots.

> It does **not** modify the capture pipeline and does **not** start Phase 2. It
> reads already-captured data and runs with **zero network egress to brand sites**.

## Run

```bash
# verify everything captured locally (OUT_DIR mirror), SSIM gate at 0.90
python -m competitor_capture.verify

# a single brand / page / section
python -m competitor_capture.verify --target skims.com
python -m competitor_capture.verify --target skims.com:homepage
python -m competitor_capture.verify --source db --target 1234     # numeric id => DB

# read from Supabase instead of the local mirror; gate on MAE
python -m competitor_capture.verify --source db
python -m competitor_capture.verify --metric mae
```

Config lives under the `verify:` block of `config.yaml`; every key is overridable
by env (`SOURCE`, `TARGET`, `FIDELITY_METRIC`, `PASS_THRESHOLD`, `GATE_PCT`,
`IGNORE_AA_PX`, `RENDER_SETTLE_MS`, `REPORT_DIR`) or the CLI flags above. Blob
bytes always come from object storage (our own infra — that is not "brand
network"); both sources cache blobs under `<REPORT_DIR>/_blobs`.

**Run it in the SAME Docker image as capture** so fonts match — otherwise text
reflows and tanks scores for non-design reasons.

## What it produces (in `REPORT_DIR`)

- `verification_report.html` — per section×viewport: **original | raw rebuild |
  token rebuild | diff heatmap** + the four scores, grouped by brand/page,
  sortable by score. This is what you actually look at.
- `verification.csv` — one row per section×viewport with every metric (track
  across runs).
- `gate_summary.json` — the machine verdict: overall pass/fail, % sections
  passing, worst-10 sections, token-coverage %, missing-asset and render-error
  counts.
- `run.log`, plus `images/` (thumbnails + heatmaps) and `_render/` (the actual
  reconstructed HTML docs, for hand-inspection).

## The two rebuilds

1. **RAW** — section HTML + de-scoped CSS + content-addressed assets, rebuilt
   from the manifest alone. Tests **capture fidelity** (did we store enough?). We
   render *both* the authored-CSS and computed-CSS layers and keep the better
   score, reporting which layer won (`raw_best_layer`) — that tells you whether
   the ~85-property computed set or the matched-rules set rebuilds more reliably.
2. **TOKEN** — the computed layer with every raw value in `token_map` swapped for
   its OUR-token concrete value (`token_resolve`). Tests the **fidelity target**
   (does our-token rendering still hold the design?). Neutrals collapse to clean
   greyscale and brand colors to our reference palette — so it *should* differ;
   SSIM tolerates "different on purpose", MAE does not (that's why SSIM is the
   default gate metric and both are reported).

## How to read the result

- **raw fails, token n/a** → capture didn't store enough (missing CSS layer,
  missing asset, bad slicing). Fix `css_resolve.py` / `assets.py` / `slice.py`,
  re-capture.
- **raw passes, token fails** → capture is faithful but the our-token mapping
  distorts the design (neutral ramp swallowing a brand color, wrong spacing snap).
  Fix `tokens.py` / `token_scale.py`.
- **both pass** → that section clears the gate.
- **mobile (390) far worse than desktop** → the documented "mobile screenshot
  matched by slice order" shortcut is misaligning. This harness is how you SEE it;
  if widespread, that's the Phase-1 fix to make before `--full` / Phase 2.

A blob that's referenced but missing is recorded as a finding (missing-asset
count, or a render error), never a crash — a missing blob is itself a
capture-fidelity result.

## Caveats

- A perfect pixel match isn't the goal for the **TOKEN** rebuild — it *should*
  differ where our tokens differ. SSIM tolerates that; MAE flags it. Report both
  so you can judge "different on purpose" vs "broken".
- **Fonts must match capture.** Run verification in the same pinned Docker image
  as capture or text reflows and scores drop for non-design reasons.
- This harness proves **static rebuild fidelity only**. Behavior/interaction
  fidelity is not testable until after Phase 2 — a green gate here is **not**
  "fully rebuildable", only "statically rebuildable".
- Shadow tokens carry only a blur bucket, so the TOKEN rebuild leaves raw shadow
  values in place (it can't reconstruct a full shadow string from a token); this
  is not counted as an unmapped value.
