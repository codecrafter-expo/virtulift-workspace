# Virtulift / Celeste L'Amour — workspace

Single monorepo for the working projects on this machine. Folders are **not relocated** —
every path here matches what scripts, scheduled jobs and memory notes already reference.
Organization is logical (this index + an allowlist `.gitignore`), never by moving files.

`.gitignore` uses an **allowlist**: everything is ignored until opted in. Secrets, media
and vendored binaries are hard-denied at any depth, so a leak takes an explicit edit.

## Commerce / Shopify

| Project | What it is |
|---|---|
| `celeste-bundle-sourcing` | Supplier/margin models, offer previews, and the unpublished V7 Shopify product/template derived from V3 |
| `celeste-shopify-theme` | Main theme working copy |
| `celeste-live-theme-145901649971` | Mirror of the published live theme |
| `celeste-lamour-theme-v1-0-0-backup` | Rollback snapshot |
| `celeste-cart-simplify` | True Classic cart replica. Patch script is **not idempotent** |
| `celeste-checkout-functions` | Checkout UI extensions + Function activation |
| `celeste-qty-break` | PDP quantity-break (B2G1F) form shaping |
| `celeste-shipping-function` | Shipping rate function |
| `celeste-price-endings` | Sale `.95` / non-sale `.99` rule across variants |
| `celeste-product-renames` | Title + handle rename pass, with rollback map |
| `celeste-track-order` | Order-tracking page sections |
| `celeste-policy-fixes` | Returns / shipping policy copy corrections |
| `celeste-structured-data` | Schema.org markup |
| `celeste-pdp-mobile-fix-2026-09-24` | Mobile gallery collapse fix |
| `celeste-hero-image-cleanup` | Hero asset pass |
| `celeste-pack-hero-kit` | Pack photography + pack builder |
| `celeste-black-recreate` | Rebrand / recolour source pipeline |
| `celeste-brand-serp` | Brand SERP + indexation recovery |
| `celeste-creator-program` | Core Creators program (Trybe) |
| `celeste-fulfillment-queue` | Fulfillment routing / AutoDS |
| `celeste-weekly-pnl` | Weekly P&L model |
| `celeste-ops-preflight` | Pre-flight guardrail skill |
| `celeste-qa-ua` | **CelesteQAbot UA module.** Required by every store test script |
| `halara-klaviyo-pipeline` | Klaviyo flows + capture popups |
| `ecommerce-workflow-dashboard` | Ops dashboard |

## Competitor research

`Gym Shark` · `lululemon-scrape` · `leggings-research` · `supplement-listing-teardown` · `Product Page Build`

## Video / content

| Project | What it is |
|---|---|
| `video-logo-cleanup` | Scoped video logo retouch, original-audio preservation and QC records |
| `video-logo-cleanup-skill` | Separate private repo: reusable end-to-end video logo repair skill, source preservation and exported-frame QA |
| `kalodata-video-engine` | Winning Video Engine — Kalodata scraper + offer stripper |
| `celeste-social-scheduler` | Batch-schedule videos to a Facebook page (native scheduling) and Instagram (hosted runner in `.github/workflows`, since the IG API has no scheduling of its own). `arm` is gated behind an explicit approval flag |
| `.github` | The hosted Instagram publisher. Runs every 30 minutes on GitHub's runners so reels go out with the laptop off; keeps its queue on the orphan `scheduler-state` branch |
| `instagram-account-study` | Resumable Instagram video acquisition, transcripts, visual evidence and per-video research; TheBranding.ai study |
| `celeste-ad-workflow` | Higgsfield ad skill, prefilled UltraSculpt BOGO brief and complete product-page review research |
| `celeste-ad-library` | Next.js review library: original ads, observed runtime, copy and Celeste regeneration versions; Vercel preview only |
| `leggings-ad-library` | Static ad research site with Dashboard, Library, Favorites, Higgsfield, Live ad data, and Foreplay Static Winners tabs |
| `TrueCrimeDoc` | Long-form true-crime docs. Bottleneck is FOIA latency |
| `FacelessYT` | Vector explainer series, rendered in code |
| `yt-explainer` / `yt-loop-live` | Explainer renders + 24/7 loop |
| `johnmalek-memes` | Meme format pipeline |
| `clip-playbook` | Streamer clip accounts |
| `atkins-doc` | Health-content doc |

## Reference

| Project | What it is |
| --- | --- |
| `breakthrough-advertising-study` | Full working notes on Eugene Schwartz's *Breakthrough Advertising* — mass desire, the 5 awareness stages, the 5 sophistication stages, and the 7 copy techniques |

## Tooling

`Claude Code` (pipelines + env) · `Developer-Related` (architecture notes, harnesses) · `scanner-saas` (Flipiz resale appraiser)

## Separate repos

These keep their own history and push to their own GitHub repos:

`BrandSearch-pipeline` · `celeste-capture-suite` · `celeste-pdp-rebuild` ·
`celeste-theme-v1-0-0-2` · `pdp-decision-study` · `ultrasculpt-pdp` ·
[`video-logo-cleanup-skill`](https://github.com/codecrafter-expo/video-logo-cleanup-skill)

## Not tracked, deliberately

Personal and legal documents (`Amazon-Business-Verification`, `12`, `E-Commerce`,
`Iphone Resell`, `print`), vendored applications (`Tor Browser`, `Random`), and empty
scaffolds. Rendered video, archives and `.env` files are excluded everywhere — they are
regenerable or secret.
