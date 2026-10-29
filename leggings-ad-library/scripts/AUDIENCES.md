# Live Ad Data audience report

The Live Ad Data tab includes a collapsed-by-default audience testing plan. Opening it loads `/audiences/` in a frame; closing it unloads the frame and stops playback. A full-page report and CSV downloads are also available.

The October 28, 2026 research snapshot contains 30 ranked US interest groups, exact interest IDs and audience estimates, 30 unique BOGO images with five copy variations each (90 group placements and 450 copy assignments), and 23 supplied videos with creative matches and review notes. Rankings are editorial test priorities, not measured audience performance.

## Rebuild

Run `python scripts/build-audience-public.py` from this project. It reads `scripts/bogo-interest-groups-2026-10-28/`, verifies source video hashes, copies MP4s and filmstrips, reuses hosted Foreplay images, rewrites playback links, and checks report counts and links. Videos exceeding the hosting limit get a clearly labelled smaller playback copy; source files remain unchanged. The generated `audiences/` directory is ignored by Git. Keep the original render folders available for rebuilding.

Every video must retain an original-file handoff: local source path, OneDrive-relative path, original bytes/SHA-256, hosted bytes/SHA-256, and whether the web file was optimized. Publish these in the HTML and `original-video-sources.csv/json`, with `META-UPLOAD-HANDOFF.md`. Local paths are included at the user's explicit request. Do not invent OneDrive sharing URLs or imply that a local OneDrive path is remotely accessible. A remote uploader can use byte-identical hosted originals, but must obtain the actual source through a sharing link or attachment for optimized files. Never silently substitute a playback copy for the original Meta creative.

## Deploy

Run `python scripts/deploy-audiences.py prepare`, then `preview`, `promote`, and `verify` as separate commands. Publishing must be within the user's requested scope. Preparation preserves the exact current production files except `live.js`, the audience report, and additive cache/robots headers. It does not publish unrelated local edits. The shared Foreplay deployment lock prevents simultaneous deployment operations; retry later if another operation holds it.

Preparation and promotion reject a changed production baseline. Re-prepare and preview if another task has published in the meantime. `resume` finishes an already-recorded interrupted promotion without creating another deployment. Audit manifests, baseline deployment identity, and verification receipts are stored in `.audit/audience-deployment/`. Verification compares all deployed file hashes, checks the report downloads, and checks all 23 public MP4 responses and sizes.

No Meta campaigns or targeting settings are created or activated by this integration.
