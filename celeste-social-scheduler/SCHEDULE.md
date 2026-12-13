# Posting schedule -- UltraSculpt, 25 clips over 7 days

Generated from `state/queue.json`. **Nothing here has been posted or armed.**

Rebuild this exact queue with:

```
python -m scheduler.cli plan   --videos "<renders>/top20_quality_v1"   --videos "<renders>/batch2_quality_v1"   --platforms ig,fb --days 7 --window 09:00-20:00 --start 2026-12-02
python -m scheduler.cli normalise
```

## Shape

- 25 videos, 50 slots (each video posts to Instagram **and** Facebook)
- Timezone America/New_York, placement `reels`
- 4 / 4 / 4 / 4 / 3 / 3 / 3 per day -- as equal as 25 over 7 days allows
- Times spread evenly across 09:00-20:00 each day
- Order is highest-revenue first: `top20_quality_v1` then `batch2_quality_v1`
- Every file now carries an `_aaclc` suffix: the queue points at normalised
  copies in `videos/normalised/`, not at the renders themselves

## Day by day

### 2026-12-02 (4 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 1 | `02_7561198947209973022_quality_v2_aaclc.mp4` | "BBL leggings" bulldozed your cheeks? -- no brand mention |
| 12:40 | 2 | `04_7575311573435092255_quality_v5_aaclc.mp4` | "pov: your husband thinks thought you spent four times as much" (sic) |
| 16:20 | 3 | `05_7572614249713831199_quality_v8_aaclc.mp4` | **price/sale claim: “MEGA SALE!!!”** |
| 20:00 | 4 | `06_7588232373490158879_quality_v1_aaclc.mp4` | "Three words... CAT FISH pants- get them!!!" |

### 2026-12-03 (4 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 5 | `07_7574625623411264798_quality_v1_aaclc.mp4` | no price or sale claim |
| 12:40 | 6 | `08_7550412285655764279_quality_v1_aaclc.mp4` | no price or sale claim |
| 16:20 | 7 | `09_7549302586478791966_quality_v1_aaclc.mp4` | **price/sale claim: “over 50% off today”** |
| 20:00 | 8 | `21_7542540834751794462_quality_aaclc.mp4` | no price or sale claim |

### 2026-12-04 (4 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 9 | `22_7572387961954749727_quality_aaclc.mp4` | **price/sale claim: “MAJOR PRICE DROP TODAY”** |
| 12:40 | 10 | `23_7636036148225264910_quality_v8_aaclc.mp4` | no price or sale claim |
| 16:20 | 11 | `24_7525637488191229215_quality_v4_aaclc.mp4` | no price or sale claim |
| 20:00 | 12 | `25_7633148574800317710_quality_v4_aaclc.mp4` | no price or sale claim |

### 2026-12-05 (4 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 13 | `26_7672929075606113549_quality_v5_aaclc.mp4` | no price or sale claim |
| 12:40 | 14 | `27_7590078999020211487_quality_v1_aaclc.mp4` | no price or sale claim |
| 16:20 | 15 | `28_7560452769228934430_quality_v3_aaclc.mp4` | **price/sale claim: “about to buy another pair with this sale”** |
| 20:00 | 16 | `31_7572403358045146423_quality_v5_aaclc.mp4` | **price/sale claim: “On sale now!!!”** |

### 2026-12-06 (3 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 17 | `32_7504333083429145902_quality_v1_aaclc.mp4` | no price or sale claim |
| 14:30 | 18 | `34_7575659858871979295_quality_v1_aaclc.mp4` | **price/sale claim: “dropped under $25”** |
| 20:00 | 19 | `35_7614212552402210079_quality_v2_aaclc.mp4` | no price or sale claim |

### 2026-12-07 (3 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 20 | `36_7631245770020195597_quality_v1_aaclc.mp4` | no price or sale claim |
| 14:30 | 21 | `38_7593907960024272158_quality_v1_aaclc.mp4` | no price or sale claim |
| 20:00 | 22 | `39_7593788472960372023_quality_v3_aaclc.mp4` | no price or sale claim |

