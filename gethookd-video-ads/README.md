# GetHookd leggings video ads

Downloaded and verified 2026-12-25 from the GetHookd Explore query:

```
https://app.gethookd.ai/explore?query=legging&semantic_mode=combined&ad-format=videos&performance_scores=winning%2Coptimized&ads_per_brand_limit=10&percentile_floor=0
```

Filters sent to the API exactly as the URL specifies: `query=legging`,
`search_mode=combined`, `ad_format=videos`,
`performance_scores=winning,optimized`, `ads_per_brand_limit=10`,
`percentile_floor=0`.

## What is here

| | |
|---|---|
| Ads returned by the query | 222 |
| Video files downloaded | 241 (some ads carry more than one), 1.54 GB |
| **Verified as leggings ads** | **200, across 87 brands** |
| Excluded (not leggings) | 40 |
| Undecidable from the frames | 1 |
| Running 90+ / 180+ days | 62 / 30 |
| Longest run | 803 days (Collant Leggs, fleece thermal tights) |

- `videos/` — the **200 verified leggings ads**, named `<brand-slug>__<ad_id>.mp4`
- `videos/_excluded/` — the 41 that did not pass, kept rather than deleted
- `framesheets/` — a 6-frame contact sheet per ad, the audit trail for every call
- `manifest.json` — full record per video: original ad copy, brand, run dates,
  performance score, CTA, landing page, permanent `share_url`, plus the
  eligibility verdict and the evidence behind it
- `index.csv` — the same, flat, eligible first then by run length
- `integrity-probe.json` — the ffprobe output for all 241 files

## Integrity

All 241 files are valid h264 MP4s: 0 corrupt, 0 truncated, 0 decoder warnings,
0 missing video streams. Duration 4 s min / 31 s median / 262 s max. 197 of 241
are 720x1280. Two files have no audio track. Three have provider metadata that
disagrees with the file (two record length `0`; `falke__214033365` claims 50 s
but is a 5 s clip) — the files themselves are intact.

## How eligibility was decided

Semantic search on "legging" returns adjacent products, so every ad was judged
from its frames, never from the brand name, headline or ad copy. 31 agents
classified the contact sheets, then 31 independent agents re-opened the same
sheets and tried to refute each call in both directions.

**The second pass overturned 9 of 241 calls (3.7%), all false positives.** Six
were sheer footed pantyhose / hosiery — a distinct product that reads as
leggings at a glance. The other three were wide-leg stretch pants (2) and a
full-body zip-front shapewear bodysuit (1).

The 41 exclusions are: pantyhose and hosiery, wide-leg and pleated tailored
trousers, biker shorts, shapewear bodysuits and briefs, tunics and sweaters
sold alone, pull-on flare denim, unitards, and a hoodie-dress set where the
leggings are a free add-on rather than the item being sold.

Brand names are not evidence, and two ads from a page called **"Halara
Leggings"** were excluded because the frames sell something else.

## Link expiry

Signed media URLs were dropped from the manifest — they expire 24 hours after
minting (2026-12-25). The MP4s here are permanent. `share_url` is the permanent
GetHookd link per ad; `meta_ad_library_url` is the Meta library link. To re-mint
media URLs call `get_ad(ad_id)`, which is a free call.

## Evidence note

"Winning" and "Optimized" are GetHookd's own scores, and `days_active` is
recorded run duration. Neither establishes spend, ROAS, purchases or CPA. Treat
these as longevity-and-provider-score candidates, not proven profitable ads.
