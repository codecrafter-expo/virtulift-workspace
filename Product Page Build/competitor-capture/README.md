# Competitor Capture — Phase 1

Deterministic single-page capture → **rebuild manifest** for Shopify-Plus
competitor pages. Given a competitor URL, this captures the page faithfully
(post-hydration HTML + resolved CSS per section + assets + dual screenshots),
slices it into sections, and **normalizes every section into OUR design-token
system** so each section can later be rebuilt as a clean, reusable component —
*inspired by* the competitor, **not** a pixel clone.

> **This system is SEPARATE from the BrandSearch ad pipeline.** Different repo,
> different DB schema (`competitor_capture`), no shared code. Nothing here imports
> from or writes to BrandSearch.

## Fidelity target (drives every decision)

Clean reusable components in our token system, inspired by the competitor —
**not** clone fidelity. When capture and normalization conflict we capture **raw
truth to disk** (computed CSS, full HTML, assets) *and* record the
normalized/tokenized interpretation. Downstream rebuild uses the normalized layer;
the raw layer guarantees nothing is lost.

**Phase-1 advancement gate:** ≥90% of captured sections can be rebuilt visually
faithfully from the manifest alone (raw layer), AND every section has a populated
token-mapping. Do not start Phase 2 until this holds on the four Shopify brands.

## Targets (Phase 1 only)

Shopify Plus brands: **SKIMS, Gymshark, Alo Yoga, Vuori**. Page types: homepage,
PDP, PLP/collection, unauthenticated cart drawer. **No checkout** (needs
session/payment context — out of scope). **Lululemon / Aritzia / Madewell /
Reformation are NOT in Phase 1** — they sit behind SFCC/Akamai-class defenses and
are Phase 6 (the config validator rejects them).

## Stack

- Self-hosted **Playwright (Chromium)** in a single pinned Docker image
  (`Dockerfile`) — reproducible rendering is what makes P4 change-detection
  meaningful.
- **Chrome DevTools Protocol (CDP)** via Playwright's CDP session for the
  matched/authored CSS layer.
- **Supabase Postgres** for the relational manifest (`sql/schema.sql`);
  **Supabase Storage** (S3-compatible) for content-addressed blobs.
- **Python 3.11+**, typed, minimal deps (`requirements.txt`).

## Setup

```bash
cp .env.example .env            # fill SUPABASE_URL, SUPABASE_SERVICE_KEY, (ANTHROPIC_API_KEY)
# 1. create the schema:
psql "$SUPABASE_DB_URL" -f sql/schema.sql        # or run sql/schema.sql in the Supabase SQL editor
# 2. build the pinned capture image:
docker build -t competitor-capture .
```

The Storage bucket (`competitor-captures`) is auto-created on pre-flight if absent.

## Run

```bash
# verify: SKIMS homepage only, end-to-end, then prints the FINAL check block
docker run --rm --env-file .env competitor-capture

# full: 4 brands x 4 page types
docker run --rm --env-file .env competitor-capture --full

# local (outside Docker; rendering won't be pinned — Docker is the source of truth)
pip install -r requirements.txt && playwright install chromium
python -m competitor_capture            # verify
python -m competitor_capture --full     # full
```

Config lives in `config.yaml`; every key is overridable by env var (upper-case
name) or CLI flag (`--mode`, `--token-normalize`, `--proxy`, `--out-dir`).
Secrets come **only** from the environment — a missing one fails fast naming it.

### Token normalization

- `TOKEN_NORMALIZE=rules` — deterministic only (color/size/spacing/radius/shadow
  snapped to our fixed scales in `token_scale.py`).
- `TOKEN_NORMALIZE=rules+ai` — adds **one Claude call per brand** (not per
  section) that refines the mapping under a strict, validated JSON schema. On a
  401 the pipeline falls back to rules-only and continues (capture is already on
  disk). This is the *only* LLM work in Phase 1.

## Output (per run)

- Supabase rows per `sql/schema.sql` (`brands`, `pages`, `sections`, `tokens`,
  `assets`, `section_assets`).
- Object storage: content-addressed `html/`, `css/`, `shots/`, `assets/` blobs.
- `<OUT_DIR>/run.log`: per-page status trail + counts.
- `<OUT_DIR>/<brand>/<page_type>/manifest.json`: a local mirror of each page's
  section manifests, for quick human inspection without hitting the DB.

The **rebuild manifest** (per section, `sections.rebuild_manifest` jsonb and the
local mirror) is the keystone: html ref, both CSS refs (computed = fidelity,
authored = intent), asset refs, `token_map` + our-token list, both screenshot
refs, capture env (viewport/UA/locale/timezone), and `struct_hash` +
`content_hash`. It is sufficient to (a) raw-rebuild a section faithfully and
(b) rebuild it cleanly in our tokens.

## Determinism (applied on every capture)

