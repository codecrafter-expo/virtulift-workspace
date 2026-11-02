# Start here — Celeste V6 handoff

Read `CLAUDE-CODE-PROMPT.md` and give it to Claude Code in your authenticated Shopify workspace. It contains seven implementation phases, exact bundle definitions, preservation boundaries, QA and release instructions.

## What is included

- `offer-reference/`: frozen HTML/CSS/JS copy of http://127.0.0.1:8771/ at source commit 7519b46e, plus all 11 images referenced by the current offer module and standalone copies of its two inline SVGs. No obsolete tote/headband/folded art. Unicode checks, arrows and locks are defined directly in the source; no external icon font required.
- `preserve-references/`: the three owner-supplied screenshots of V3 regions that must stay unchanged.
- `source-v3/product-public.json`: public source product snapshot (96 variants / 62 product media URLs at capture).
- `source-v3/product-media/`: all 62 product images downloaded locally.
- `source-v3/theme-public-assets/`: 34 public CSS/JS/font resources linked by the rendered source page.
- `source-v3/inline-icons/`: 69 unique inline SVG blocks extracted from the source page, including icons used by the original page. Preserve exact source-theme icon placement; these files are backups, not a replacement icon system.
- `source-v3/storefront.html`: rendered source snapshot for inspection. This is not a runnable offline Shopify store and can reference external scripts. Do not open it as the implementation preview; use `offer-reference/`.
- `source-v3/download-manifest.json`: exact remote URL → local filename mappings and checksums for the downloaded source resources.
- `qa-user-agent/`: portable copies of the owner's Node/Python bot-identification helpers and README. If not installed globally, load the Node helper by its absolute package path or add this directory to Python's import path; validate request headers before storefront QA.
- `ASSET-GUIDE.md`: which artwork to use in which component.
- `FILE-MANIFEST.json`: SHA-256/size manifest for every packaged file except itself.

The archive contains no Shopify Admin credentials, private theme Liquid/JSON source, or working server-side bundle implementation. Claude must retrieve the actual assigned source template with authorized Shopify access and complete the backend phase. Public media and snapshots are included as a handoff reference, not permission to publish or change the live store.

## Preview locally

From this extracted directory:

```powershell
python -m http.server 8772 --bind 127.0.0.1 --directory offer-reference
```

Then open http://127.0.0.1:8772/ . Existing http://127.0.0.1:8771/ remains the owner's reference, and 8770 is the original preserved version. Do not replace either server.

## Current naming and prices

Source handle ends `v3-0`; target ends `v6-0`. Actual assigned template suffix must be read through Admin before deriving its V6 name. Source public product title currently has no version token, so the brief specifies `UltraSculpt High-Waisted Tummy Control Leggings V6.0` for the new administrative title while preserving the screenshot marketing heading.

Current totals are $109.99 / $159 / $189. The earlier $99 update was undone. Phase 4 spells out paid/free counts. No invented retail gift values or crossed-out prices are provided.

## Verification at packaging

All 96 public downloads succeeded, all 11 active mockup assets are present, JavaScript syntax validated, and ZIP paths/checksums verified. Source snapshot capture used CelesteQAbot requests. This does not certify live V6 checkout, supplier mapping or production readiness; those are future Claude tasks.
