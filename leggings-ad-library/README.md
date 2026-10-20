# leggings-ad-library

Source for the Vercel project **`leggings-ad-library`** → https://leggings-ad-library.vercel.app

A static SPA (no build step): plain HTML, CSS and JS served as-is.

## Research mirror workflow

The [landing-page copy workbench](https://leggings-ad-library.vercel.app/#/research/landing-page-copy%2Findex.html)
adds the 20 October strategy-to-page proposal: 20 copy modules, wording rationale,
Schwartz references, an audit of the actual product page, and proof/release decisions.
It is a review artifact; it does not change the Shopify storefront.
Recreate its authored content with `python scripts/build-landing-copy-plan.py`
before rebuilding the research mirror. `scripts/capture-landing-copy.py` performs
the optional read-only live-page refresh using the mandatory CelesteQAbot header;
it requires BeautifulSoup (the local audit installation is ignored).
The full authored copy/audit/UI snapshot is backed up in
`scripts/landing-copy-snapshot/`; the authoring script restores missing files from
that snapshot before generating its copy documents.

The [Research tab](https://leggings-ad-library.vercel.app/#/research) brings the
Schwartz research workspace into the existing library. Start with the
[decision dossier](https://leggings-ad-library.vercel.app/#/research/decision-dossier%2Findex.html)
or [evidence explorer](https://leggings-ad-library.vercel.app/#/research/evidence-explorer.html).
The [standalone research hub](https://leggings-ad-library.vercel.app/research/)
also provides grouped sections, searchable files, readable documents and data,
customer reviews, media and historical research waves. Existing dossier and
explorer layouts retain their original colors and formatting.

This is a mirror of the saved **19 October 2026 research snapshot**, not a fresh
scrape. Its source is
`C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2`.
The original research export contained **2,830 source files**: the 2,827 workspace files plus three
book-foundation notes and planning files from the parent folder. It includes
**725 captured reviews**, 682 image files across review media and research sheets,
and seven original HTML pages. The 20 October copy workbench adds 11 source files,
bringing the current export to **2,841 files and eight HTML pages**.
Full review bodies load from the hosted archive;
they do not require selecting a folder on the original computer. Collection
limits, contradictory evidence and unavailable video files remain documented.

Rebuild, check and deploy the mirror from this checkout, which holds the complete
site media:

```powershell
python scripts/build-research.py
python scripts/check-research.py
python scripts/deploy-research.py prepare
python scripts/deploy-research.py preview
python scripts/deploy-research.py promote
python scripts/deploy-research.py verify
```

`build-research.py` copies the snapshot without editing its source, preserves
original assets, adapts local paths and reader behavior for hosting, and records
transformations and source/output hashes in `research/manifest.json` and
`data/research-import.json`. It supports `--source` for an explicitly selected
replacement snapshot. `check-research.py` checks file hashes, links, JSON,
inventory counts and hosted review loading; its report is
`.audit/research-mirror/qa.json`.

`deploy-research.py prepare` creates a staging snapshot based on the current
production deployment, retaining unrelated production files and adding the
Research surface. `preview` uploads that prepared snapshot. Check the preview's
Research navigation, dossier tabs, review search, media and the existing library
before `promote` assigns production. `verify` compares the resulting deployment
against the prepared file manifest and records any unrelated changes. The
deployment commands share the existing exporter lock and keep receipts under
`.audit/research-mirror/`. This is an explicit rebuild/deployment workflow; it
does not create a recurring research scrape or schedule.

If promotion creates a production build but is interrupted before alias connection,
run `python scripts/deploy-research.py resume`, then `verify`. Resume checks the
saved build's project and full file inventory before connecting it; it does not
create another production build. CLI output uses UTF-8 on Windows.

Generated `research/`, `.research-build/` and `.audit/` are ignored by Git.
The build scripts, UI templates and `data/research-import.json` are versioned;
the generated mirror is included in Vercel uploads. Preserve the source snapshot
and media locally so the export remains reproducible. Never deploy a partial
checkout that omits the existing site assets.

The hosted research is on a **public URL**. Its `noindex, nofollow, noarchive`
headers discourage search indexing; **noindex is not authentication or access
control**. Source URLs, review IDs and evidence qualifications remain available,
while local machine receipts are minimized for the hosted copy.

## Foreplay Static Winners

The navigation route `#/foreplay-static-winners` embeds a same-origin static export
at `/foreplay/`. It includes the complete Celeste creative review interface, its
98 original records, 89 ads with drafts, 338 original media files, revisions,
carousel cards, filters, copy downloads, and explicit blocked-generation labels.
Nine ads still have no generated image; this integration does not generate or approve ads.

Rebuild this snapshot from the sibling `celeste-ad-library` before deploying:

```powershell
python scripts/build-foreplay.py
```

Requires the sibling project's installed Node dependencies and Python Pillow.
The exporter works in ignored `.foreplay-build/`, preserving the source preview.
It copies original media unchanged and generates WebP previews for faster display.
`data/foreplay-import.json` records the source timestamp and original file hashes.
The generated `foreplay/` directory stays out of Git but is included in Vercel uploads.
The source library's existing 15-minute heartbeat now invokes
`python scripts/auto-sync-foreplay.py` from this directory after updating the source.
The owner authorized these automatic production updates on October 14, 2026.
Unchanged snapshots do not rebuild or deploy. Failed destination updates remain
pending and retry even when the source preview is already current. The runner checks
the linked project, preserves the live site's other files, detects concurrent
changes, verifies all imported media and the production alias, then records success
in ignored `.audit/foreplay-sync-state.json`. The open tab checks for new snapshots
every minute and refreshes its embedded library when an update is available.
Run `python scripts/test-auto-sync-foreplay.py` for the runner's regression checks.
Scheduling requires the local computer and Codex scheduler to be available.
Never deploy without the complete
`img/`, `live/`, `workflow/`, and generated `foreplay/` assets present -
`scripts/preflight-deploy.py` enforces this.

Before this integration, the local shell, all JavaScript and CSS, and all five
site datasets were compared byte-for-byte with production and matched.
Production before this change: `dpl_3e5dVQiWhpxbfLhvkVgh6qZfsetq` (rollback target).
The owner explicitly authorized adding and deploying this tab on 2026-10-14.

```
index.html      shell + nav
app.js          Dashboard / Library / Favorites  (competitor ad library, 4,017 ads)
live.js         Live ad data tab                 (our own Meta account, 585 ads)
styles.css      all styles; the live tab's block is at the bottom
data/
  ads.json      4,017 competitor ads             (Foreplay-sourced)
  top10.json    per-format recommended picks
  meta.json     format + brand counts
  live-ads.json our Meta ad account, built by the pull scripts below
img/thumb/*     7,169 competitor thumbnails
img/full/*      181 full-size competitor images
live/poster/*   345 poster frames for our ads    (webp, 270px wide)
live/clip/*     61 hover preview clips           (mp4, 300px wide, 4s, muted)
```

## Where this source came from — read before deploying

**This tree was reconstructed on 2026-10-14 by mirroring the live deployment**, because no
local source could be found on this machine (searched the whole user profile for
`app.js`, `ads.json`, `top10.json` — nothing). Everything under `img/` and the three
original `data/*.json` files were downloaded from the production URL; `index.html`,
`app.js` and `styles.css` were downloaded and then patched to add the Live ad data tab.

Two consequences:

1. **If the real source exists somewhere else** (another machine, a private repo), this
   folder is a fork of it. Deploying from here would overwrite whatever that source last
   shipped, and a later deploy from the original would delete the Live ad data tab. Find
   and reconcile the original before treating this as canonical.
2. A Vercel deployment replaces the entire file set, so every one of the 7,350 images has
   to stay in this folder. Do not prune `img/` to save space.

## The Live ad data tab

Adds a fourth tab after Favorites showing every ad our own Meta account has run
(`act_1197919442286046`, 585 ads, 2025-12-15 → 2026-10-10, $11,443.69 spend, 105 purchases).

- **Soft metrics pane (left)** — cost efficiency (CPM, CPC, cost/LPV, cost/ATC) and
  attention (CTR, thumbstop, hold, thruplay, engagement). 35 columns, 14 shown by default.
- **Hard metrics pane (right)** — ROAS, purchases, revenue, CPA, AOV and the funnel.
  16 columns, 11 shown by default.
- The two panes are fixed-height scrollers whose **vertical scroll is mirrored in JS**, so a
  row reads across both at once. Horizontal scroll stays independent per pane. Both panes
  use a hard 64px row height — if you change the identity cell, keep the heights equal or
  the panes drift apart as you scroll.
- **Hover a creative to play it.** The `<video>` is created on `mouseover` and destroyed on
  `mouseout`, so 585 rows do not load 585 videos. Click any creative for the full clip,
  the ad copy and an Instagram link.
- Column visibility persists per pane in `localStorage` under `legads.livecols.v1`.
  "Reset columns" restores the defaults.
- Sort with "Sort by best" on either pane, or click any column header.

### Rebuilding `data/live-ads.json`

The pull scripts live in the session scratchpad, not here. In order:

1. `pull_life.py` — lifetime ad-level insights + creative metadata from the Graph API.
2. `pull_daily.py` — per-day rows in monthly chunks (one request for the whole span 500s).
3. `build.py` — merges them, derives every rate, maps each ad to a local source file.
4. `media.py` — posters + hover clips, deduped by source (64 unique files → 61 clips).
5. `emit.py` — percentile scores and the final JSON.

Credentials come from `BrandSearch-pipeline/.env` (`META_ACCESS_TOKEN`,
`META_AD_ACCOUNT_ID`). All five scripts are read-only against the ad account.

Local sources for the hover clips:
`Downloads/Facebook Creatives/`, `Downloads/UGC Creative Angles/`, and
`BrandSearch-pipeline/Making Creatives/analysis/halara_meta_ads_2026-09/videos/<tiktok_id>.mp4`.
The ad name maps to the filename; `WK3-CA-06 | 7601616411261275447` resolves by its TikTok id.
239 of 585 ads get a clip (67% of spend); the rest fall back to the Meta thumbnail because
the Graph **video node returns `(#10) Application does not have permission`** with this token.

## Reading the numbers

Meta Graph API, 7-day click / 1-day view attribution, account time zone America/Chicago.

- **Add-to-cart is inflated** in this account by duplicate Meta senders and internal
  (Bronx) traffic. It is a relative signal between ads, never an absolute count.
- **Purchases are FB-pixel.** The CAPI duplication defect measured 1.07, not 1.6x, over
  Aug 27 – Sep 10, so no haircut is applied.
- **Thumbstop is 3-second views ÷ impressions.** It is not `video_play_actions`, which sits
  near 95% on every video because it counts autoplay starts.
- Rates are left blank below the volume floor rather than computed on a tiny denominator.
  Scores need ≥800 impressions (soft) or ≥$50 spend (hard).

## Running locally

```bash
python -m http.server 8781
```

Then open http://127.0.0.1:8781/#/livedata. There is no build step. If styles look stale,
the browser is caching `styles.css` — use a fresh port.

## Deploying

```bash
python scripts/preflight-deploy.py && vercel deploy --prod
```

**Always run the preflight.** A Vercel deployment replaces the entire file set, so deploying
from a tree that is missing `img/`, `live/`, `workflow/` or the generated `foreplay/` deletes
those ~8,500 files from production. The media is gitignored, which means **every `git worktree`
copy of this repo looks complete to git and is missing all of it** - that is the trap the
preflight exists to catch. It checks the Vercel project link, the code and data files, and the
media counts, then exits non-zero listing anything missing. `auto-sync-foreplay.py` calls the
same check before it touches the network, so the automated path is covered too.

Deploy from the checkout that holds the media, not from a worktree.

Production is a **public URL**, so treat a deploy as publishing and get approval first.
`vercel.json` sets `git.deploymentEnabled: false`, so pushing to GitHub does not deploy.
Use `vercel deploy` without `--prod` for a preview URL.

`vercel.json` sends `X-Robots-Tag: noindex, nofollow, noarchive` for the Foreplay snapshot
via the single `/foreplay/:path*` rule. Verified against production on 2026-10-14: that one
rule covers `/foreplay`, `/foreplay/`, `/foreplay/index.html` and any path beneath it, and
nothing outside `/foreplay` receives the header. If a request appears to be missing the
header, check `X-Vercel-Cache` before changing the config - a stale edge-cached response is
the likelier explanation.
