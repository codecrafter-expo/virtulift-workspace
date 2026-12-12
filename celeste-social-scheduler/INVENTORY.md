# Video inventory -- what has gone out, and what has not

Generated 2026-12-11 from `state/queue.json` plus the three source folders,
with every Facebook id checked against Meta by lookup. Regenerate it rather
than editing it by hand.

## The short answer

| | count |
|---|---|
| videos in the two render folders | **64** (20 in `top20`, 44 in `batch2`) |
| of those, carried through the second logo-removal pass (`*_quality*`) | **25** |
| posted to Instagram | **23** |
| published on Facebook | **25** (all 25, verified against Meta) |
| failed on Instagram, live on Facebook | **2** |
| never queued -- no remediated render exists | **39** |
| CatShrank BATCH#66 exports (V1-V5) | **5**, none posted |

Everything that was queued has run. The schedule covered 2 Dec to 8 Dec and
is finished: 23 of 25 reels went out on Instagram, all 25 on Facebook.

## Not posted, and why

### Failed on Instagram -- ready to retry, nothing to re-render

Both are already hosted on a public URL and both are **live on Facebook**.
Instagram rejected them with error 2207076 after three attempts each.
That error is often transient -- it has cleared on a retry before -- so these
are worth one more run, not a re-render.

| # | file | Facebook | Instagram |
|---|---|---|---|
| 40 | `40_7674812663687400718_quality_v1_aaclc.mp4` | published | failed 2207076 x3 |
| 43 | `43_7584986078252256525_quality_v5_aaclc.mp4` | published | failed 2207076 x3 |

### Never queued -- not cleared to post

**2026-12-12 update.** Reading `review/_items.json` per video instead of in
aggregate puts these 39 in three states, not two:

- **22 have a CONFIRMED mark:** ranks 1, 3, 29, 30, 37, 41, 44, 45, 46, 48,
  49, 52, 53, 55, 56, 57, 58, 61, 62, 63, 64, 65. Ranks 1 and 3 are batch-1
  and carry three `SHIPPED` sightings each -- confirmed on a render already
  delivered, rank 1's logged `sure` as the butterfly-over-bar glyph. These
  need re-rendering.
- **11 are UNVERIFIED:** ranks 10-20, 54 sightings, none ever judged, because
  review run `wf_92d307a4-947` died on a usage limit with its verify agents
  still queued. Finishing that run is what would clear them.
- **6 were NEVER REVIEWED:** ranks 47, 50, 51, 54, 59, 60 appear nowhere in
  the review record.

Unverified is not clean. All 39 are now copied into the scheduler project
under `videos/batch39/`, in folders named for that status, and `arm` refuses
any slot whose `logo_status` is not `cleared`. See SCHEDULE.md,
"The 39-video weekend run".


These are the `*_clean.mp4` files in `renders/top20` and `renders/batch2`.
They are **not** simply unscheduled: they are the earlier de-branding pass,
and the review runs recorded in `halara-logo-removal/RESUME.md` found marks
still in them -- 143 confirmed garment-band sightings across 31 of the 44
batch-2 videos, and a batch-1 re-sweep that logged 112 sightings
(39 sure / 28 probable / 45 possible) against files that had already shipped.
The 25 `*_quality*` renders are the remediated set; the other 39 have no
remediated render at all. Queueing a `_clean` file would risk putting a
Halara mark on the Celeste account.

**top20 -- 13 with no remediated render**

| # | TikTok id | MB |
|---|---|---|
| 01 | 7579050132944014605 | 41.7 |
| 03 | 7572072268587715895 | 48.0 |
| 10 | 7442724689773858078 | 17.2 |
| 11 | 7577221092314451231 | 7.7 |
| 12 | 7663103314921327903 | 6.0 |
| 13 | 7571680182533229837 | 7.8 |
| 14 | 7571281505339706654 | 10.4 |
| 15 | 7572726480719875341 | 23.5 |
| 16 | 7601616411261275447 | 5.8 |
| 17 | 7602366880669617438 | 13.2 |
| 18 | 7533800861458320695 | 31.9 |
| 19 | 7625049757303524622 | 1.8 |
| 20 | 7573443558061919502 | 43.8 |

**batch2 -- 26 with no remediated render**

| # | TikTok id | MB |
|---|---|---|
| 29 | 7500400789542849838 | 12.6 |
| 30 | 7560818402932165918 | 7.7 |
| 37 | 7546361754247384375 | 26.1 |
| 41 | 7573113474851589390 | 4.6 |
| 44 | 7596867533731335479 | 17.8 |
| 45 | 7557542930043424013 | 12.1 |
| 46 | 7623515837378465037 | 7.4 |
| 47 | 7618000832306351391 | 3.3 |
| 48 | 7603841172867419422 | 19.3 |
| 49 | 7560815774298819895 | 23.9 |
| 50 | 7549907241655078175 | 2.8 |
| 51 | 7687992191305665823 | 19.6 |
| 52 | 7562650171566247198 | 23.0 |
| 53 | 7455499514678381870 | 9.8 |
| 54 | 7602633126048828685 | 14.9 |
| 55 | 7418567598926777643 | 16.5 |
| 56 | 7552003732091702541 | 4.1 |
| 57 | 7554898412932451614 | 11.7 |
| 58 | 7558493530621054221 | 8.4 |
| 59 | 7623614171501923597 | 21.2 |
| 60 | 7627567488825314591 | 28.3 |
| 61 | 7685182122432154893 | 16.1 |
| 62 | 7534070623446879518 | 15.1 |
| 63 | 7674124794652069133 | 12.0 |
| 64 | 7573557814497479950 | 6.6 |
| 65 | 7565727248020409614 | 16.3 |

