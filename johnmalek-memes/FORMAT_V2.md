# Format v2 — reverse-engineered from @vincent_empire4 + @malekunscripted

Measured from the top 4 videos across both accounts (pulled and probed, not guessed).
Old M1 "cortisol gauge" format is retired.

## Both accounts are already @johnmalek promo channels

Worth knowing before copying anything: these aren't neutral references.

| | @vincent_empire4 | @malekunscripted |
|---|---|---|
| Followers | 17,700 | — |
| Total likes | 959,200 | — |
| Videos | 225 | — |
| Best video | 680,412 plays / 105,937 likes | 1,159,283 plays |
| Peak like rate | **15.6%** | 12.2% |
| Duration median | 14.3s | 12.3s |
| Hashtags | `#fyp #relatable #money #motivation #sucess #inspiration` | `#moneymotivation #millionaire #success #Lifestyle #luxury` |

Nearly every caption on both ends with **"Follow @johnmalek on IG"**. `#sucess` and
`#moeny` are misspelled in the originals and they keep them — I'd not replicate typos.

## The engagement shape is the whole insight

Shares beat comments by 10–50×. One @malekunscripted video: **27,524 shares vs 1,537
comments** on 572k plays. Another: 11,190 shares, 509 comments.

This is not content people argue about — it's content people *send to a friend*. That
dictates everything: captions address a "you"/"bro", the payoff is emotional rather than
debatable, and "Send to your bro" is used verbatim as a caption. Optimise for the send,
not the reply.

## Measured spec

```
canvas    1080x1920, 30fps, h264 + aac
footage   1080x1080 square band at y=420  (rows 420..1498)
caption   Poppins SemiBold, white, 37px, CENTRED,
          in the BLACK BAR ABOVE the band — ink rows 366..403, centre y=384
          soft dark shadow
pacing    4–6 cuts, ~2.5–3s each, 10–15s total
structure hard A/B turn — the caption SWITCHES at the midpoint
```

**The one big change from v1:** the caption moved out of the footage. In the old M1
format it sat *inside* the frame at y=987. Here it sits *above* the footage in the black
bar at y=384, and it's much smaller — 37px vs 62px. The canvas and crop geometry are
otherwise identical, so the square-band maths carried straight over.

Verified: my render lands band (420,1499) and caption ink (366,403) centre 384 — the
reference is (420,1498) and (366,403) centre 384.

Font is Poppins SemiBold (single-storey 'a', geometric round forms — the CapCut default).
Fetched from Google Fonts under the OFL and vendored to `pipeline/fonts/`.

## The two format variants

### A — @malekunscripted: hard A/B contrast
Caption switches at the midpoint. A-side is *other people* (students, graduations),
B-side is Malek's lifestyle.

Proven caption pairs, verbatim from their top posts:
- "Students make grades" → "We make money" *(1.16M plays)*
- "Students after 3 years:" → "Me and you after 3 years:" *(1.13M plays)*

### B — @vincent_empire4: POV / aspiration, and reaction stories
Two sub-types:
- **Aspiration montage** — one evolving caption over 5 fast luxury cuts.
  "Why you want money so badly" → "My Dream:" *(680k plays, 15.6% like rate)*
- **Reaction story** — longer (32s), constant top caption, plus *colored word-by-word
  karaoke captions burned inside the footage* (green/cyan/yellow).
  "Dad reaction on $350k Rolls Royce" *(607k plays)*

> Note on the karaoke captions: those need speech transcription with word-level timing.
> Not implemented yet — the top-bar caption is the core of the format and works without
> them. Flagging rather than silently dropping it.

## Footage this needs — and the Drive has it

The first pass only pulled B-Roll, which has no "students" side at all. These folders do:

| Folder | Files | Use |
|---|---|---|
| Cal State Northridge (Vlog 8) | 79 + 45 short-form | A-side: campus/students |
| September Vlog 1 (Downtown LA / High School) | 33 | A-side: school |
| Giveaway College June (Short Form) | 56 | A-side + giveaway pillar |
| February (Matcha) Vlog 7/Girls And Dad | 75 | Reaction stories |
| B Roll/Rolls Royce B-Roll & Photos | 42 | The $350k Rolls for dad-reaction |
| B Roll/Extra Penthouse_Urus B Roll | 24 | B-side flex |

## Housekeeping

`src/` had **5 corrupt files**, all Sony 4K C-files from `Lambo Urus B Roll` — truncated
downloads that ffprobe rejects. None were used in the v1 batch (all 10 decoded clean).
The scan that finds them:

```bash
for f in src/*.mp4 src/*.mov; do ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" >/dev/null 2>&1 || echo "CORRUPT: $f"; done
```
