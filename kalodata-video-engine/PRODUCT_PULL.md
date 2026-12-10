# Kalodata product-video pull — method

Product: `1730356078947897636` (Halara UltraSculpt High Waisted Tummy Control Pocket Legging, US)
Window: 2025-12-10 → 2026-12-09 (365 days). Sort: revenue DESC. Target: top 1,000.

## The two-source reality

Kalodata's product page will happily list ~9k videos, but **Kalodata only hosts the media for a
minority of them**. The pull is therefore two passes against two different systems.

| pass | source | auth | speed |
|---|---|---|---|
| 1 | `live.kalocdn.com/video/<id>.mp4` | none at all | ~20 MB/s at 32 threads |
| 2 | TikTok page → `playAddr` | anonymous, cookie jar | ~1.9 ids/s at 8 threads |

## Pass 0 — the list (must run in the logged-in browser)

Cloudflare's managed challenge blocks scripted calls to `kalodata.com`, so the list is pulled by
JS executed in a logged-in Chrome tab.

```
POST https://www.kalodata.com/product/detail/video/queryList
headers: content-type: application/json, language: en-US, country: US, currency: USD
body: {id, startDate, endDate, authority:true, pageNo, pageSize:100,
       sort:[{field:"revenue",type:"DESC"}]}
```

- `POST /product/detail/video/count` with the same body returns the pool size.
- **`pageSize:100` works here.** Earlier notes recorded a 10-row cap on the product-detail
  endpoint; that is no longer true. `pageSize:200` is silently clamped to **0 rows**, which reads
  as "no results" rather than an error — the same silent-failure shape as the rate limiter.
- This endpoint **accepts a true 365-day span**. Only `/video/queryList` (the global rank) enforces
  the 31-day `LIST.DATE_SPACING` limit.
- Pace ~1.5 s between pages. More than ~9 rapid calls returns `success:true` with an empty array.
- Returned fields: `id, rank, revenue, sale, views, duration, original_duration, content_type,
  ad, ads, ai_video, create_time, description`. **No creator handle** — pass 2 recovers it.
- Export via a Blob download rather than through the agent's context; 1,000 rows is ~390 KB.

## Pass 1 — Kalodata CDN

`https://live.kalocdn.com/video/<id>.mp4`, plain GET. No cookies, no UA, no Referer, no priming.
Fully parallel — the API rate limit does not apply to the CDN.

**A 403 here is permanent, not a priming problem.** `GET /video/detail/getVideoUrl?videoId=<id>`
answers `{"success":false,"message":"Not found video","code":"1053"}` for these ids: Kalodata holds
the product-attribution row but never archived the media. Re-running at 4 threads instead of 32
recovered **0 of 60** — proof it is coverage, not throttling. Do not burn time priming.

Coverage falls steeply with rank: ~68% in the top 100, ~20-27% past rank 300.

## Pass 2 — TikTok direct

1. `GET https://www.tiktok.com/@x/video/<id>` — **the handle is not validated**, any placeholder
   resolves by id. Keep the cookies this response sets.
2. Parse `<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__">` →
   `__DEFAULT_SCOPE__["webapp.video-detail"].itemInfo.itemStruct.video.playAddr`.
   `statusCode` 0 means live; anything else is deleted/private/geo-blocked.
3. `GET playAddr` **with the same cookie jar**, plus `Referer: https://www.tiktok.com/` and
   `Range: bytes=0-`. Without the jar it is a hard **403** — this is the single easiest step to get
   wrong, because the page fetch succeeds and only the media fetch fails.

One cookie jar (one `urllib` opener) **per thread**. 8 threads drew no blocking at all.
`itemPost`/`imagePost` items are photo carousels with no video track — record them, don't retry them.

## Content-type trap

`content_type` is not all `video`. The top 1,000 contains a large block of `multi_photo`
(TikTok photo carousels) plus a few `sound_sync` / `autocut`. Kalodata renders *some* carousels to
mp4, so a slice of them do download from pass 1 — but TikTok will never serve them as video.
Counting "1,000 videos" without splitting this out overstates the real video corpus.

## Verify, always

ffprobe every file for an actual `v:0` stream. A `.mp4` can be audio-only or a truncated stub, and
frame extraction downstream then silently reads zero frames.

## Provenance

These are other creators' videos, pulled as reference material. A Kalodata or Celeste watermark does
not make footage owned, and blurring a logo does not either. Reference use only unless licensed.

## Result of this run (2026-12-10)

Pool for this product/window: **8,972 videos**. Pulled ranks 1-1600 (1,576 unique ids after
dedupe), delivered **1,265 verified-playable videos**, of which the requested **top 1,000** are
listed in `TOP1000.csv`.

| | |
|---|---|
| TOP1000 rank span | 1 - 1285 (ranks in between yielded no video) |
| Revenue span | $245.10k down to $111.80 |
| Combined GMV | ~$5.8m |
| Size / runtime | 4.63 GB / 7.7 hours of footage |
| Resolution | 978 of 1000 at 720x1280 |
| Spare beyond 1000 | 265 more playable videos already on disk |

Where the top-1000 rows came from: **287** off the Kalodata CDN, **978** off TikTok.

### Why 1,000 rows != 1,000 videos

Of the first 1,000 rows by revenue, only **757** are obtainable as video:

| outcome | n |
|---|---|
| verified playable video | 757 |
| photo carousel (no video exists) | 206 |
| deleted / private / geo-blocked | 29 |
| other broken | 7 |

206 of them are TikTok photo carousels. 95 of those were served by `live.kalocdn.com` as an
**MP3 with an .mp4 filename** (`ID3` + `Lavf` header) - a file that passes any size check and
fails only under ffprobe. Reaching a true 1,000 videos needed ranks 1-1285.

Kalodata's own `content_type` is not reliable here: 5 rows labelled `video` were photo posts or
deleted when checked against TikTok.

### Timings

| stage | work | time |
|---|---|---|
| list | 16 pages x 100 rows, browser | ~30 s |
| pass 1 | 1,576 ids, 32 threads | ~52 s |
| pass 2 | 1,214 ids, 8 threads | ~7.5 min |
| verify | 1,292 ffprobes, 12 threads | ~40 s |

End to end: **under 10 minutes**. For comparison, the previous serial downloader managed 250
videos in ~25 minutes.

### Files

- `TOP1000.csv` / `TOP1000_ids.json` - the requested 1,000, ranked by revenue
- `MANIFEST.csv` / `MANIFEST.json` - all 1,576 ids with per-file outcome
- `videos/` - 1,265 playable mp4s, named `<video_id>.mp4`
- `videos/_rejects/` - audio-only and broken files, kept for audit
- `kalo_fetch.py` / `kalo_fetch_tt.py` / `kalo_verify.py` - the three passes
