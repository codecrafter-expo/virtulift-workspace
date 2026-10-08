# Posting plan — @redlightthearpy (John Malek page)

Target account: `@redlightthearpy` — OpusClip `post_account_id 6a65185276f7e08b4d86fc7a`,
platform TIKTOK_BUSINESS. OpusClip is an audited TikTok partner, so posts through it
can be `public` (the `SELF_ONLY` cap that applies to unaudited apps does not bite here).

---

## The sound problem — read this before choosing a route

**No API can attach a TikTok trending sound.** OpusClip's post endpoint and TikTok's
own Content Posting API both take a finished file and keep whatever audio is baked
into it. Sound selection lives only in the TikTok app. There is no parameter for it.

That matters because attaching a trending sound is what puts a post into that sound's
discovery feed — for a page being grown from cold, it's the strongest single lever
available. Automated posting trades it away.

I also won't bake a copyrighted trending track into the files: it doesn't earn the
sound-page distribution anyway (TikTok only credits sounds attached natively), and it
invites a copyright mute or takedown on a page you intend to monetise.

### Route A — manual *(the only route that works, and also the best one)*
Post from the TikTok app. Per video: pick a sound trending that day, drop original
audio to 0–20%, paste the caption below. Use TikTok's built-in scheduler for the
3-hour spacing — it does exactly what you asked me to automate, natively.

~2 minutes per post, and it keeps both things automation costs you: the trending-sound
attachment and the intact watermark. Routes B and C below are ruled out on evidence,
not preference.

### Route B — automated via OpusClip — ❌ RULED OUT, TESTED
I tested this end to end on `04_sphere` (project `P3072823gDZ9`) rather than assume it
would work. **It damages the video.** OpusClip re-frames anything imported for posting:

| | Mine | After OpusClip |
|---|---|---|
| Footage band | rows 420–1499 (height 1080) | rows 400–1919 (height 1520) |
| Black bars | clean black | **blurred, zoomed copy of the footage** |
| `@johnmalek` watermark | present | **destroyed** |

The square band and caption survive, but the watermark — required on every video by the
campaign doc — is overwritten by the blurred fill, and the crisp black bars that define
the reference format are gone. Setting `skipSlicing` and `enableCaption:false` does not
prevent it; the reframe happens on import regardless.

So OpusClip cannot be used as a posting pipe for this format. It stays useful for what
it's actually good at: clipping the long-form vlogs.

### Route C — automated via Composio TikTok — ❌ BLOCKED
No active connection, and the OAuth flow can't run in a non-interactive session. Would
need authorising via `claude mcp` / `/mcp` first. Even then its own schema warns that
unaudited apps are restricted to `SELF_ONLY` — private posts, zero views.

---

## The giveaway pillar CAN be automated

Important distinction: the reframe damage above only happens to files **imported into**
OpusClip. Clips OpusClip generated itself are native output and pass through untouched —
so those *can* be scheduled to `@redlightthearpy` automatically, no format loss.

Project `P30728161NM6` (the $1,000 sandwich-tip vlog) produced **29 clips**, 18–39s,
scores 92–99. Top of the ranking:

| Clip ID | Title | Len | Score | Hook / Trend |
|---|---|---|---|---|
| `VmYXoF0clq` | $1000 Giveaway for Sandwich Shop Workers! | 25s | 99 | 9 / 9 |
| `9QZVhg0oaD` | My Santa Claus Dream Was Crushed | 39s | 98 | 9 / 8 |
| `WvIj59EUuw` | Beat Traffic | 26s | 97 | 8 / 8 |
| `7hXb4WgL2u` | My Wild Night | 20s | 96 | 8 / 8 |
| `tT8ZsCudzA` | Genesis vs. Lamborghini | 18s | 95 | 8 / 8 |
| `pEA4alRp8I` | Porto's LA | 20s | 94 | 8 / 8 |
| `l0fEb51rwq` | Korean Pizza | 26s | 93 | 8 / 7 |
| `airhCuGxEJ` | Shocking Survival Story | 19s | 92 | — |

These have Opus's own captions burned in and no `@johnmalek` watermark, so they're a
different look from the meme batch — fine, since the campaign treats giveaway as its own
pillar. Say the word and I'll schedule these at 3-hour spacing.

Note the earlier duplicate runs (`P3072623PgHl`, `P3072622xdgF`) are the ones that each
returned a single 1581s file. Ignore those; `P30728161NM6` is the good one.