### 2026-12-08 (3 videos)

| local time | # | video | burned-in text |
|---|---|---|---|
| 09:00 | 23 | `40_7674812663687400718_quality_v1_aaclc.mp4` | no price or sale claim |
| 14:30 | 24 | `42_7532674694579883277_quality_v4_aaclc.mp4` | no price or sale claim |
| 20:00 | 25 | `43_7584986078252256525_quality_v5_aaclc.mp4` | no price or sale claim |

## Clips worth a second look

| video | duration | size | slot |
|---|---|---|---|
| `07_7574625623411264798_quality_v1_aaclc.mp4` | 271s | 163 MB | 2026-12-03 09:00 EST |
| `06_7588232373490158879_quality_v1_aaclc.mp4` | 90s | 55 MB | 2026-12-02 20:00 EST |

Both are valid Reels (the API limit is 15 minutes), but they sit well outside
the 10-30s shape of the other 23.

## Checks that passed

- All 25 are 9:16 (0.562) with an audio track
- No slot is inside Facebook's 10-minute minimum or past its 6-month maximum
- 4 Instagram posts a day is far under the 100/24h publishing quota
- The full publish path was rehearsed twice, on video 1 (2026-12-01) and on
  video 10: Shopify CDN upload, Facebook three-phase reel upload accepted and
  held, Instagram container reaching FINISHED. Nothing was published.

## Found during the rehearsals

