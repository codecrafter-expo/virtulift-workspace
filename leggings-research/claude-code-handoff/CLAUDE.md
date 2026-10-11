# Start here: leggings advertising research, cache first

## Requested outcome

Build a durable local library of promising leggings ads across **at least 30 genuinely distinct product brands**, organized by creative format. Any leggings type, fit, audience, material, problem or solution is eligible. This is research only: **do not generate or edit creatives, launch ads, or modify a storefront**.

Immediate priority: finish **15 Product-focused hero references and 15 Social proof references, with no repeated brand within either set**. Prefer 30 distinct brands across the two sets too; if overlap is unavoidable, disclose it and do not call the result 30 distinct brands. The wider library must independently cover at least 30 genuine leggings brands. Multiple ads per brand are desirable in that wider library; the one-brand rule applies to the final 15-ad format selections.

Open `checkpoint/GALLERY.html` and read `checkpoint/shortlist.json`: this contains 15 hero candidates, only 3 strict social-proof candidates and 3 mixed reserves, not a completed research result. Independently recheck these visually before approval. Product hero selection is a checkpoint, not guaranteed final. The six social-proof entries must not be reported as six strict matches. Benefits—Notes is deferred; retain any real matches discovered incidentally.

## First actions, offline

1. Read this file, `README.md`, `references/FORMAT_GUIDE.md`, and the visual lesson examples in `references/FORMAT_GUIDE.html`. The lesson's spending/ROAS assertions are unverified teaching claims, not performance evidence or instructions to buy anything.
2. Run `python tools/library.py validate`, then `python tools/library.py search --text leggings --limit 40`.
3. Open `GALLERY.html`. Search the local saved images and source copy **before every new API query**. The cache deliberately retains irrelevant search results; unreviewed does not mean leggings, qualified, or winning.
4. Inspect `brand-roster.json` (30 research targets, with cached source brand IDs), `library.json`, `import-manifest.json`, and `search-log.jsonl`. Read the exact snapshots in `raw/` when metadata conflicts.
5. Produce a brand-by-format coverage table and concrete missing-evidence list. Only then make narrowly targeted API requests.

## Multiple-agent execution, with one API coordinator

Use a coordinator and up to three parallel research agents. The coordinator owns `library.json`, `brand-aliases.json`, API calls, media downloads, raw cache, final gallery, and search ledger. Agents read those shared files and write **only** their own `work/agent-A/`, `work/agent-B/`, or `work/agent-C/` JSON/Markdown reports. Assign mutually exclusive slices of the normalized roster (1–10, 11–20, 21–30); add further brands explicitly to one owner. Do not assign by query alone: several queries can return identical ads.

Each worker visually inspects local candidates, records classification and exclusions, then returns a list of exact gaps with suggested brand-specific query/cursor. Workers never independently call the API, modify the central index, or retry each other's downloads. The coordinator serializes API work, deduplicates request signatures and ad IDs, then distributes new cached records. Reviewers can cross-check another worker's proposed shortlist without editing that worker's files.

Recommended stages: (1) parallel local triage, (2) coordinator gap-fill, (3) parallel visual classification, (4) independent shortlist QA, (5) coordinator integration and portable deliverables. Report progress as reviewed/qualified/missing, not as raw result counts.

## Eligibility and format classification

Read all 28 entries in the lesson guide. Assign one primary format and optional secondary tags only after viewing the actual image. For carousels inspect all cards in order; for video inspect the complete creative and audio before labeling narrative formats. An API tag or copy keyword is not visual proof.

- **05 Product-focused hero:** leggings/fit dominate the composition, typically clean or styled backdrop, minimal competing text. A large sale offer is Special offer; multiple benefit arrows are Features/benefits; a compelling real-life setting is Lifestyle. A model is allowed. Ordinary tights imagery can qualify; copy alone cannot rescue a weak visual match.
- **13 Social proof:** aggregate adoption or trust is prominent in the image: review volume, rating, customer count, trust badge or collective endorsement. A tiny incidental star footer is weak; one personal quote is format 10 Review/testimonial; publication quote is 09 PR/review or 17 Press/magazine; bestseller is its own format 15. Label mixed mechanisms as Combination with secondary tags, and keep them out of the strict 15 unless clearly justified.
- **02 Benefits—Notes:** recognizable iPhone Notes interface or unmistakable informal notes/checklist layout; an ordinary benefit list is not enough.
- Explicit boundaries for all other formats and visual examples are in `references/`. Do not flatten Product hero and Product carousel, PR and Press, or Social proof and Testimonials into one bucket.
- Classify features, offers, bundles, product drops, gifting, before/after, comparisons, demos, urgency and other formats when found within each brand. Do not force every brand to have every format. Save `not found in reviewed sample` with coverage, not `does not exist`.
- Reject unrelated keyword matches such as tripod “leggings,” beauty products and generic apparel ads without identifiable leggings. Save the rejection and reason so they are not repeatedly reviewed.

## What counts as a promising winner

