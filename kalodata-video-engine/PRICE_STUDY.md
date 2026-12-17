# Price-mention study: does a winning video say the price, and how?

For one Kalodata product, download the top-N videos by GMV and find every moment a price is
**spoken** or **written on screen**, with timestamps. Then sort the videos into four buckets:

| bucket | meaning |
|---|---|
| `none` | no price anywhere |
| `audio_only` | price spoken, never written |
| `screen_only` | price written, never spoken |
| `both` | spoken and written (a burned-in caption of the spoken price counts as written, flagged `caption`) |

Studied so far: product `1729619861328990466` (unbranded "lulu dupe" high-waisted legging, US),
2025-12-13 to 2026-12-13, top 1,400 playable videos in two batches of 700. Results are in
`data/price_study_1729619861328990466/`.

## Run it

```
# 0. in a logged-in kalodata.com tab (Claude in Chrome -> javascript_tool), edit + run:
tools/kalo_list.js                      # -> Downloads/kalo_<product>_rows.json

# 1-11. everything else, resumable (9 = review sheets, 10-11 = verification). Raise the number to
# study more videos: finished ones are skipped (700 -> 1400 only worked on the new 700).
bash tools/price_study.sh ~/Downloads/kalo_<product>_rows.json C:/Users/keita/kalodata-media/p<product> 1400

# review the low-confidence on-screen numbers (report/review_sheets/*.jpg), write
# <media>/review.json, then re-run only the classifier:
bash tools/price_study.sh <rows> <media> 1400 classify

# settle what the verifier could not (report/verify/verification.xlsx > Disagreements) in
# <media>/verify_review.json or fix the label in review.json, then re-run only the check.
# Exit code 0 = every video passed every test.
bash tools/price_study.sh <rows> <media> 1400 verify

# browse the videos by category: <media>/by_category/<category>/<GMV rank, 4 digits>_<video id>.mp4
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
- shipping thresholds: "free shipping on orders over $45". Only an amount after over / above / spend /
  "más de" is one: "Under $12 + shipping" and "with the shipping, it's under $24" are prices
- **price talk with no number**: "a fraction of the price", "way more affordable", "look at the
  price rn", "5 of these for the price of one", "hundreds of dollars", "$$$", "muy buen precio".
  Many "no price" videos still sell on price this way.
- money that is not about the product: a reviewer vetoes it ("$10 back" at a restaurant in a vlog,
  80 cents of commission, the shelf tags in a grocery haul).
- a weight: "$135 libras" is how Whisper writes "135 pounds" in Spanish.

Also counted: `100 $` (sign after the number, which Whisper writes for Hindi/Nepali speech; low on
screen), "100 y pico de dólares" / "100 and something dollars" (= $100), Spanish number words
("treinta y cinco dólares", "nueve noventa y nueve dólares" = $9.99), "an extra Benjamin" (= $100),
OCR text with the space dropped (`Inder$12`, `$9.76$24.29`) or the zeros read as letters (`$1o0`), and
a caption wrapped onto two lines ("I don't know, 11 or 12" / "dollars,"). "Cents on the dollar" is an idiom,
not $0.04. Two prefix-related amounts on screen ("$10" vs "$100")
are only treated as a misread of each other when they never appear in the same frame.

Every amount is typed: `own` (under $60, the dupe's price), `comparison` ($60+, the name-brand
price, e.g. "stop buying the $100 ones"), `discount` ("$10 off").

Confidence: a currency marker or an x.99 decimal = **high**, counts automatically. These are
**low** and count only after review:
- OCR `S25` (a misread `$`), and "under S1o" / "Sio" (a decorative-font `$10`)
- a bare number on screen next to price words: OCR reads a struck-through "$79 $99" as "579 609"
- a spoken `$1`-`$4` with no cents (Whisper's rendering of "a dollar")
- a number after a price word with no currency ("they were only 20", "go as low as 12",
  "están por menos de 10")

Review decisions go in `<media>/review.json`, keyed `<video id>|<audio|screen>|$<amount as read>`:
`"yes"`, `"yes:79"` (real price, amount corrected), or `"no"`. `"no"` and `"yes:79"` also overrule a
high hit (a price in song lyrics; "twenty / three dollars" split over two caption frames, read as $3).
`"<id>|screen|*": "no"` vetoes every on-screen amount in one video (a shopping vlog's shelf tags).
Prices no pass read go in the `"_add"` list with their time and the evidence.

## Results: lulu-dupe legging `1729619861328990466`, top 1,400 videos, full year

Kalodata's full-year list (pulled 2026-12-16) has 3,925 videos by id. The first 1,650 were tried: 1,561 are
playable and 89 could not be downloaded (in the first run those were removed videos and photo posts; the
biggest, Kalodata rank 71, made $3.2k). The top 1,400 playable videos made $1,693,425 of the list's $1,723,098; the last of them made $15.
"Rank" below is the position among the 1,400 playable videos.

| tier | none | audio only | screen only | both |
|---|---|---|---|---|
| top 100 (videos) | 68 | 19 | 9 | 4 |
| top 100 (% of GMV) | 39.2% | 21.0% | 24.7% | 15.1% |
| top 400 (videos) | 290 | 53 | 43 | 14 |
| top 400 (% of GMV) | 41.2% | 20.3% | 23.9% | 14.5% |
| top 700 (videos) | 527 | 90 | 58 | 25 |
| top 700 (% of GMV) | 41.5% | 20.3% | 23.8% | 14.4% |
| all 1,400 (videos) | 1,111 | 165 | 83 | 41 |
| all 1,400 (% of GMV) | 41.9% | 20.2% | 23.6% | 14.3% |

GMV is concentrated, so the tiers hide the head. By rank band:

| ranks | % of all GMV | state a price |
|---|---|---|
| 1-10 | 52.1% | 7 of 10 |
| 11-25 | 18.2% | 6 of 15 |
| 26-50 | 13.2% | 10 of 25 |
| 51-100 | 9.2% | 9 of 50 |
| 101-400 | 5.5% | 78 of 300 |
| 401-700 | 0.8% | 63 of 300 |
| 701-1400 | 0.9% | 116 of 700 |

- Two videos carry the priced GMV: rank 1 ($249k, 8.9 s, on-screen "$100" from frame 0, nothing
  spoken) is 62% of "screen only", and rank 2 ($217k) is 89% of "both". Read those two buckets' GMV shares
  as two videos, not as a pattern.
- **No sign that stating a price earns more per view.** GMV per 1,000 views is $19.70 for "none" and
  $20.07-$21.66 for the other three; the median video is $22.63 against $21.20-$22.94. What differs is
  views: in the top 100 the median priced video had 472k, the median "none" video 273k. That is a
  correlation in videos that already sold, not a test.
- When a price appears it is early: 15 of the 32 priced top-100 videos show or say it in the first 3 s,
  and 140 of all 289.
- Top-100 priced videos: 17 state only the dupe's price (most often $20, then $10), 8 only the
  name-brand price (mostly "$100"), 7 both. Across all 289: 174 / 73 / 42, with $10, $15 and $20 the
  usual dupe prices.
- 18 of the 41 "both" videos are a burned-in caption of the spoken price, not a separate on-screen price.
- 446 of the 1,111 "no price" videos still sell on price without a number (30 of the 68 in the top 100):
  "1/5 the price", "10 of these for the price of 1 lulu", "look for less", "muy buen precio".

**Correction to the first report (2026-12-14, 700 videos).** It was labelled a full year but covered about the
last 180 days: Kalodata had silently shortened the range. Its ranks and GMV figures are replaced by the ones
above. All 700 of its videos are in the 1,400, and one label changed (now rank 216, "audio only" -> "both").
Ranks moved, so match videos between the two reports by **video id**. `batch` in the data says which run a
video came in with: 556 / 77 / 47 / 20 for the first 700, 555 / 88 / 36 / 21 for the next 700.

## Verification: every one of the 1,400 labels re-checked

`price_verify.py` re-tests every video against evidence the labels were not built from, and
exits non-zero unless every video passes all nine tests. Output: `verify/verification.xlsx` (Summary =
test x bucket, Per video, Disagreements with the verdict and reason for each).

Second opinions, all local on the GPU:
- **ASR-B**: a second, larger speech model (faster-whisper `large-v3-turbo`), with no VAD so music
  beds cannot hide speech.
- **OCR-B**: a second on-screen read sampled half a second off the first (t = 0.5, 1.5, 2.5 s ...),
  every frame read even when it looks unchanged. With the first pass and the dense windows, the
  longest stretch of any video left unread is 0.55 s.
- **OCR-C** (`price_ocr_check.py`): about ten frames of every video with no on-screen price, read by
  Windows' built-in OCR. OCR-A and OCR-B are the same engine, so they share its blind spots. RapidOCR's
  low-confidence lines, normally thrown away, are checked here too.
- **English translation** (`price_asr.py --translate-from`): the rules know English and Spanish, so
  speech heard as any other language is translated by `large-v3` and checked again.
- **Broad net**: any currency word, `$` or "dólares" near a digit that the rules did not turn into
  a price, plus bare amounts after a price verb ("paid 30", "as low as 12").
- **ASR-C tiebreak**: `large-v3`, beam 5, on the moment the first two disagree about.
- Anything still disputed is settled by a person looking at the frames or reading the transcripts,
  recorded with its reason in `verify_review.json`.

| test | passes when |
|---|---|
| T1 media | the file decodes, has a picture, and its length matches the Kalodata list (±1 s) |
| T2 speech coverage | both transcripts exist and span the whole audio track; other languages also have a translation |
| T3 screen coverage | on-screen text is read at least every 0.6 s, start to end |
| T4 label | the bucket follows from the counted mentions, and nothing awaits review |
| T5 spoken confirmed | every counted spoken price is heard again, same amount within ±4 s, by ASR-B (or ASR-C) |
| T6 no missed speech | for videos with no spoken price: ASR-B, the translation and the broad net hear no price either |
| T7 screen confirmed | every counted on-screen price is read in 2+ frames or by OCR-B within ±1.5 s |
| T8 no missed screen | for videos with no on-screen price: OCR-B, OCR-C and the broad net find none either |
| T9 timestamps | every mention lies inside the video, and the first price is the earliest |

Result: **1,400 of 1,400 pass every test** (none 1,111, audio only 165, screen only 83, both 41).
- All 301 spoken mentions were heard by both models. In 7, ASR-B wrote the number without a currency word
  ("these are 12 right now"), which is counted as agreement on the amount.
- 190 of 191 on-screen mentions were read twice. The last, a TikTok Shop card's "Pay $0.01 with coupons"
  (rank 72), was confirmed by eye.
- **Labels the checks corrected.** First run, three "none" -> "audio only": "están por menos de 10", "I've
  seen these leggings go as low as 12", "an extra Benjamin". This run, six (full-year ranks):

| rank | was | now | what was missed |
|---|---|---|---|
| 322 | none | screen only | "Under $12 + shipping", ignored as a shipping threshold |
| 986 | none | audio only | "ten dollars", which ASR-A wrote as "and dollars" |
| 1134 | none | screen only | "LESS THAN $10" between two rows of tree emoji |
| 1201 | none | screen only | "UNDER $10" in a decorative font, read as "S$1o" |
| 216 | audio only | both | "11 or 12 / dollars" wrapped onto two caption lines |
| 1260 | audio only | both | "30 / OR / 40 / DOLLARS", one word per 0.3 s |

- 27 disagreements were false alarms, each looked at and recorded in `verify_review.json`: heights and weights
  on size stickers ("5'4", 145 lbs), T-shirt prints, mirror-reversed wall signs, "$$$", a "14 DAY" caption.
- OCR-C read 1,279 videos and flagged 12; none showed a price.

What it cannot catch: a price that no model hears or reads. Two speech models, two staggered on-screen reads
and a third reader of a different make leave little room, not none. OCR-C looks at about ten frames per video, so
a price that both RapidOCR passes miss *and* that flashes between those frames would still get through.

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
- **Kalodata can silently shorten the date range.** On 2026-12-14 a 365-day request returned about
  180 days; two days later the same request returned the full year. `kalo_list.js` now compares the
  range asked for with its own last 180 days, and reports `clipped` when every video earned the same in both.
- **One sort order cannot list every video.** Pages repeat over ties, so `kalo_list.js` pulls several
  sorts and merges them by id.
- **Two passes of one OCR engine are one opinion.** "$10" between two rows of tree emoji came back as
  gibberish, under the confidence cut-off, on every frame of both passes. Windows' OCR read it.
- **One-word flash captions split the price.** "30 / OR / 40 / DOLLARS" at 0.3 s a word never puts the
  number and the currency on one frame. When a price is spoken over running captions, look at the
  frames of that moment.
- **Whisper can emit control characters**, and openpyxl refuses the whole workbook for one of them.
- **Any amount near "shipping" used to be ignored**, which hid "Under $12 + shipping".
- **GMV falls off a cliff.** For this product rank 50 made $6,490, rank 100 $1,340, rank 400 $76, rank 1,400
  $15 (one sale). The second 700 videos added 0.9% of the GMV. So the report splits every number by tier and
  weights by GMV, not just by video count.