**Audio: all 25 needed work, and 20 of them were missed the first time.**
Instagram takes AAC-LC. Five renders carried HE-AACv2 and were fixed first.
A later pass found that 20 of the remaining files ran at 44.1 kHz rather than
the 48 kHz Meta's reel specs quote, so `normalise` now resamples those too.
In both cases the video stream is copied through untouched (`-c:v copy`,
verified by comparing the video stream's md5 before and after), so the frames
that were checked are still exactly the frames that were checked.

**Error 2207076 is often transient, and does not mean the file is bad.**
Video 10 failed with it twice -- once at 44.1 kHz and again at 48 kHz, the same
bytes -- and then passed on a straight retry, with video 1 passing as a control
in the same run. `test-post` now builds a second container before believing a
rejection; the scheduled runner already retried the slot (`runner.MAX_ATTEMPTS`).
So the 44.1 kHz resample is standardisation, **not** a fix for that error, and
an earlier claim in this file that it was has been removed.

**Burned-in text: all 25 swept.** Each clip's overlay was read across its whole
runtime (temporal median in thirds, top band and bottom band). Six clips carry
a price or sale claim that will outlive whatever is true on the site:

| # | video | claim |
|---|---|---|
| 3 | `05_7572614249713831199...` | MEGA SALE!!! |
| 7 | `09_7549302586478791966...` | over 50% off today |
| 9 | `22_7572387961954749727...` | MAJOR PRICE DROP TODAY ON L'AMOUR TUMMY CONTROL LEGGINGS |
| 15 | `28_7560452769228934430...` | about to buy another pair with this sale |
| 16 | `31_7572403358045146423...` | On sale now!!! |
| 18 | `34_7575659858871979295...` | ...when Celeste L'Amour leggings dropped under $25 |

An earlier version of this file named videos 13, 17 and 19 as the ones carrying
claims. Those indices were wrong; the table above is from the full sweep.

Three more are worth a look for reasons other than price:

- **1** `02_...` -- `"BBL leggings" bulldozed your cheeks?` for its first four
  seconds, no brand mention, and framed almost entirely on the buttocks.
- **2** `04_...` -- `pov: your husband thinks thought you spent four times as
  much`, which is ungrammatical as burned-in text.
- **4** `06_...` -- `Three words... CAT FISH pants- get them!!!`, which sells
  the product as a way to look like someone else.

**Logo, video 1: resolved.** Three CONFIRMED Halara waistband badges are
recorded for this source against `renders/top20/02_..._clean.mp4`. The queued
file is a later pass, and at the exact frames and boxes the reviewers cite
(f28-83, f84-113, f274-387) the badge is present in `clean` and absent in the
queued render.

**Logo, video 7: resolved.** Four findings (two probable, on the waistband) are
recorded against the same older `clean` render. Every cited band -- f0-8,
f164-256, f272 and f532-548 -- was pulled from the queued render and is clean;
the badge is plainly visible in `clean` at 8x and gone in the queued file.

**Logo, video 10: resolved, and this one had eleven.** The source carries 11
CONFIRMED butterfly glyphs on the crop top and the legging waistband spanning
f0-937, i.e. most of the clip. The queued `quality_v8` render was checked at
every cited location at up to 3.2x, and swept frame by frame (all 967) by two
detectors keyed on different properties -- a bright hard-edged blob on dark
cloth, then the same with a persistence and dark-surround test. The only
candidates either detector ranked sit at two fixed screen positions in the
upper corners across the whole clip, which is scene furniture, not a mark on
moving cloth. No glyph survives in the render.

This says nothing about the other 22.

## Before arming

1. **Overlay text.** Six clips carry price or sale claims (table above) and
   three more have copy problems. Replace the text or drop the clips.
2. **Logo verification for the other 22.** Only videos 1, 7 and 10 have been
   checked against the review that found the unremoved marks. See
   `halara-logo-removal/review/README.md`.
3. **Rotate the Meta token** -- it was pasted into a chat prompt. The page
   access token was also printed in full in a session transcript.
4. `host` uploads all 25 to the Shopify Files CDN. Only videos 1 and 10 so far,
   and the pre-normalise copies of the other files are stale.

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
python -m scheduler.cli test-post 10   # 1-based index in queue order
```

It uploads to the CDN, pushes a scheduled reel to Facebook and deletes it
again, and takes the Instagram container to FINISHED without calling
`media_publish`. Adding `--publish` is the only thing that makes either post
live.

## Running unattended

**Where it runs:** `C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler-live`

Not this worktree -- worktrees get removed, and the task would break mid-campaign.
Not the Desktop checkout either: `main` is 10 commits ahead of this branch and
its working tree has uncommitted work from other sessions, so merging there was
not something to do unattended. The runtime is a plain copy outside version
control; this branch stays the source of truth for the code.

Keep the two in step by copying `scheduler/`, `run_task.pyw` and `captions.csv`
over after any change here. `state/` and `videos/normalised/` live only in the
runtime.

**Two tasks, both running `run_task.pyw` under `pythonw.exe`** so neither has
a console -- otherwise they would flash a window a few hundred times a day.
Everything either does is appended to `state/runner.log`. Note the runner logs
*nothing* when the queue is armed and no slot is due, so silence is normal.

| task | fires | wakes the machine |
|---|---|---|
| `CelesteSocialScheduler` | every 5 minutes | no |
| `CelesteSocialSchedulerWake` | once per Instagram slot (25 triggers) | **yes** |

They are split because "wake the computer to run" is a property of the task,
not of a trigger. One task doing both would wake the machine every 5 minutes
for the whole run, which on a laptop means it never really sleeps. The wake
task carries one trigger per slot, so the machine wakes 25 times, publishes,
and goes back to sleep; the 5-minute task is the catch-up pass while it is
already awake. Rebuild the wake task after any re-plan:

```
python -m scheduler.cli install-wake-task --yes
```

**The two surfaces behave differently, and this matters:**

| | who publishes | needs this PC awake |
|---|---|---|
| Facebook | Meta, server-side, from the scheduled reel uploaded at arm time | no |
| Instagram | this machine, via the 5-minute task | **yes** |

Instagram's API has no native scheduling -- a container is published the moment
you call `media_publish` -- so the local runner has to be alive at the slot
time. A missed slot is not lost: the runner publishes anything up to
`--max-late` (12h) behind, and retries three times before giving up.

**Sleep.** This machine is a laptop and sleeps after 45 minutes idle. Wake
timers were disabled system-wide, which meant no task could wake it; they were
enabled on 2026-12-02 with the owner's agreement, on both AC and battery:

```
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /setdcvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1
powercfg /setactive SCHEME_CURRENT
```

With those on and the wake task registered, Instagram slots fire on time from
sleep. If a wake is ever missed the slot is not lost: the 5-minute task
publishes anything up to `--max-late` (12h) behind, retrying three times.

**Hosting:** Instagram fetches each video from the Shopify Files CDN. Files at
or under 20 MB go up as a generic file and are served back byte-for-byte. Six
clips are larger than that and Shopify's staged upload refuses them, so those
go up as a `VIDEO` and Shopify transcodes its own copy. Facebook always
uploads the untouched local file, and a transcode cannot reintroduce a mark
that is not in the source.

**To stop it:**

```
python -m scheduler.cli remove-task          # unregister BOTH tasks
python -m scheduler.cli cancel --yes         # withdraw every slot not yet posted
```

Removing the tasks stops Instagram only. The Facebook reels are already held by
Meta at that point and have to be cancelled separately.

**Video 7 is queued twice.** It was published by hand on 2026-12-01 and its
slot still stands at 2026-12-03 16:20, so it posts a second time. Left in
place deliberately. To drop just that one:

```
python -m scheduler.cli cancel --slot 007-ig,007-fb --yes
```

---

## Links and product tags (2026-12-11)

### A scheduled reel cannot carry a clickable link

Meta One's Advanced tier sells "links in organic posts and reels", and that is
a real feature — but it is attached in the Instagram app's composer. The
Content Publishing API's reel container has **no link parameter**. Checked
against the full documented parameter list for `POST /{ig-user-id}/media`:
`media_type`, `video_url`, `caption`, `share_to_feed`, `collaborators`,
`cover_url`, `audio_name`, `user_tags`, `location_id`, `thumb_offset`,
`trial_params`, `product_tags`, `branded_content_sponsor_ids`,
`is_paid_partnership`, `is_ai_generated`, `poll_attachment`,
`is_poll_duration_extended`, `is_comment_prompt_used`, `alt_text`,
`access_token`. Nothing there takes a URL. The only mention of "link" in the
whole publishing guide is the note that link stickers are unsupported.

So the subscription does not reach this scheduler, however many links a month
it allows. Three things are available instead, and all three are now wired:

1. **The URL in the caption.** Every row of `captions.csv` now carries
   `https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0`
   on both platforms, and `planner.with_link()` appends it to any caption that
   somehow has no URL, so a new batch cannot go out pointing at nothing. On
   Instagram this is plain text — readable and copyable, not tappable. In a
   Facebook description it is a real link.
2. **The bio link**, which the Instagram CTA still names.
3. **A product tag**, below — the only tappable route to the product that an
   API publisher can create.

A clickable link on an Instagram reel therefore means posting that reel by
hand from the phone, within the subscription's monthly allowance. Meta's own
announcement gives no per-month number for it; the 4-per-month figure going
around comes from third-party blogs, not from Meta.

### Product tagging is built, and blocked on Meta's side

`scheduler/shop.py` resolves the product and `instagram.create_container()`
sends `product_tags`. The runner looks the product up once per run and posts
untagged, with the reason logged, if it cannot.

Today it cannot. `python -m scheduler.cli shop-status` reports:

```
@celestelamourr  (ig id 17841410048617145)
  approved Instagram Shop : NO
  catalogs available      : 0
  taggable product ids    : none -- account has no approved Instagram Shop
                            (shopping_product_tag_eligibility is false)
```

Which is the answer to "are products showing on Instagram?" — they are not.
The Shopify half is complete: the V10.0 legging is published to the
**Facebook & Instagram** channel, and the Meta catalog
`25301044682895076` ("Shopify Product Catalog (5k20rb-1r.myshopify.com)",
2,068 items) holds all 96 of its variants, published and in stock at $64.95,
under product group `1462644158833425`. What is missing is on Meta's side:
commerce account `724240030734599` has no approved Instagram sales channel, so
Meta hands back an empty `available_catalogs` and refuses tagging. That is a
Commerce Manager step plus Meta's review, not something a token can do.

Re-run `shop-status` after the Shop is approved. Nothing else needs changing:
the moment it returns ids, new reels go out tagged.

### The runner could post the same reel twice — fixed

Video 09's file went out twice 90 seconds apart on 3 December
(`reel/Dgf_d5NsYAN`, `reel/Dgf_mUfy3GL`). Two causes, both now closed:

- `Lock` was a check-then-write, which is not exclusive. It now creates the
  lock file with `O_CREAT|O_EXCL`, so the kernel picks the winner.
- A slot was only marked `posted` **after** `publish_now` returned, which takes
  a minute or more. A second run that loaded the queue inside that window
  found the slot still `armed` and published it again. The slot is now claimed
  as `publishing` and written to disk *before* Meta is contacted.

A slot left `publishing` by a crash is reported and never retried: Meta was
contacted and the answer never came back, so retrying could double-post. That
one needs a human to look at the account.

## The Shop went live, and the eligibility flag lied (2026-12-11, later)

The owner checked Instagram on mobile and saw products. They were right, and
this project was the thing still blocking tags.

What Meta actually returns now:

| probe | answer |
|---|---|
| `shopping_product_tag_eligibility` | **`false`** |
| `/{ig-user-id}/available_catalogs` | 1 catalog, `shop_name: "celestelamourr"`, 2068 products |
| `catalog_product_search` for the V10.0 legging | 1 hit, `product_id 27666062959758159`, **`review_status: "approved"`** |
| `is_checkout_flow` on that hit | `false` |

The flag disagrees with every other signal. `shop.eligible()` was a hard gate
in `product_ids()`, so tagging stayed off on an account that was ready. The
gate is gone: an approved hit from `catalog_product_search` is now the
authority, and the flag is only reported. Do not re-gate on it.

`is_checkout_flow: false` also settles the worry recorded above: tagging is
approved here *despite* checkout living on Shopify, so Meta's 2023 notice
about non-checkout Shops losing tags does not bite this account.

Verified by staging a real container, not by reading docs:

```
resolved product ids: ['27666062959758159']
product_tags payload: [{"product_id": "27666062959758159"}]
container created: 18234916228334954
  [03] FINISHED  Media has been uploaded and it is ready to be published.
```

It was left unpublished and expired on its own.

### A FINISHED container is not proof the tag renders

Meta accepts a container carrying a tag it will then drop, silently, on
publish. So `shop.tag_landed()` reads `product_tags` back off the published
media and the runner logs which of three things happened --
`tagged=`, `TAG DROPPED BY META`, or `tag sent, could not be confirmed`.
`None` (the call failed) is never reported as a missing tag.

### Links: the cap is the real constraint, not the API

There is still no link parameter -- endpoint introspection via `?metadata=1`
is disabled on these edges, so there is nothing hidden to find. But the
binding limit turns out to be the plan, not the API: Meta One Advanced allows
roughly **4 linked posts and 4 linked reels a month**, added by hand in the
app. Against a cadence of 25 reels a month, a link can never be the mechanism
that reaches every post.

So the division of labour is:

- **product tag** -- tappable, every reel, automatic, no cap. The answer to
  "put a link on each post".
- **Meta One link** -- 4 a month, by hand, spent on the best performers.
  `cli.py link-candidates` ranks live reels by engagement (a comment counts
  as three likes) so that choice is made on evidence.
- **caption URL** -- plain text on Instagram, a real link on Facebook.

### The 25 live reels can be tagged retroactively

`/{ig-media-id}/product_tags` exists and accepts `updated_tags`, so the reels
from the Dec 2-8 run do not have to be re-posted to become shoppable.
`cli.py tag-live` does this. It **prints a plan and writes nothing** unless
given `--yes`, because these are public posts with real engagement on them.
Dry run on 2026-12-11 found all 25 untagged.

Captions on `023-ig` and `025-ig` were still the pre-rewrite text promising a
bio link; they now carry the URL beside its CTA, so a retry points somewhere.

## All 25 live reels tagged, Black (2026-12-11, later still)

25/25 confirmed by reading `product_tags` back off each post.

### Tagging the product by name would have shown a RED legging

The catalog has exactly one searchable product, `27666062959758159`, with 96
variants. Its `retailer_id` is `45292181028915`, which Shopify resolves to
**"Evening Red / 7/8 Length / 4XL"** -- so the tag a name search produces
images a red legging. The colourway only exists at variant level.

Black is `29931114303152894` -> retailer_id `45292178112563` ->
Shopify **"Black / 7/8 Length / XS"**. Its image is the black hero shot,
verified by eye, not by filename.

Every variant is colour x length x size, so there is no size-free way to say
"black". XS is the right one to pin because it is the product's own first
variant -- the PDP opens there for everyone anyway -- and `is_checkout` is
false, so a tap leaves for the website regardless.

`config.DEFAULT_PRODUCT_TAG_ID` now pins this, and both the runner and
`tag-live` default to it. Do not let either fall back to the name search.

### review_status is blank on a variant and approved on the live tag

The catalog item reads `review_status: ""`, which looks like "not approved
for tagging" and is why `shop.product_ids()` (approved-only) would reject it.
Read the same tag back off a published reel and it says
`review_status: "approved"`. The field is simply not populated at variant
level. Blank is not a refusal.

### Two failure modes that both look permanent and are not

- **subcode 2207037**, "Cannot Tag Product ... may not have permission":
  hit 3 of 25, and every one succeeded on a later attempt with the same id.
  Throttling dressed as a permissions error.
- **empty readback straight after a successful write**: the tag needs a few
  seconds to appear. Checking immediately reported 4 drops; 1 was real and
  the rest were already there on the next pass.

`shop.tag_existing_verified()` now handles both -- sleep, retry, and confirm
by readback -- so a repeat run does not need hand-driven retries.

## The link question, settled from Meta's own help page (2026-12-11, final)

Two earlier claims in this file were wrong and are corrected here.

**Wrong: "roughly 4 linked posts and 4 linked reels a month".** That came from
third-party blogs. Meta's help page, *How to add links to your media on
Instagram with Meta One*, updated 2026-12-09, gives one combined allowance:
**Advanced 8, Expert 16, Max 24** links in posts and reels per month, resetting
on the subscription renewal date, no carry-over.

**Wrong: "links cannot be added to posts already shared".** Meta documents
exactly that: *Add a link to an existing Instagram post or reel* --
Options -> Edit -> Add link -> URL -> Done. An existing link can also be
edited within one hour of sharing without spending another credit.

### What actually solves "a link on every post"

Meta's page lists what does NOT count toward the monthly limit:

> Product links (including affiliate links) that are part of a business's
> existing commerce catalog on Meta

and separately:

> Products and affiliate product links are added through Add products and
> don't count toward your monthly Add link limit.

So the catalog product tag **is** a link in Meta's own terms, and it is
**uncapped**. All 25 live reels already carry it, and its destination was
checked against the catalog:

```
tag destination : https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0
                  (+ ?utm_source=facebook&utm_content=Facebook_UA&variant=45292178112563)
```

-- the exact product URL, with the Black variant preselected and UTM tracking
attached, which a hand-typed Add link would not carry.

### The API cannot do 'Add link', and this is now proven, not assumed

Posting every plausible parameter to a published post makes Meta enumerate
the editable set:

```
(#100) Requires one of the params:
       associated_clip_ids, caption, comment_enabled, location_id, status
```

No link field, under any spelling (`link`, `website_url`, `cta_link`,
`link_url`, `external_url`, `call_to_action`, `story_cta_link`,
`product_link`). Container creation has none either, and `?metadata=1`
introspection is disabled on these edges.

'Add link' is **Instagram-app-only**: no API, no desktop, no Business Suite
(its link field is greyed out when Instagram is selected). It cannot be
automated from here, and `link-candidates` therefore prints a ranked phone
worklist instead of pretending otherwise.

---

# The 39-video weekend run: built, not armed (2026-12-12)

Asked for: 19 posts on Saturday 12 Dec and 20 on Sunday 13 Dec, drawn from
the videos that were never queued, every one product-tagged, each with its own
caption ending in a link-in-bio line, a pinned comment under each post naming
the link, the tag and Buy 1 Get 1 Free, Facebook and Instagram both as reels,
evenly spaced, and nothing left to do by hand.

Everything buildable is built and the queue is sitting in `state/queue.json`
unarmed. Three parts of the brief could not be delivered as written, and all
three are facts about the platform or the store, not preferences:

| asked for | state |
|---|---|
| 19 Sat / 20 Sun, evenly spaced | **done** -- `plan --dates`, 36-37 min apart |
| a custom caption each | **done** -- 39 written, all distinct |
| "link in bio" at the end of the caption | **done** -- last line of all 78 |
| product tag on Instagram | **done** -- Black variant, as the live 25 |
| a comment under every post | **done** -- posted after the reel goes live |
| product tag on **Facebook** | **impossible** -- no such field on a page reel |
| **pinning** that comment | **impossible** -- no endpoint on either platform |
| "Buy 1, Get 1 Free" | **wrong offer** -- this product is Buy 2, Get 1 Free |
| videos "100% ready to go" | **blocked** -- none of the 39 is logo-cleared |

## Buy 1 Get 1 Free is not this product's offer

A full scan of all 837 discount nodes (paginated -- `first:20` has hidden a
live discount here before) found two ACTIVE B1G1F discounts and the V10.0
legging is on neither:

- `1470042931251` "UltraSculpt Pocket Legging - Buy 1, Get 1 Free" lists five
  products: both High-Rise Pocket Leggings, V2.0, and two older Tummy Control
  leggings.
- `1472142082099` "UltraSculpt V5 BOGO - Buy 1 Get 1 Free" lists one product,
  the V5.0 BOGO listing.

The V10.0's own data says b2g1f in three places that agree: the tag
`promo: Buy 2 Get 1 Free`, `custom.offer_family = b2g1f`, and
`custom.offer_primary_label = ["Buy 2 Get 1 free"]`.

So a post promising buy-one-get-one would land a shopper on a page where two
pairs cost $99.95 and nothing is free. The comment therefore says **Buy 2, Get
1 Free**, which is true today. `CELESTE_OFFER_LABEL` changes it in one line if
the discount is extended to cover this product.

(Noted in passing, not acted on: the V10.0's compare-at price is $59.95 while
its price is $64.95 -- compare-at below price. That is backwards and will
suppress any strikethrough.)

## Pinning, and Facebook product tags

Both were probed against the live account rather than read off a blog, and
both answers came from Meta itself.

**Instagram pinning.** POST to a comment id enumerates its one parameter:

    (#100) The parameter hide is required.

No `/pin` edge ("Tried accessing nonexisting field (pin)"), no
`pinned_comment` field on IG Media.

**Facebook pinning** looks worse than a refusal because it looks like a
success: POST to a page comment id answers `{"success": true}` for
`is_pinned`, for `pinned`, for `pin` -- and for a parameter named `zzz` that
does not exist. It rubber-stamps anything, and `is_pinned` is not readable
back, so a pin can never be confirmed. Treating that as working would be the
dropped-product-tag mistake again.

**Facebook product tags.** A page reel has no `product_tags`, `product_items`
or `tagged_products` field or edge. Meta's own docs put product tagging under
the Instagram Graph API only, and say the `video_reels` edge cannot be read at
all. Instagram keeps its tag; Facebook gets a comment with a live link
instead, which is the closest equivalent that surface has.

Both remaining jobs are about five seconds each in the app, per post:
long-press the comment -> Pin comment.

## The real blocker: not one of the 39 is cleared to post

The 39 never-queued videos are exactly the 39 `*_clean.mp4` renders with no
remediated `*_quality*` render. Reading `review/_items.json` per video rather
than in aggregate puts each one in one of three states:

| group | n | what the record says |
|---|---|---|
| `a-unverified` | **11** | sightings exist, no verifier ever judged them |
| `b-no-review-data` | **6** | never looked at, in any band |
| `c-confirmed-marks` | **22** | a verifier confirmed a Halara mark |

- **Confirmed (22):** ranks 1, 3, 29, 30, 37, 41, 44, 45, 46, 48, 49, 52, 53,
  55, 56, 57, 58, 61, 62, 63, 64, 65. Twenty are batch-2 garment-band
  confirmations, 1 to 12 sightings each. **Ranks 1 and 3 are batch-1 and carry
  three `SHIPPED` sightings each** -- that status means confirmed on a render
  already delivered, and rank 1's is logged `sure`, described as the
  butterfly-over-bar glyph below the waistband. These need re-rendering.
- **Unverified (11):** ranks 10-20, 54 sightings between them, all still
  `UNVERIFIED`. Review run `wf_92d307a4-947` died on a usage limit with its
  verify agents still queued behind 251 look agents.
- **Never reviewed (6):** ranks 47, 50, 51, 54, 59, 60 appear nowhere in the
  review record.

Unverified is not clean. The standing rule is verify every frame, and a
detector reporting nothing is not evidence.

The schedule keeps the 19/20 shape asked for and orders the videos least-bad
first, so Saturday is the 11 unverified plus the 6 never-reviewed plus 2
confirmed, and Sunday is the remaining 20 confirmed.

## The gate that makes this safe

`plan` now records a `logo_status` on every slot, read from the folder the
render sits in, and **`arm` refuses any slot that is not `cleared`** -- before
the credential checks and before `--i-approve-posting`, because an approval is
approval to post a schedule, never approval to put a competitor's logo on the
account. An unrecognised folder reads `unknown` and is refused too; defaulting
to cleared would mean a file dropped anywhere could post.

    $ python -m scheduler.cli arm --i-approve-posting
    Refusing to arm: 78 slot(s) are not cleared to post.
      confirmed-mark    44 slot(s)  e.g. 018-ig, 018-fb, 019-ig, 019-fb
      never-reviewed    12 slot(s)  e.g. 012-ig, 012-fb, 013-ig, 013-fb
      unverified        22 slot(s)  e.g. 001-ig, 001-fb, 002-ig, 002-fb

A render earns `cleared` by moving into `videos/<batch>/cleared/` after a
verifier has looked at its frames -- not from being re-rendered, and not from
a detector coming back empty.

## Where the files are now

All 64 renders were untracked (`.gitignore:170  **/renders/`) and existed only
inside the temporary worktree `remove-halara-videos-934527`. One worktree
cleanup would have deleted every copy. The 39 in this run are now copied into
the project, SHA-256 verified byte-for-byte, in folders named for their logo
status so the status is visible on disk:

    videos/batch39/a-unverified/        11 files, 177 MB
    videos/batch39/b-no-review-data/     6 files,  94 MB
    videos/batch39/c-confirmed-marks/   22 files, 378 MB

The other 25 already had copies in `videos/normalised/`. **The remaining
batch-1/batch-2 renders in that worktree are still the only copies.**

`find_videos` now resolves to absolute paths. A relative path survived every
interactive command and would have broken in the scheduled task, which
deliberately sets no working directory and so runs from `C:\Windows\System32`.

## To go live, once the renders are cleared

    python -m scheduler.cli normalise          # 13 of 39 carry HE-AACv2 audio
    python -m scheduler.cli host               # public URLs for Instagram
    python -m scheduler.cli arm --i-approve-posting
    python -m scheduler.cli install-wake-task --yes   # re-arm the wake timers

`normalise` copies the video stream bit-for-bit (`-c:v copy`), so a render
that has been frame-checked stays the render that was checked. The wake task
must be re-registered after arming: it writes one timer per Instagram slot
from the current queue, and the ones on it now are for the finished Dec 2-8
run.

The previous queue is archived at `state/queue-2026-12-02-to-12-08.json`.
