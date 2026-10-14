# Celeste creative review library

Availability audit (October 14): all 338 imported original and generated image assets decoded successfully through the authenticated Vercel image renderer. All 173 generated source files also matched the deployment inventory. The library contains 89 of 98 ads with generated edits; nine source compositions remain blocked. See `availability-audit.json` for the exact missing slots. Existing-image availability is separate from generation completion and final creative approval.

Run `python scripts/audit-live-media.py --authenticated` to check a protected preview using the installed Vercel CLI account. An unauthenticated login response is an audit access limitation, not a broken image. The script saves its detailed results under `.sync/` and never changes access settings.

Next.js App Router + TypeScript + Tailwind. No database. The layout follows the owner's `features-benefits-test/recreation-v2/GALLERY.html` reference: paired original/recreated images, original/adapted copy, edit prompts and source runtime.

## Run

```
npm ci
npm run sync
npm run build
npm start
```

`npm run dev` starts development. `node scripts/verify-library.mjs` verifies source links, runtimes, media availability, archived offers and known review flags. The Python importer expects this project to remain on Desktop beside `leggings-research`.

## Data and scope

The importer reads (without changing) the 30-ad October 13 offer-refresh manifest, the 15-ad historical recreation-v2 package, and the top-three-per-format selection and carousel records. Historical versions are grouped under their original. It copies existing assets byte-for-byte, preserves source/adapted copy as plain text, and retains missing outputs and known quality issues. HTML from source captions is displayed as text, never executed.

The Codex heartbeat checks saved regeneration outputs every 15 minutes while the computer and local Codex scheduler are available. It can inspect regeneration sessions to discover new batches and extend the importer when needed. Only curated ad records and their saved assets enter the library; raw chat transcripts are never published. It never generates ads, launches campaigns or claims drafts are approved. Runtime means recorded ad longevity in days; it is not video playback duration, ROAS or verified profitability. Missing companion copy is explicitly labeled.

## Automatic refresh

The same runner now automatically refreshes the Foreplay Static Winners tab at
https://leggings-ad-library.vercel.app/#/foreplay-static-winners after source sync.
The source remains Preview only; the owner separately authorized that destination's
production updates. A failed destination refresh is retried on the next run even
when the source did not change. The destination rejects mismatches in existing
non-Foreplay files, verifies source stability and uploaded hashes, and records
success only after the production alias resolves to the verified deployment.

`copy-policy.json` supplies reviewed product/offer wording and 60 specific creative
angles for missing copy. Existing nonempty copy and archived offers are retained;
every ad, current revision, carousel card and card revision gets complete primary
text, headline and description. Newly added records get the policy's default angle.
The store offer was verified on October 14, 2026; revise this policy when it changes.
The UI displays the selected card revision's copy and includes ad-level adaptation
in the copy-document export. `test-copy-adaptations.py` checks copy preservation.

`npm run sync:check` reports changes without building or deploying. `npm run sync:auto` fingerprints configured sources, waits for files to settle, imports saved revisions, validates records, builds locally and deploys to the existing Vercel project. It independently inspects the Preview target before recording success. A process lock prevents overlapping runs. Unchanged sources skip builds and deployments. New manifests require an adapter rather than guessing associations; the scheduled Codex task handles that review. An unexpected drop in the ad count stops deployment for review. Failures leave the previous preview available.

Configuration is in `auto-sync.json`. Local deployment state and locks live in ignored `.sync/`; no credentials are stored there. The current preview URL is recorded in `.sync/state.json`. The owner authorized the stable preview URL https://celeste-creative-library-preview-virtulift.vercel.app on October 14, 2026. Every successful refresh points this address only at the independently verified Preview deployment. Reload the current library URL to see a newer deployment; an old deployment-specific URL remains a historical snapshot. Run `python scripts/test-auto-sync.py` to exercise deployment and no-change guards.

Search, format/brand/session/status filters, runtime sorting, version switching, carousel navigation, direct links, image downloads, clipboard actions and a filtered Markdown copy export work entirely in the browser. `#ad-5` from the reference gallery maps to `#fb-05`.

`data/library.json` is an allowlisted publication model. `data/media-manifest.json` maps public filenames to the original Desktop-relative media paths for reproducibility. Raw session files, credentials and source-page HTML are not deployed. Images remain ignored under the workspace hard-deny rules; the local assets are uploaded directly to Vercel. Code/data/importer are backed up to GitHub. Rebuilding media from a fresh checkout requires the original local media folders.

## Preview deployment

Read AGENTS.md. Build locally before deploying. The project was linked via `vercel link --yes`; subsequent deployments reuse `.vercel/project.json`. Use `vercel deploy --yes --target=preview` and inspect the returned deployment target. Vercel can automatically classify the first deployment of an empty project as production despite the preview flag. Do not reinitialize the project or assume the flag guarantees the result. The CLI does not support `--skip-domain` for previews. Never use production/promote/alias commands without the owner's approval. `vercel.json` disables Git-triggered deployments, and pages carry noindex directives. Vercel's account-level preview protection remains unchanged.