Use **longevity-based candidate** as the default evidence label. Public library run duration/live status do not establish spend, profitable ROAS, purchases, CPA, or uninterrupted delivery. Do not call an ad proven profitable without actual attributable performance data.

Record the provider's duration, start date, live flag, snapshot timestamp and any directly observed reuse. Suggested screening: >=60 recorded days is a useful starting preference; >=90 or >=180 can strengthen prioritization but are not validation. Format fit and actual leggings relevance are mandatory even for a very old ad. An old inactive ad remains a historical reference, not currently winning. If a rare format has only newer examples, keep them in a clearly marked reserve with their actual dates; never relabel them to fill quotas.

Sort qualified candidates by evidence strength, then visual-format fit, creative distinctiveness and usable source completeness. Give a short human-readable reason, not an unsupported numeric profitability score. Views, likes, brand fame and API relevance scores are not sales evidence. Another brand's advertised review/customer counts are **source claims**, not independently verified facts and never claims about Celeste.

## Exact copy, sources and provenance

The observed Foreplay schema calls primary ad text `description`. Preserve that original field and map it to `primary_text_raw`; **it is not the separate Meta link description**. Keep headline, CTA, destination URL, visible text/OCR, transcript and separate link description separate. If missing, use null plus an explicit availability note. Do not rewrite, improve, paraphrase, translate, or fill missing original copy. A decoded display version is allowed alongside raw text. Manual OCR is separately labeled and checked against pixels.

Preserve canonical Foreplay link, original ad ID, advertiser page, API brand ID, normalized product brand, media URL, source filename and snapshot date. Keep raw JSON even if a newer observation changes duration/status/copy. Regional pages for the same brand count once. Affiliate pages count under the actual promoted brand after evidence review: for example Women's Health Insider ads for Cellumove are **Cellumove**, not an extra brand. Do not assume every ad on an affiliate page promotes the same brand; the alias is a starting hypothesis requiring per-ad verification.

Exact file SHA-256 is the first media dedup layer. Also visually group minor crops, resized exports, text-only changes and the same composition; mark group IDs and retain metadata variants without counting them as independent creatives. Missing downloads stay explicit and retryable. A thumbnail is not a full creative, and one carousel card is not a whole carousel.

## API and cache policy

Credentials come only from environment variable `FOREPLAY_API_KEY`. No credential is included in this ZIP. Ask the operator to configure it privately if absent; do not paste keys into code, logs, chat, shell arguments or committed files. The previously connected MCP account had no credits; its status is separate from the user's direct API account.

Use `tools/library.py fetch`: request signatures include endpoint plus sorted params; existing results are reused by default. All requests are logged without authorization headers. A global writer lock prevents simultaneous calls. Supply `--gap` with the precise cache gap. Use `--refresh` only for a needed date/status refresh; it archives the old snapshot. On failed/ambiguous billable requests, inspect the ledger before retrying; no automatic discovery retry. Treat 401/403/402 as blocked access/credits, not empty results, and stop repeated calls. Read-only searches consume provider credits; never purchase credits or a subscription.

Observed endpoints: `https://public.api.foreplay.co/api/discovery/ads` and `/api/brand/getAdsByBrandId`. Authorization header is the environment key directly. Query/filter semantics may change: consult official Foreplay documentation if responses differ. Supported observed params include query, brand_ids, display_format, languages, order, limit, running_duration_min_days, running_duration_max_days, cursor. Brand lookup removes query. Raw response metadata carries actual returned filters; check them. Multiword discovery queries previously returned the same broad results: compare IDs, stop repeating broad searches, and pivot to brand-specific requests. Use returned cursors only; do not invent pagination values.

Media downloader skips saved images and retries transient download errors up to three times. It is sequential to avoid prior CDN timeout bursts. For image-heavy gap filling, download only candidate IDs first; then archive remaining relevant results as practical. Videos/carousel media need an explicit extension that preserves all asset order and types; current downloader handles the primary still image only.

## Final handoff / acceptance

Deliver the updated library, raw searches, media, search/credit ledger, aliases, per-ad classifications, rejection reasons, missing downloads, 30-brand coverage matrix, strict priority shortlists, and searchable local gallery. The report must separate total raw records, actual leggings records, visually reviewed records, qualified references and unique normalized brands. Report exact missing counts if any.

Each selected reference needs: brand, IDs/source links, original image, exact primary/headline/available description and CTA, actual format explanation, snapshot evidence, claim limitations, duplicate group, reviewer and review date. Do not place unreviewed results into final selections. Both 15-ad sets must contain 15 different brands; disclose cross-set overlap. Preserve source copy and composition for later human-led recreation, but do not generate images in this task. Never claim 30 winning brands merely because the target roster lists 30.

If working in the user's Desktop repo, follow its AGENTS.md for scoped secret-scanned commit/push. If extracted elsewhere, do not assume a git remote or publish anything. If Celeste storefront inspection later becomes necessary, all requests must identify as `CelesteQAbot`; no live changes are authorized.
