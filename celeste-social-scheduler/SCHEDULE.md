# Posting schedule -- UltraSculpt, 25 clips over 7 days

Generated from `state/queue.json`. **Nothing here has been posted or armed.**

Rebuild this exact queue with:

```
python -m scheduler.cli plan \
  --videos "<renders>/top20_quality_v1" \
  --videos "<renders>/batch2_quality_v1" \
  --platforms ig,fb --days 7 --window 09:00-20:00 --start 2026-12-02
```

## Shape

- 25 videos, 50 slots (each video posts to Instagram **and** Facebook)
- Timezone America/New_York, placement `reels`
- 4 / 4 / 4 / 4 / 3 / 3 / 3 per day -- as equal as 25 over 7 days allows
- Times spread evenly across 09:00-20:00 each day
- Order is highest-revenue first: `top20_quality_v1` then `batch2_quality_v1`

## Day by day

### 2026-12-02 (4 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `02_7561198947209973022_quality_v2.mp4` | The squat test is the only review that counts. ✨ |
| 12:40 | `04_7575311573435092255_quality_v5.mp4` | That second-skin feel, without the squeeze. ✨ |
| 16:20 | `05_7572614249713831199_quality_v8.mp4` | Pockets that actually hold your phone. ✨ |
| 20:00 | `06_7588232373490158879_quality_v1.mp4` | The waistband doesn't roll. That's the whole post. ✨ |

### 2026-12-03 (4 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `07_7574625623411264798_quality_v1.mp4` | Sculpted from every angle. ✨ |
| 12:40 | `08_7550412285655764279_quality_v1.mp4` | Gym at 7. Errands at 9. Same leggings. ✨ |
| 16:20 | `09_7549302586478791966_quality_v1.mp4` | No adjusting. Not once. ✨ |
| 20:00 | `21_7542540834751794462_quality.mp4` | Buttery soft, genuinely. ✨ |

### 2026-12-04 (4 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `22_7572387961954749727_quality.mp4` | Smoothing where you want it, stretch where you need it. ✨ |
| 12:40 | `23_7636036148225264910_quality_v8.mp4` | Still holding their shape after the wash. ✨ |
| 16:20 | `24_7525637488191229215_quality_v4.mp4` | The pair you reach for first. ✨ |
| 20:00 | `25_7633148574800317710_quality_v4.mp4` | Opaque. Every colour, every position. ✨ |

### 2026-12-05 (4 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `26_7672929075606113549_quality_v5.mp4` | Made to move in, not just to look at. ✨ |
| 12:40 | `27_7590078999020211487_quality_v1.mp4` | That turn-around moment. ✨ |
| 16:20 | `28_7560452769228934430_quality_v3.mp4` | Snatched at the waist, comfortable everywhere else. ✨ |
| 20:00 | `31_7572403358045146423_quality_v5.mp4` | Real fit, real movement. ✨ |

### 2026-12-06 (3 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `32_7504333083429145902_quality_v1.mp4` | Leggings that keep up with your day. ✨ |
| 14:30 | `34_7575659858871979295_quality_v1.mp4` | No dig. No roll. No fuss. ✨ |
| 20:00 | `35_7614212552402210079_quality_v2.mp4` | Supportive without feeling restrictive. ✨ |

### 2026-12-07 (3 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `36_7631245770020195597_quality_v1.mp4` | Flattering is an understatement. ✨ |
| 14:30 | `38_7593907960024272158_quality_v1.mp4` | Lightweight, but not thin. ✨ |
| 20:00 | `39_7593788472960372023_quality_v3.mp4` | Fits like it was measured for you. ✨ |

### 2026-12-08 (3 videos)

| local time | video | hook |
|---|---|---|
| 09:00 | `40_7674812663687400718_quality_v1.mp4` | Comfort you notice on hour nine. ✨ |
| 14:30 | `42_7532674694579883277_quality_v4.mp4` | Pair them with everything. ✨ |
| 20:00 | `43_7584986078252256525_quality_v5.mp4` | One pair in, and you'll want the set. ✨ |

## Clips worth a second look

| video | duration | size | slot |
|---|---|---|---|
| `07_7574625623411264798_quality_v1.mp4` | 271s | 163 MB | 2026-12-03 09:00 EST |
| `06_7588232373490158879_quality_v1.mp4` | 90s | 55 MB | 2026-12-02 20:00 EST |

Both are valid Reels (the API limit is 15 minutes), but they sit well outside the 10-30s shape of the other 23.

## Checks that passed

- All 25 are 9:16 (0.562) with an audio track
- No slot is inside Facebook's 10-minute minimum or past its 6-month maximum
- 4 Instagram posts a day is far under the 100/24h publishing quota
- The full publish path was rehearsed on video 1 on 2026-12-01: Shopify CDN
  upload, Facebook three-phase reel upload accepted and held, Instagram
  container reaching FINISHED. Nothing was published.

## Found during the rehearsal

**Audio: 5 files would have failed Instagram silently.** Instagram takes AAC-LC
only. Five renders carried HE-AACv2, which the container call accepts and then
fails during processing with error 2207076 -- days later, at the slot time, with
no useful message. Facebook accepts those files, so the same video would have
published on one surface and failed on the other.

Fixed with `normalise`, which re-encodes the audio and copies the video stream
through untouched (`-c:v copy`, verified by comparing the video stream's md5
before and after). The frames that were checked are still exactly the frames
that were checked. Affected: videos 1, 13, 15, 20, 21 in queue order.

**Logo, video 1: resolved.** `batch1_confirmed.json` records three CONFIRMED
Halara waistband badges on this source "in a delivered render". Those
confirmations are against `renders/top20/02_..._clean.mp4`. The queued file is
`top20_quality_v1/02_..._quality_v2.mp4`, a later pass, and at the exact frames
and boxes the reviewers cite (f28-83 at [456,513,473,531], f84-113 at
[441,512,483,533], f274-387 at [289,501,431,615]) the badge is present in
`clean` and absent in `quality_v2`. This says nothing about the other 24.

**Video 1 should not go out as it is.** It carries burned-in overlay text
reading `"BBL leggings" bulldozed your cheeks?` for roughly its first four
seconds, with no brand mention. Most of the batch had its overlay text
rebranded to Celeste L'Amour; this clip did not. It is also framed almost
entirely on the buttocks, which is the shape of content Meta restricts.

**Three other clips carry price or sale claims in the burned-in text**, which
will outlive whatever is true on the site: video 19 says leggings "dropped
under $25", video 13 says "On sale now!!!", video 17 says "about to buy another
pair with this sale".

## Before arming

1. **Overlay text.** Video 1 needs its text replaced or the clip dropped. Videos
   13, 17 and 19 carry sale or price claims burned in.
2. **Logo verification for the other 24.** Only video 1 has been checked against
   the review that found 17 unremoved marks. See `halara-logo-removal/review/README.md`.
3. **Rotate the Meta token** -- it was pasted into a chat prompt.
4. `host` uploads all 25 to the Shopify Files CDN. Only video 1 so far.

Then, and only then:

```
python -m scheduler.cli normalise      # already run; safe to re-run
python -m scheduler.cli host
python -m scheduler.cli arm            # shows the plan, sends nothing
python -m scheduler.cli arm --i-approve-posting
python -m scheduler.cli install-task --yes   # from the Desktop copy
```

To rehearse any single video without publishing anything:

```
python -m scheduler.cli test-post 7    # 1-based index in queue order
```

It uploads to the CDN, pushes a scheduled reel to Facebook and deletes it again,
and takes the Instagram container to FINISHED without calling `media_publish`.
Adding `--publish` is the only thing that makes either post live.
