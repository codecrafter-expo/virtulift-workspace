# @thebranding.ai — teardown of the first 100 reels

Scraped 2026-10-21. 338,033 followers · 331 posts · follows 18 accounts.
Bio: "Cracking the psychology of going viral / Helping you grow + scale faster on IG".
Link in bio: a Gumroad product (`thebrandingai.gumroad.com/l/vcnwgl`) selling 5,000 hooks.

## What was collected

| | |
|---|---|
| Post index | 140 reels harvested newest-first off the reels grid, with the view count on each tile |
| Analysed set | the **first 100** (most recent 100 reels) |
| Downloaded | 100/100 `.mp4`, 442 MB, all 720x1080, all with audio |
| Metadata | 100/100 captions, durations, comment counts, view counts — zero fetch failures |
| Visual read | 93/100 contact sheets read frame by frame (9 stills each) |
| Transcripts | 100/100, WhisperX small on GPU, zero failures (22.3 min) |

Every number below is measured, not estimated. Like counts are the one thing
Instagram withholds from a logged-out fetch, so they are absent rather than guessed.

## The numbers

**Views across the 100 reels**

| | views |
|---|---|
| total | 22,829,500 |
| mean | 228,295 |
| **median** | **74,950** |
| p25 / p75 | 53,900 / 147,000 |
| p90 | 327,000 |
| max / min | 4,800,000 / 17,300 |

The mean is three times the median because five posts carry the account:
4.8M, 2.5M, 2.0M, 1.5M, 1.4M. Those five are **53% of all views** in the set.
The top post alone is 21%.

**Length.** Median 44.9s, mean 44.8s, range 15.5–68.5s. Longer does slightly
better, but the effect is small next to the outliers:

| duration | n | median views |
|---|---|---|
| 20–35s | 11 | 65,900 |
| 35–50s | 58 | 75,050 |
| 50s+ | 30 | 89,850 |

**Reach is not trending up.** Split by recency (1 = newest):

| posts | median views | best in block |
|---|---|---|
| 1–25 (newest) | 75,000 | 327,000 |
| 26–50 | 114,000 | 4,800,000 |
| 51–75 | 75,100 | 2,500,000 |
| 76–100 (oldest) | 65,900 | 299,000 |

Every breakout in the set sits in the 26–75 band. **The most recent 25 posts have
not produced a single hit above 327K** while posting the same format at the same
cadence. The engine still floors at ~30–75K, but the ceiling has stopped firing.

**Other measured facts**

- Median comment rate 0.42% of views (p90 1.21%).
- Captions are tiny: median **56 characters**, usually one declarative line.
- Hashtags on **2 of 100** posts. They are not a discovery lever here.
- "Save" appears in 35 captions, "follow" in 35, an explicit comment-to-DM ask in only 2.
- **100 of 100 use "Original audio."** No licensed music anywhere in the set.
- 0 silent videos.

## The template

All 100 are the same machine. Across 93 sheets read frame by frame I found no
structural exception other than the two sponsored posts.

1. **Open on somebody else's viral clip, full-bleed, with its original on-screen
   caption left in place.** No intro, no face, no logo. The borrowed clip does the
   scroll-stopping.
2. **Cut to black cards with one phrase of white kinetic text at a time** —
   `PATTERN INTERRUPT`, `DELAYED REVEAL`, `WITNESS HOOK`, `BORROWED FAMILIARITY`.
   The lesson is delivered a word or two per beat, so the eye never rests.
3. **Show the receipts.** A phone-frame inset of the borrowed post with its view
   counter and a drawn arrow: 10.5M, 25.9M, 45.3M, 87.6M, 147M. Often the
   borrowed post's own like/comment/share numbers are left visible.
4. **Name the formula**, usually as a stacked three-word stanza
   (`DANGER / ANTICIPATION / SURPRISE`), frequently closing on "THAT'S THE FORMULA".
5. **Close on a screen recording scrolling their own hooks document** — the Gumroad
   lead magnet — under a one-word CTA (`COMMENT`, `SEND`, `SHARE`, `5,000`).

A reaction-meme cutaway (Mr Bean, Kermit, Jimmy Fallon, SpongeBob) punctuates the
middle of most of them. The account never shows a face of its own and never films
anything: it is a commentary layer over other people's footage.

## What actually drives reach

Reach tracks **the spectacle of the borrowed clip**, not the quality of the
analysis. The commentary, text animation, proof tiles and CTA are near-identical
in all 100, so they cannot explain a 280x spread between best and worst.

**The 1M+ posts all borrowed physically dramatic footage:**

| # | views | borrowed clip |
|---|---|---|
| 30 | 4.8M | coffee poured through a shop window into a cup held outside |
| 56 | 2.5M | BMW's own verified post, a car drifting |
| 59 | 2.0M | dashcam near-miss, then a food spread on a Ferrari bonnet |
| 38 | 1.5M | hot-chicken sauce poured on a white sweep |
| 57 | 1.4M | a chef passing a pizza out of an upstairs window |

**The floor is made of clips with nothing to watch:**

| # | views | borrowed clip |
|---|---|---|
| 3 | 17.3K | three talking-head POV clips |
| 96 | 28K | a golfer mid-swing, static |
| 100 | 29.7K | phone-UI screen recordings |
| 75 | 31.9K | story editor and meme screenshots |
| 90 | 32.5K | dim restaurant interiors |