---

## Cadence note

Ten posts at a strict 3-hour interval spans 30 hours, so 3–4 of them land between
1am and 6am Pacific — dead hours on a cold page. Two options:

- **Strict 3h** (what you asked for): first post now, then every 3h straight through.
- **3h within an active window** (suggested): 3-hour spacing inside 09:00–00:00 PT,
  6 slots/day, finishing early on day 2. Same spacing, no overnight burn.

I've defaulted the schedule below to the active-window version. Say the word and I'll
switch to strict.

---

## Captions + hashtags

Every set leads with `#johnmalek` and pairs broad reach tags with tags matched to what's
actually on screen. ~10 tags each, which is where TikTok's returns flatten out.

**01_sunday_reset** — "Sunday scaries" → "Sunday in Medellín"
> Cortisol went to zero 🇨🇴 where should I go next?
> `#johnmalek #medellin #colombia #sundayreset #cortisol #softlife #travel #fyp #foryoupage #viral`

**02_staying_in** — "Me at 9pm" → "Me at 1am"
> Every single time 😭 tag the friend who does this to you
> `#johnmalek #vegas #lasvegas #nightout #relatable #bros #boysnight #fyp #foryoupage #viral`

**03_bro_vs_her** — "Her: we need to talk" → "Bro: I got bottles"
> Only one of these raises your cortisol and it's not bro 😤
> `#johnmalek #bros #cortisol #relatable #vegas #bottleservice #guys #fyp #foryoupage #viral`

**04_sphere** — "The Sphere in person"
> No video does it justice. Have you been yet?
> `#johnmalek #sphere #spherelasvegas #lasvegas #vegas #sphereexperience #bucketlist #fyp #foryoupage #viral`

**05_told_my_mom** — "What I told my mom" → "What I actually did"
> Mom if you're seeing this I was asleep by 10 🙏
> `#johnmalek #vegas #lasvegas #whathappensinvegas #relatable #nightout #fyp #foryoupage #viral`

**06_ufc_seats** — "Bro: the seats are mid" → "The seats:"
> Bro fumbled that description 😭 UFC from the floor is different
> `#johnmalek #ufc #mma #ufcvegas #octagon #frontrow #vegas #fyp #foryoupage #viral`

**07_ringside** — "I got us decent seats" → "Decent seats:"
> Ryan Garcia three rows back. Bro owes me for life.
> `#johnmalek #ryangarcia #boxing #kingryan #ringside #frontrow #fight #fyp #foryoupage #viral`

**08_business_class** — "Me booking the 6am flight" → "Bro upgrading us"
> I saved $80. Bro saved the whole trip 💀 who's the better travel partner?
> `#johnmalek #businessclass #travel #japan #tokyo #flightupgrade #luxurytravel #fyp #foryoupage #viral`

**09_thai_food** — "$18 Thai food in America" → "$6 Thai food in Thailand"
> Six dollars. I'm never eating at home again 🇹🇭
> `#johnmalek #thailand #bangkok #thaifood #foodie #streetfood #travel #fyp #foryoupage #viral`

**10_my_monday** — "Everyone else on Monday" → "Me on Monday"
> Left the 9–5 and my cortisol never recovered (it went down)
> `#johnmalek #monday #medellin #remotework #softlife #cortisol #digitalnomad #fyp #foryoupage #viral`

---

## Post order

Deliberately front-loaded with spectacle. On a cold page the algorithm has no audience
signal to work with, so the first few posts need to hold attention on visuals alone.
The comparison memes reward viewers who already know the page, so they come later.

| # | Video | Why here |
|---|---|---|
| 1 | 04_sphere | Strongest cold-open visual; Sphere is a search term in its own right |
| 2 | 07_ringside | Ryan Garcia is a name people search |
| 3 | 06_ufc_seats | UFC octagon footage, same logic |
| 4 | 09_thai_food | Food + price shock travels without context |
| 5 | 02_staying_in | First comparison meme; universally relatable |
| 6 | 08_business_class | Travel flex with a clean punchline |
| 7 | 01_sunday_reset | Introduces the cortisol-gauge running bit |
| 8 | 10_my_monday | Reuses the gauge bit — pays off better after #7 |
| 9 | 05_told_my_mom | Vegas chaos; lands harder once the page has a voice |
| 10 | 03_bro_vs_her | Sharpest edge, save for an audience that knows you |
