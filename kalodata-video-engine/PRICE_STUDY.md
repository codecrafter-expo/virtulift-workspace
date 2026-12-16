# Price-mention study: does a winning video say the price, and how?

For one Kalodata product, download the top-N videos by GMV and find every moment a price is
**spoken** or **written on screen**, with timestamps. Then sort the videos into four buckets:

| bucket | meaning |
|---|---|
| `none` | no price anywhere |
| `audio_only` | price spoken, never written |
| `screen_only` | price written, never spoken |
| `both` | spoken and written (a burned-in caption of the spoken price counts as written, flagged `caption`) |

First run: product `1729619861328990466` (unbranded "lulu dupe" high-waisted legging, US),
2025-12-13 to 2026-12-13, top 700 playable videos. Results are in `data/price_study_1729619861328990466/`.

## Run it

```
# 0. in a logged-in kalodata.com tab (Claude in Chrome -> javascript_tool), edit + run:
tools/kalo_list.js                      # -> Downloads/kalo_<product>_rows.json

# 1-11. everything else, resumable (9 = review sheets, 10-11 = verification):
bash tools/price_study.sh ~/Downloads/kalo_<product>_rows.json C:/Users/keita/kalodata-media/p<product> 700

# review the low-confidence on-screen numbers (report/review_sheets/*.jpg), write
# <media>/review.json, then re-run only the classifier:
bash tools/price_study.sh <rows> <media> 700 classify

# settle what the verifier could not (report/verify/verification.xlsx > Disagreements) in
# <media>/verify_review.json or fix the label in review.json, then re-run only the check.
# Exit code 0 = every video passed every test.
bash tools/price_study.sh <rows> <media> 700 verify

# browse the videos by category: <media>/by_category/<category>/<GMV rank>_<video id>.mp4
# (hard links to <media>/videos, no extra disk space; re-run after labels change)
python tools/price_folders.py --media <media>
```

Media stays **outside OneDrive and outside the repo** (several GB of other creators' videos;
reference use only, see `PRODUCT_PULL.md` > Provenance).

## What counts as a price

A **money amount**: `$25`, `25 dollars`, `twenty bucks`, `10 dollas`, `$19.99`, `19.99`,
`nineteen ninety-nine`. `price_rules.py` holds the rules and a self-test (`python price_rules.py`).

Not counted (each is reported in its own column instead):
- percentages: `70% off`, `100% recommend`
- shipping thresholds: "free shipping on orders over $45" (a screenshot of a store page)
- **price talk with no number**: "a fraction of the price", "way more affordable", "look at the
  price rn", "5 of these for the price of one", "hundreds of dollars", "$$$", "muy buen precio".
  Many "no price" videos still sell on price this way.
- money that is not about the product: a reviewer vetoes it ("$10 back" at a restaurant in a vlog).

Also counted: `100 $` (sign after the number, which Whisper writes for Hindi/Nepali speech; low on
screen), "100 y pico de dólares" / "100 and something dollars" (= $100), Spanish number words
("treinta y cinco dólares", "nueve noventa y nueve dólares" = $9.99), "an extra Benjamin" (= $100),
and OCR text with the space dropped (`Inder$12`, `$9.76$24.29`). "Cents on the dollar" is an idiom,
not $0.04. Two prefix-related amounts on screen ("$10" vs "$100")
are only treated as a misread of each other when they never appear in the same frame.

Every amount is typed: `own` (under $60, the dupe's price), `comparison` ($60+, the name-brand
price, e.g. "stop buying the $100 ones"), `discount` ("$10 off").