**Both sponsored posts are in the bottom 8 of 100.** #65 (Claude + Higgsfield MCP,
35.9K) and #34 (Higgsfield Marketing Studio, 34.7K) are the only two posts that
carry no borrowed viral clip and no proof counters — just screen recordings of a
tool. They underperform the median by ~53%. Whatever those placements paid, they
cost roughly 40K views each against format.

## What the transcripts settle

With all 100 voiceovers transcribed, the claim above — that the clip carries the
reach and the commentary does not — is testable rather than asserted. It survives.

**The size of the proof the script cites does not predict reach.** 74 of the 100
scripts quote a donor view count. Grouped by how big that number is:

| donor number cited | n | median views |
|---|---|---|
| under 5M | 14 | 84,000 |
| 5M – 20M | 25 | 85,300 |
| 20M – 50M | 20 | 103,000 |
| 50M+ | 15 | 74,000 |

Flat and non-monotonic. Citing a 90M-view donor does nothing for you that a
7M-view donor does not.

**Script shape does not predict reach either.** Speech rate (median 178 wpm) splits
80,200 slow vs 69,000 fast. Script length splits 86,750 / 69,000 / 67,300 across
three bands with no order to it. And the hooks are barely distinct in the first
place: six 4-word openings account for 26 of the 100 reels.

**One apparent effect turned out to be a measurement artifact, and it is worth
recording because it nearly made it into this report.** Grouping by hook length
showed reels with an opener of eight words or fewer at a median of 342,000 against
76,850 for long openers — a 4.4x gap, holding donor size constant. It is not real.
The "hook" is the first ASR segment, and in those reels the first thing on the
audio track is *the borrowed clip's own dialogue*, not the account's narration:
"Look.", "And I'm feeling good", "You can trust everybody." That last one is the
bank-counter clip in #42, which the contact sheet had already shown. So the group
was selecting for reels that open on loud donor audio, measured on n=9, two of
which are breakouts — drop those two and the median falls to 104,000. Against
76,850 for the thirty long-opener reels in the same band, with three of those
thirty above 342,000, there is nothing left.

The script is a delivery mechanism. Nothing measurable about how it is written
moves the number.

## How it is produced

The donor library is small and **recycled**. The same borrowed clips reappear
under a different named trigger weeks apart:

- Nike jogger frozen in an ice block and axed free → #1, #45, #52, #80
- Five Guys candid ("How sad can you be") → #55 and #70
- Firework-fuse-in-the-pocket → #11 and #25

One sourced clip yields several posts. Combined with no filming, no face, no
licensed music and a 45-second runtime, the marginal cost of a post here is an
edit and a voiceover — which is what lets them hold a near-daily cadence.

Note what the account teaches in #60 and #67: a hair drawn onto a cheesecake and
onto fried chicken, labelled `EDITING` → `THAT'S PSYCHOLOGY`. The "hair in the
food" is an added-in-post bait, and they present it as technique. #61 is explicitly
titled around why **reposting** works. The strategy on offer is reposting plus
manufactured irritation, not origination.

## Honest risks in the model

- **Rights.** The entire format is built on other creators' footage used without
  any visible licence. It survives on Instagram's tolerance, not permission. If
  you copy this, you inherit that exposure — and for a brand account with a
  storefront attached, that is a materially different risk than for a faceless page.
- **A single-donor dependency.** 53% of the reach came from five lucky donor
  clips. The format has no mechanism to manufacture a breakout; it can only find one.
- **The ceiling has stopped firing** in the last 25 posts, which is the thing to
  watch if you are benchmarking against them.

## What transfers to a brand account

The parts that are not rights-encumbered and that the data supports:

1. **Open on the most physically interesting second you have**, not on a face or a
   logo. Every top post here proves the first frame does the work.
2. **One claim per caption, ~56 characters.** No hashtag blocks — they contributed
   nothing across 100 posts.
3. **Original audio only.** 100/100 here, which also sidesteps music rights.
4. **Proof on screen beats proof in words** — the counter-with-an-arrow motif is
   the single most repeated device in the set.
5. **A 45-second runtime** with a cut every 1–2s; the 50s+ bucket outperformed.
6. Do **not** expect a tool-demo or product-explainer cut to perform like the
   organic format — on this account that pattern cost half the median reach, twice.

## Limits of this data

- **Like counts are absent, not zero.** Instagram withholds them from a logged-out
  fetch, so the parser writes `null`. Comment counts and view counts are real.
- **No absolute post dates.** Embeds drop `taken_at_timestamp`; recency here is
  grid order, which is reliable for ordering but not for dating or cadence.
- **Seven contact sheets** (#35, #78, #79, #85, #91, #94, #99) were not read frame
  by frame. All seven are mid-band (43K–255K) and their captions and transcripts
  place them inside the same template.
- **Transcripts are ASR** on hard-cut edits over music, and the first segment
  frequently belongs to the borrowed clip rather than the narration — as the hook
  test above found the hard way. Treat segment boundaries and brand-name spellings
  as approximate.
- **n = 100, with five posts holding 53% of the reach.** Every cut in this report
  is a median with its group size printed, and the small groups are flagged where
  they appear. Nothing here is a controlled experiment; the account varies the
  donor clip and the script together, and only the donor clip tracks the outcome.