Pinned viewport / device-scale / UA / locale / timezone; seeded `Math.random` /
`crypto.getRandomValues`; frozen `Date.now`/`new Date()` (fixed epoch); motion
frozen (`animation/transition: none`, `prefers-reduced-motion`, paused
GIFs/video); settle loop (scroll to lazy-load → screenshot/re-screenshot/compare →
snapshot only when stable or on `SETTLE_TIMEOUT_MS`). Run in the pinned Docker
image so font rendering is constant. See `determinism.py` / `settle.py`.

## Bot handling (stealth-lite)

Realistic UA, `navigator.webdriver` removed, human-ish pacing. We do **not** solve
challenges or rotate fingerprints (that's Phase 6). A Cloudflare/bot challenge →
the page is marked `status=blocked` and the run continues; if the block-rate
exceeds ~10% the run **aborts** and asks you to set `PROXY` (residential). We do
not hammer.

## Repo layout

```
competitor_capture/
  __main__.py     CLI + FINAL block
  config.py       config.yaml + env/CLI override (precedence)
  env.py          stdlib .env parser, fail-fast require()
  determinism.py  init script (seeded RNG/clock, motion freeze) + context options
  navigate.py     launch (stealth-lite) + navigate + challenge detection   [STEP 1]
  settle.py       scroll/lazy-load + screenshot-stability settle loop
  classify.py     rule-based page-type tagging                              [STEP 2]
  slice.py        section slicing + data-cap-section / data-cap-node tags   [STEP 3]
  html_capture.py post-hydration section HTML + asset-URL collection        [STEP 4]
  css_resolve.py  CDP matched/authored + in-page computed CSS, de-scoped    [STEP 5]
  colorutil.py    CSS color/length parsing (no deps)
  token_scale.py  OUR canonical token scales
  tokens.py       rule pass + one-Claude-call AI pass                       [STEP 6]
  assets.py       download + content-address + dedupe + ref rewrite         [STEP 7]
  screenshots.py  per-section 390 & 1440 screenshots                        [STEP 8]
  manifest.py     rebuild manifest assembly                                 [STEP 9]
  storage.py      Supabase Storage (content-addressed, retry/backoff)
  db.py           Supabase Postgres (competitor_capture schema, idempotent)
  pipeline.py     STEP 0 pre-flight + orchestration + persistence
sql/schema.sql    Phase 1 storage schema (own schema)
Dockerfile        pinned capture environment
tests/            pure-logic unit tests (no network/browser)
```

## Error handling

`status=blocked` on challenge (abort if block-rate >10% → prompt for PROXY);
`status=partial` on settle timeout (capture what settled); per-node CDP failure →
computed-only fallback + log; asset 404/timeout → log + skip + record a `missing`
ref (never invented); Supabase/storage write fail → retry w/ backoff (max 5) then
stop with a clear message (no half-writes); Anthropic 401 → fall back to
rules-only. Re-running a (brand, url, page_type) is **idempotent**: content-
addressed blobs are reused and only that page's rows are overwritten.

---

## Explicitly deferred — Phases 2–6 (NOT built here)

- **P2 — Interaction recording:** rrweb injection + scripted per-section
  interaction recording (click/hover/scroll → DOM-diff); mutations sliced via the
  rrweb node-ID mirror. *Starts only after the ≥90%-rebuild gate holds on full.*
- **P3 — Dedup / registry:** structural-hash + token-signature +
  pgvector-embedding component dedup; cross-brand component registry
  (anti variant-explosion). (`struct_hash`/`content_hash` are computed now so P3/P4
  have a baseline — but no `components`/embeddings table yet.)
- **P4 — Orchestration:** BullMQ/Inngest/Temporal, per-section checkpointing,
  monthly re-capture + structure/content-hash change detection.
- **P5 — Behavior spec + classification:** Claude DOM-diff → structured behavior
  spec; LLM page/component classification (replacing P1's rule-based tagging).
- **P6 — Hard targets:** managed stealth (Scrapfly/Browserbase) + residential
  proxies for SFCC/Akamai brands (Lululemon, Aritzia, Madewell, Reformation) —
  confirm each vendor with a live `_abck`/`ak_bmsc` header check first.

## Caveats

- **Anti-bot churns fast.** Self-hosted stealth-lite is fine for the Shopify four
  today, but expect maintenance; budget for it.
- **rrweb shadow-DOM / canvas / iframe gaps** are a P2 concern — noted for later.
- **Determinism is never perfect** against personalization / A-B hero variants.
  A capture is a *sample*. P1 records what it sees; when a re-capture's
  `struct_hash` differs you should record the sibling variant rather than
  overwrite (full handling is P4). The desktop slice drives HTML/CSS; mobile
  screenshots are matched to desktop sections by slice order — responsive themes
  usually preserve order, but a section hidden on mobile yields a null 390 shot.
- **Legal / ToS.** Driving capture and storing competitors' HTML/CSS/assets
  carries Terms-of-Service and copyright exposure that has **not** been assessed
  here. Get counsel before running at scale. Phase 1 captures the four named
  Shopify brands' public, unauthenticated pages only; checkout is never attempted.
