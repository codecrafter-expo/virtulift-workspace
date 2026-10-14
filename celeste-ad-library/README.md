# Celeste creative review library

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

The app is a snapshot. To incorporate later work from the regeneration chats, rerun `npm run sync`, verify, build, and deploy a fresh preview. It does not automatically read live Codex chats. It never generates ads, launches campaigns or claims drafts are approved. Runtime means recorded ad longevity in days; it is not video playback duration, ROAS or verified profitability. Missing companion copy is explicitly labeled.

Search, format/brand/session/status filters, runtime sorting, version switching, carousel navigation, direct links, image downloads, clipboard actions and a filtered Markdown copy export work entirely in the browser. `#ad-5` from the reference gallery maps to `#fb-05`.

`data/library.json` is an allowlisted publication model. `data/media-manifest.json` maps public filenames to the original Desktop-relative media paths for reproducibility. Raw session files, credentials and source-page HTML are not deployed. Images remain ignored under the workspace hard-deny rules; the local assets are uploaded directly to Vercel. Code/data/importer are backed up to GitHub. Rebuilding media from a fresh checkout requires the original local media folders.

## Preview deployment

Read AGENTS.md. Build locally before deploying. The project was linked via `vercel link --yes`; subsequent deployments reuse `.vercel/project.json`. Use `vercel deploy --yes --target=preview` and inspect the returned deployment target. Vercel can automatically classify the first deployment of an empty project as production despite the preview flag. Do not reinitialize the project or assume the flag guarantees the result. The CLI does not support `--skip-domain` for previews. Never use production/promote/alias commands without the owner's approval. `vercel.json` disables Git-triggered deployments, and pages carry noindex directives. Vercel's account-level preview protection remains unchanged.