Confidence: a currency marker or an x.99 decimal = **high**, counts automatically. These are
**low** and count only after review:
- OCR `S25` (a misread `$`)
- a bare number on screen next to price words: OCR reads a struck-through "$79 $99" as "579 609"
- a spoken `$1`-`$4` with no cents (Whisper's rendering of "a dollar")
- a number after a price word with no currency ("they were only 20", "go as low as 12",
  "están por menos de 10")

Review decisions go in `<media>/review.json`, keyed `<video id>|<audio|screen>|$<amount as read>`:
`"yes"`, `"yes:79"` (real price, amount corrected), or `"no"`. A `"no"` also vetoes a high hit
(a price in song lyrics, say).

## Results: first run (lulu-dupe legging `1729619861328990466`, 700 videos)

Kalodata listed 2,136 videos. 1,215 unique by id, 1,166 downloaded (250 from Kalodata's CDN, 916
from TikTok; 34 removed from TikTok, 15 photo posts). The top 700 playable videos span Kalodata
ranks 1-727 and $873,132 of GMV. "Rank" below is the position among the 700 playable videos.

| tier | none | audio only | screen only | both |
|---|---|---|---|---|
| top 100 (videos) | 72 | 11 | 11 | 6 |
| top 100 (% of GMV) | 40.2% | 20.5% | 32.2% | 7.1% |
| top 400 (videos) | 312 | 39 | 37 | 12 |
| top 400 (% of GMV) | 41.7% | 20.0% | 31.4% | 6.9% |
| all 700 (videos) | 556 | 78 | 47 | 19 |
| all 700 (% of GMV) | 42.0% | 19.9% | 31.2% | 6.8% |

GMV is concentrated, so the tiers hide the head. By rank band:

| ranks | % of all GMV | state a price |
|---|---|---|
| 1-10 | 54.8% | 8 of 10 |
| 11-25 | 19.8% | 4 of 15 |
| 26-50 | 13.7% | 4 of 25 |
| 51-100 | 6.9% | 12 of 50 |
| 101-400 | 3.9% | 60 of 300 |
| 401-700 | 0.9% | 56 of 300 |

- Rank 1 ($146k, 17% of all GMV, 8.9 s long) is on-screen "$100" from frame 0, with nothing spoken.
- When a price appears it is early: 19 of the 28 priced top-100 videos show or say it in the
  first 3 s.
- Top-100 priced videos: 12 state only the dupe's price (most often $10, then $12 and $20),
  11 only the name-brand price (mostly "$100", sometimes "$98"), 5 both.
- 6 of the 19 "both" videos are a burned-in caption of the spoken price, not a separate on-screen
  price.
- 259 of the 556 "no price" videos still sell on price without a number (42 of the 72 in the top
  100): "1/5 the price", "10 of these for the price of 1 lulu", "look for less", "muy buen precio".
- Checks on the first pass: every confident hit was read by eye or as text (none false except two
  off-topic vlog amounts); the "none" videos were swept for any `$` / dollar / bucks / dólares
  text, and the opening frame of all 72 top-100 "none" videos was looked at. 57 low-confidence hits
  are settled in `review.json`. The independent re-check below then found 3 more spoken prices.

## Verification: every one of the 700 labels re-checked

`price_verify.py` re-tests every video against evidence the labels were not built from, and
exits non-zero unless all 700 pass all nine tests. Output: `verify/verification.xlsx` (Summary =
test x bucket, Per video, Disagreements with the verdict and reason for each).

Second opinions, all local on the GPU:
- **ASR-B**: a second, larger speech model (faster-whisper `large-v3-turbo`), with no VAD so music
  beds cannot hide speech.
- **OCR-B**: a second on-screen read sampled half a second off the first (t = 0.5, 1.5, 2.5 s ...),
  every frame read even when it looks unchanged. With the first pass and the dense windows, the
  longest stretch of any video left unread is 0.55 s.
- **Broad net**: any currency word, `$` or "dólares" near a digit that the rules did not turn into
  a price, plus bare amounts after a price verb ("paid 30", "as low as 12").
- **ASR-C tiebreak**: `large-v3`, beam 5, on the moment the first two disagree about.
- Anything still disputed is settled by a person looking at the frames or reading the transcripts,
  recorded with its reason in `verify_review.json`.

| test | passes when |
|---|---|
| T1 media | the file decodes, has a picture, and its length matches the Kalodata list (±1 s) |
| T2 speech coverage | both transcripts exist and span the whole audio track |
| T3 screen coverage | on-screen text is read at least every 0.6 s, start to end |
| T4 label | the bucket follows from the counted mentions, and nothing awaits review |
| T5 spoken confirmed | every counted spoken price is heard again, same amount within ±4 s, by ASR-B (or ASR-C) |
| T6 no missed speech | for videos with no spoken price: ASR-B and the broad net hear no price either |
| T7 screen confirmed | every counted on-screen price is read in 2+ frames or by OCR-B within ±1.5 s |
| T8 no missed screen | for videos with no on-screen price: OCR-B and the broad net find none either |
| T9 timestamps | every mention lies inside the video, and the first price is the earliest |

Result: **700 of 700 pass every test** (none 556, audio only 78, screen only 47, both 19).
- All 140 spoken mentions were heard by both models. In 3, ASR-B wrote the number without a
  currency word ("these are 12 right now"), which is counted as agreement on the amount.
- 122 of 123 on-screen mentions were read twice. The last, a TikTok Shop card's "Pay $0.01 with
  coupons" (rank 47), was confirmed by eye.
- **Three labels were wrong and are fixed**, all "none" -> "audio only": rank 243 ("están por
  menos de 10", 20.6 s), rank 464 ("I've seen these leggings go as low as 12", 6.8 s), and rank 603
  ("an extra Benjamin", 40.8 s). Each was a phrasing the rules did not know; each is now a rule
  with a self-test.
- The other disagreements were false alarms, each looked at and recorded: words and numbers in
  the scene, not captions (a mirror-reversed wall sign twice, a door knob, a T-shirt print, a cup
  and dumbbells), a song lyric ("only one thing that I need you to know"), and idioms ("four cents on
  the dollar").

What it cannot catch: a price that no model hears or reads. Two independent speech models and two
staggered on-screen reads make that unlikely, not impossible; the first-pass sweeps above add a
third look at the "none" videos.

## How each side is measured

**Speech**: faster-whisper `medium`, greedy, word timestamps, GPU (`price_asr.py`). No
`initial_prompt`: biasing Whisper toward prices would make it invent the thing being measured.
Silero VAD returns zero segments on music-over-voice clips, so an empty result on non-silent audio
re-runs without VAD.

**Screen**: RapidOCR / PP-OCRv4 on the GPU (`price_ocr.py`). Every text box of every sampled
frame is stored, so the rules can change without re-OCRing.
- `scan`: 1 frame/s over every video: anything up for a second or more is seen.
- `dense`: 4 frames/s inside windows around every screen hit (exact on/off times) and every
  spoken amount (word-by-word captions flash for well under a second).

## Traps (each one cost time on the first run)

- **This PyAV build cannot decode for faster-whisper** (`metadata_errors` TypeError): decode with
  ffmpeg to 16 kHz float32 and pass the array.
- **ctranslate2 cannot find `cublas64_12.dll`** unless torch's `lib` dir is added with
  `os.add_dll_directory` before importing.
- **onnxruntime-gpu from PyPI is now CUDA 13** and will not load torch's CUDA 12 DLLs. The OCR
  venv (`~/.venvs/ocr-gpu`) pins `onnxruntime-gpu==1.22.0` and uninstalls the CPU `onnxruntime`
  that `rapidocr_onnxruntime` drags in (both own the same module).
- **RapidOCR's default detector upscales** every frame so its short side is 736 px
  (`limit_type: min`). Use `det_limit_type="max"`.
- **RapidOCR hard-codes `cudnn_conv_algo_search=EXHAUSTIVE`**, which re-benchmarks every
  convolution for every new crop shape. `price_ocr.py` patches it to `HEURISTIC`.
- **"Could not locate nvrtc64_120_0.dll" is harmless; do not "fix" it.** Putting torch's lib dir
  on `PATH` makes ORT find NVRTC and JIT-compile kernels, which made OCR many times slower.
- **CPU OCR is hopeless on this laptop while Chrome holds ~11 GB**: Windows memory compression
  starved every process (~1 s per frame at any size or thread count). The GPU route was ~2.5 frames/s
  while sharing the card with Whisper.
- **Kalodata pagination is unstable over GMV ties.** Past rank ~570 every video made one sale at the
  same price, and 85 of 1,300 rows were repeats. Dedupe by id and keep the first rank.
- **`large-v3-turbo` drops currency words** that `medium` keeps ("these are 12 right now" for
  "$12"). A second-opinion check that wants the same *price* from both models raises false alarms;
  compare the *amount* at the same moment instead.
- **Mirror selfies put reversed text on screen.** OCR reads a mirrored wall sign as numbers
  ("ORT2 100 HTR03"). Bare numbers on screen stay low confidence for this reason.
- **A second OCR worker does not help when the CPU is pegged.** The GPU sat at 16% while frame
  decoding held the CPU at 100%; `price_ocr.py --shard k/n` exists for a machine with spare cores.
- **GMV falls off a cliff.** For this product rank 100 made $568, rank 300 made $56, rank 700 made
  $19. A "top 700" is mostly near-zero videos, so the report splits every number into the top 100,
  top 400 and all 700, and weights by GMV, not just by video count.
