# Short 3 b-roll — owned and cleared sources

Replaces the generic free-stock pool. Owner cleared both sources 2026-10-21.

## Sources

**celeste-ad-tests.vercel.app** — UGC video. The page classifies every clip:
**38 CLEAN · 41 OFFER CUT · 6 BRAND CUT**. Only CLEAN was pulled
(`video/{tiktok_id}.mp4`). The page also states competitor footage is rule-6 reference;
the owner cleared this use explicitly.

**leggings-ad-library** (`foreplay/media`, 346 assets, local) — statics. Contains **Celeste's own
UltraSculpt creatives** mixed with competitor ads. Celeste ones carry the live offer
(BUY 1 GET 1 FREE, 2 pairs $49.95, free shipping), the real colourway names
(Black, Carbon, Hot Fudge, Grass Grey Green, Volcanic Ash, Evening Red) and the
7/8-vs-full-length comparison. Competitors present: Fabletics, MOOSLOVER, FiercePulse,
EffortlessLift — all excluded.

**PDP gallery** — 40 images, 4 colourways, from `data/pdp-gallery-manifest.json`. Unambiguously
owned, and the only source with the annotated feature shots (slimming look, shape and support,
no-roll-no-slip).

## The logo gate

**"CLEAN" on the ad-tests page means no on-screen TEXT. It does not mean no logo, and it does not
mean brand-safe.** A separate visual pass over 3 frames per clip rejected **16 of 38**:

- **14 for burned-in text** that would fight the video's own overlays — comment-reply bubbles,
  "The leggings you will be LIVING IN", Spanish size/weight captions
- **2 for exposed-belly shots** unsuitable for a brand ad

No competitor garment wordmarks were found in the 38 — that risk is low in this pool, unlike the
free-stock library where a whole PUMA-sponsored shoot surfaced.

`adtest-video-whitelist.txt` is the verified 22.

## Two mistakes worth not repeating

**CRLF.** Python's text-mode `print()` wrote the PDP URL list with `\r\n`; every URL carried a
trailing carriage return and all 40 downloads silently failed. `tr -d '\r'` before reading.

**Reordering a list without updating its indices.** The opener beats were reordered during
normalisation so the full-length standing shot came first, but the assembler still selected index 4
— which was now the rear macro — so the video opened on a rear crop. The same class of error put two
already-rejected PUMA clips back into the stock pool. **Select by name, or re-check every index
after a reorder.**
