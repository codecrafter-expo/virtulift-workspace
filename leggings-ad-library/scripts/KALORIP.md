# KaloRIP video library

The `#/kalorip` tab contains the 23 supplied quality renders: seven from
`top20_quality_v1` and sixteen from `batch2_quality_v1`. Each video has five
individually selected primary texts, five offer headlines and five credibility
descriptions, all copied exactly from Foreplay Static Winners.

`kalorip-selections.json` records the visual review, spoken-content summary,
five source ad IDs and the reason each primary text fits that specific video.
`data/kalorip.json` records exact field-level provenance and video SHA-256 hashes.
The UI preserves line breaks and Unicode emphasis and offers individual-field,
whole-variation and five-variation clipboard buttons. Likes are local to the
browser. Poster cards do not preload 559 MB of videos; opening a popup loads
only the selected video's metadata and its native player.

## Rebuild

1. `python scripts/prepare-kalorip.py` inventories the exact supplied paths and
   produces timestamped review sheets under `.audit/kalorip-review/`.
2. `python scripts/transcribe-kalorip.py` transcribes locally using an installed
   model. Existing transcripts are reused. Review the frames and transcript;
   edit the per-video selection policy before building.
3. `python scripts/build-kalorip.py` copies the original MP4 bytes, extracts
   posters and creates the public manifest. It refuses changed source videos
   or missing transcripts. Raw media is ignored by Git and remains in the
   supplied folders and deployed static assets.
4. `python scripts/integrate-kalorip.py` adds the route, script, stylesheet and
   cache headers without replacing other tabs.
5. `python scripts/check-kalorip.py` checks all 23 hashes and 115 variations,
   including exact source text, five distinct fields per video, and separation
   of offer headlines from credibility descriptions.

## Deployment

Use `deploy-kalorip.py prepare`, then `preview`. It starts from the actual live
Vercel file inventory, restores differing local files from production, and
applies only KaloRIP integration. Review the preview, then use `promote` and
`verify`. These steps share the Foreplay export lock. Verification checks the
complete deployed inventory, preservation of unrelated assets and public
availability of every video. `resume` reconnects an already-created promotion
after an interruption. No scheduler or campaign is created.

The supplied media is not rewritten. Clip 32 retains its spoken $30 price;
its attached copy uses the library's two-pairs-for-$49.95 BOGO offer. The
video's review notes record that discrepancy. Other single-pair sale language
is also documented beside the selected bundle offer.

## Original-quality upload handoff

Every card and popup has an Original file disclosure with the exact supplied
local path, OneDrive-relative path, filename, resolution, byte size and SHA-256.
Copy upload handoff includes these details and the original Vercel MP4 URL.
The OneDrive-relative path is not a public share link; the receiving tool needs
local or OneDrive access. The header links the machine-readable manifest for
all 23 videos and their copy selections. Downloads retain the source bytes.

Clip 07 exceeds Vercel's 100 MB per-file limit. It is hosted as three raw byte
parts, with ordered URLs and checksums in the manifest. Playback and download
reassemble the exact original and verify its SHA-256; no smaller encode is used.
The published `kalorip/retrieve-original.py` helper retrieves any original with
Python 3, verifies every part and the complete file, and refuses to overwrite a
different existing file. Example: `python retrieve-original.py 07`.

For an authorized release after local UI verification, `deploy-kalorip.py publish`
prepares the latest production baseline and holds one shared sync lock through
preview, promotion and full verification. Upload progress is recorded in
`.audit/kalorip-deployment/upload-progress.log`. Lock contention waits safely;
production files are verified in parallel before the snapshot is uploaded.