### CatShrank BATCH#66 -- postable as they stand

`0 - Export` holds five finished variants plus the uncaptioned source.
All five are 1080x1920, 30 fps, 2:06, h264 + AAC-LC at 48 kHz -- inside
every Reels limit, and the audio profile Instagram wants. The only
awkwardness is size: ~300 MB at 19.9 Mbps, far above the cap on a Shopify
`GenericFile` upload, so `host` sends them by the VIDEO route and Shopify
transcodes the copy Instagram fetches (see `scheduler/host.py`).

| file | MB | status |
|---|---|---|
| `Celeste L'Amour - BATCH#66 - CatShrank - Video - V1.mp4` | 297.5 | not posted -- ready to queue |
| `Celeste L'Amour - BATCH#66 - CatShrank - Video - V2.mp4` | 297.5 | not posted -- ready to queue |
| `Celeste L'Amour - BATCH#66 - CatShrank - Video - V3.mp4` | 297.5 | not posted -- ready to queue |
| `Celeste L'Amour - BATCH#66 - CatShrank - Video - V4.mp4` | 297.5 | not posted -- ready to queue |
| `Celeste L'Amour - BATCH#66 - CatShrank - Video - V5.mp4` | 297.5 | not posted -- ready to queue |
| `Orginal Video - No Captions of Text.mp4` | 39.6 | not posted -- source, no captions -- probably not for posting |

`0 - Export/Old/` holds five superseded copies of V1-V5. Ignore them.

## Posted to Instagram

| # | slot | local time | reel |
|---|---|---|---|
| 02 | 001-ig | 2026-12-02 09:00 EST | https://www.instagram.com/reel/DgcuFKYBkFY/ |
| 04 | 002-ig | 2026-12-02 12:40 EST | https://www.instagram.com/reel/DgdHMQQqS6N/ |
| 05 | 003-ig | 2026-12-02 16:20 EST | https://www.instagram.com/reel/DgdgbQHsDxR/ |
| 06 | 004-ig | 2026-12-02 20:00 EST | https://www.instagram.com/reel/Dgd5qSLTDnO/ |
| 07 | 005-ig | 2026-12-03 09:00 EST | https://www.instagram.com/reel/Dgf_mUfy3GL/ |
| 08 | 006-ig | 2026-12-03 12:40 EST | https://www.instagram.com/reel/Dgf_smIBfQD/ |
| 09 | 007-ig | 2026-12-03 16:20 EST | https://www.instagram.com/reel/DggFQ9DPbWy/ |
| 21 | 008-ig | 2026-12-03 20:00 EST | https://www.instagram.com/reel/Dggek47BDNL/ |
| 22 | 009-ig | 2026-12-04 09:00 EST | https://www.instagram.com/reel/Dgh3mgYp13S/ |
| 23 | 010-ig | 2026-12-04 12:40 EST | https://www.instagram.com/reel/DgiQ5NNOD99/ |
| 24 | 011-ig | 2026-12-04 16:20 EST | https://www.instagram.com/reel/Dgip9I8uV7m/ |
| 25 | 012-ig | 2026-12-04 20:00 EST | https://www.instagram.com/reel/DgjDP9wpQdM/ |
| 26 | 013-ig | 2026-12-05 09:00 EST | https://www.instagram.com/reel/DgkyTLLvEiE/ |
| 27 | 014-ig | 2026-12-05 12:40 EST | https://www.instagram.com/reel/Dgk1kuXhLzA/ |
| 28 | 015-ig | 2026-12-05 16:20 EST | https://www.instagram.com/reel/DglOv-JhOzC/ |
| 31 | 016-ig | 2026-12-05 20:00 EST | https://www.instagram.com/reel/Dgln7TBhx50/ |
| 32 | 017-ig | 2026-12-06 09:00 EST | https://www.instagram.com/reel/DgnBMWDwVrU/ |
| 34 | 018-ig | 2026-12-06 14:30 EST | https://www.instagram.com/reel/Dgnm9JCuxC7/ |
| 35 | 019-ig | 2026-12-06 20:00 EST | https://www.instagram.com/reel/DgoMuPYti-A/ |
| 36 | 020-ig | 2026-12-07 09:00 EST | https://www.instagram.com/reel/Dgp9A78hj61/ |
| 38 | 021-ig | 2026-12-07 14:30 EST | https://www.instagram.com/reel/DgqMcmLiPxs/ |
| 39 | 022-ig | 2026-12-07 20:00 EST | https://www.instagram.com/reel/Dgqxi9Wh7Fp/ |
| 42 | 024-ig | 2026-12-08 14:30 EST | https://www.instagram.com/reel/DgtJPLrRSGV/ |

### Two posted twice

Video 09 (`09_7549302586478791966`) is on the account **three** times:
once from the 2 Dec rehearsal that was published on purpose
(`reel/DgbqXj1x4Z5`), once from slot 007-ig (`reel/DggFQ9DPbWy`), and the
file queued at 005-ig went out twice 90 seconds apart
(`reel/Dgf_d5NsYAN` and `reel/Dgf_mUfy3GL`) because two runner processes
were live at once. The second of those is the runner bug fixed on
2026-12-11 -- see the note at the top of `scheduler/runner.py`.
