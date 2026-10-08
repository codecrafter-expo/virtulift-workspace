# Winning Video Engine

Point it at a product page. It finds the TikTok videos that already sell that product, downloads
the highest-earning ones, and removes other people's brand names and any offer that contradicts
your page — without touching the hook.

Guide: https://claude.ai/artifact/AH29hp2ZNipf86Dir3b6Zp
Review the output: `site/review.html` (before/after players, open it from disk)

Built for `celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95`. Repointing it at
another PDP means editing `data/landing_page.json` and the shop ids — nothing else.

## Run order

```bash
python tools/align_and_shortlist.py --limit 250     # rank the pool against the landing page
python tools/download_videos.py --limit 250         # ~25 min for 250
python tools/detect.py  --limit 250 --workers 5     # the slow one, ~100s/video/worker
python tools/rescore_alignment.py                   # product fit, using the transcripts
python tools/edit.py    --limit 250 --workers 6
python tools/qc_edits.py --workers 4                # MUST run alone - see RAM note
python tools/second_pass.py --max-rounds 2          # fix whatever QC still found
python tools/qc_edits.py --workers 4                # confirm
python tools/build_gallery.py
```

**Why there is a second pass.** Speech-to-text is not deterministic. `detect.py` transcribes the
source once; QC re-transcribes the *edited* audio and sometimes renders a brand the first pass
heard differently ("so cinched", "Ultra sculpt", "lululemon"). Those are real spoken mentions that
were never muted — not edit failures. `second_pass.py` treats the edited file as the new source,
detects on it, and edits again, repeating until a round finds nothing. It converges because each
round can only remove. Typical result per clip: `rounds=[1, 0]`.

`tools/finish.sh` chains the last four and waits for any detect already in flight.

The browser step that produces the pool is in the guide (step 5) — it is pasted into the Chrome
console on a logged-in Kalodata tab, because Kalodata sits behind a Cloudflare challenge that a
plain script cannot pass.

## What the numbers were, this run

| | |
|---|---|
| Pool pulled | 487 Halara videos at **>= $50,000 GMV over 365 days** |
| Shortlisted | 250, lowest $50,160, highest $1.35m |
| Alignment | 174 confirmed legging videos, 46 likely, 30 unknown, 80 off-category dropped |
| Downloaded | 246 / 250 (4 removed or geo-blocked at source) |

`data/shortlist.json` is the ranked cut; `data/scored_pool.json` keeps everything with its score
so you can audit why a video made it.

**Product fit is a two-pass problem.** The first pass can only read the TikTok caption, which is
often three hashtags and an emoji — that let Halara's wide-leg waffle pants, 7-inch shorts and
flare jeans through as "unknown". `rescore_alignment.py` re-reads each clip's *transcript* (already
produced by `detect.py`) and demotes anything that names a different garment out loud. They stay on
disk and in the review page, badged and filterable, rather than silently deleted;
`data/off_product.json` lists them.

| product fit | count |
|---|---|
| confirmed leggings | 178 |
| unclear | 36 |
| **wrong garment** | **36** |

**So Halara alone does not contain 250 legging videos above $50k.** It contains ~178 confirmed,
plus 36 the transcript cannot settle. The remaining 226 videos in the 487-pool are overwhelmingly
dresses and shorts, so backfilling from it does not help — the fix is to add sibling shops
(Comfrt, CRZ Yoga, ChicCurve, Hugcurve, Sunzel) in step 4 and re-run. Quoting "250 leggings" off
the raw GMV cut would have been wrong, and only the transcript pass exposes it.

## Why shops, not categories

The Leggings category (`601274`) has only ~2 videos a month above $50k. The three Halara
storefronts have 487 above $50k across a year. Kalodata files big sellers under categories you
would not guess — filtering Halara US to "Leggings" surfaces a $2.7k video and buries the $1.35m
one. Always go shop-first.

Also: `/video/queryList` refuses any range longer than 31 days
(`LIST.DATE_SPACING`). `/shop/detail/searchVideos` accepts a true 365 days. That single difference
is why the brief is satisfiable at all.

## What gets removed, and what does not

Removed everywhere, hook included — a wordmark is never why a hook works:
competitor brands, product lines, @handles, prices that are not yours, discounts outside your
ladder, discount codes, TikTok-Shop CTAs ("link in bio", "orange cart"), dated promos
("Black Friday"), and policy claims you cannot make ("free shipping", "free exchanges").

Kept: your own price, your own offer, and the hook.

**Flagged, never auto-cut:** compliance claims ("BBL", "snatched") *inside* the hook window.
One of the top videos opens on the words "BBL leggings" in both caption and speech — removing it
would delete the thing the brief says to protect. Those land in `edit_report.json` with
`needs_human: true` and show up filtered in the review page.

Nothing is ever trimmed, so every output is the same length as its source. QC enforces that.

## QC

`qc_edits.py` re-transcribes and re-reads the **finished file** and fails it if a brand survived,
if the hook lost its audio, if the duration moved more than 100ms, or if the video will not decode.
Checking the edit plan instead of the output would prove nothing.

## Traps worth knowing

- **Silent rate limiting.** More than ~9 quick Kalodata calls returns empty arrays with
  `success: true` — it looks like "no results", not an error. Sleep ~1.4s between pages.
- **Speech-to-text does not know these brands** and writes "Halara" as "Hilara". Handled by
  biasing the decoder *and* a fuzzy match. If you add a brand, add it to both.
- **Do not use whisper `base` with brand biasing** — it hallucinates the bias list onto innocent
  words. It turned "Booty" into "Vuori", which would have muted good audio.
- **RAM.** Each speech worker is ~620MB. Running two detects, or detect + QC, gives
  `mkl_malloc: failed to allocate memory` — an OOM that reads like a quality failure.
- **Git Bash here has no `pgrep`,** and `tasklist` cannot see which script a `python.exe` is
  running. Use PowerShell `Get-CimInstance Win32_Process` with a `CommandLine` match.
- **ffmpeg**: a filter pad is single-use (each blur needs its own `split`), and `boxblur` rejects
  a radius >= half the box's shorter side.
- **OCR reads words, not shapes.** An embroidered logo with no letters is never found.
- Blur ranges overshoot by up to a second when a caption changes between sampled frames. That is
  deliberate: overshooting hides a size label, undershooting leaks a brand.

## Licensing reality

This is other people's footage, faces and voices. Treat the output as a **brief** — copy the
structure, the hook and the shot order, then shoot or generate your own. Putting your logo on a
creator's video does not make it yours.
