# Leggings customer research — Schwartz foundation

Current working package for Phases 1 and 2, collected October 19, 2026. Main desire and advertising angle remain unselected.

Start with [latest findings](latest-findings.md), the [interactive evidence explorer](evidence-explorer.html), or the [Amazon review reader](review-archive/review-browser.html). The full [Schwartz comparison](schwartz-desire-comparison.md) preserves supporting cases, contradictions, awareness distinctions and product proof requirements.

The [capture status](research-capture-status.md) explains partial coverage, counting units, incomplete review bodies and failed video downloads. Historical wave snapshots retain their historical totals; use the current root files for the latest analysis.

## Rebuilding the local views

From this folder, run:

~~~text
node wave-3/build-review-browser.mjs
node wave-3/refresh-explorer.mjs --dry-run
node wave-3/refresh-explorer.mjs
~~~

The review reader embeds metadata, not review bodies. Its local folder chooser loads the existing review-archive records when requested. Both view scripts use relative project paths and make no network calls.

The separate archive recovery script depends on this thread's original local CUA transcript and observed download files. It does not perform fresh scraping. Preserve existing archive records when that local source is unavailable.

## Backup scope

The original working folder stays in the Codex visualization workspace. A copy is stored under Desktop/leggings-research/schwartz-foundation-20261019 for the existing private workspace repository. Text reports, review records, metadata and scripts are versioned. The repository's standing hard-deny rules exclude raster media: the 83 saved image files remain local, with their URLs, paths and hashes preserved in versioned manifests. No book PDF, credentials, account navigation or full thread transcript is included.
