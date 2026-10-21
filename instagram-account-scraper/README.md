# instagram-account-scraper

Pulls a whole public Instagram account — post index, metadata, video files — and
turns the videos into something readable: contact sheets plus transcripts.

Built 2026-10-21 against `@thebranding.ai` (338K followers, 331 posts).

## Why it is split the way it is

Instagram's anonymous surface was probed end to end before any of this was
written. From this machine:

| Route | Result |
|---|---|
| `api/v1/users/web_profile_info/` | `429`, warmed-up cookie jar included |
| `graphql/query` (3 known query hashes) | `401 require_login` |
| profile / embed page via plain curl | HTTP 200 + a ~589 KB **JS login shell** |
| profile / embed page via curl **with a full Chrome header set** | real HTML |
| `yt-dlp --cookies-from-browser` (chrome/edge/opera/firefox/brave) | all fail — Chrome app-bound encryption, Edge DPAPI |
| mirrors (imginn, picuki, instanavigation, iganony, rsshub) | 403 / timeout / empty |

So the split is forced, not stylistic:

* **Listing needs a logged-in session.** Only `harvest_reels.js` touches it, and
  it runs in the user's own Chrome. It returns shortcodes and the view-count
  text painted on each tile — deliberately no media URLs, since signed CDN URLs
  are exactly what the browser DLP layer strips out of tool output.
* **Everything else is anonymous and local.** `/p/<shortcode>/embed/captioned/`
  hands over the full post JSON to a request carrying the right headers, and the
  signed CDN URL in it needs no cookies, so curl pulls the `.mp4` directly.

The header set is load-bearing. Drop `Accept`, `sec-ch-ua` or the `Sec-Fetch-*`
headers and Instagram answers **200 OK with the login shell** instead of the
post — which is why `ig_scrape.py` validates fetches on content
(`EmbeddedMediaImage` present), never on status code.

## Usage

```bash
# 1. discovery (once per account, needs the logged-in session)
#    run harvest_reels.js on instagram.com/<account>/reels/
#    save the result as data/<account>/shortcodes.json

# 2. metadata -> files -> media facts
python ig_scrape.py extract  --account thebranding.ai --limit 100
python ig_scrape.py download --account thebranding.ai --limit 100
python ig_scrape.py probe    --account thebranding.ai

# 3. make the videos readable
python ig_analyze.py frames     --account thebranding.ai
python ig_analyze.py audio      --account thebranding.ai
python ig_analyze.py transcribe --account thebranding.ai --model small
python ig_analyze.py bundle     --account thebranding.ai
```

Every step is idempotent — cached embeds and verified `.mp4` files are skipped
unless `--force` is passed, so an interrupted run resumes for free.

## Layout

The directory is the handle with dots turned into underscores
(`thebranding.ai` → `thebranding_ai`). That is not cosmetic: the repo's
`.gitignore` denies `**/*.ai` for Illustrator files, so a handle ending in `.ai`
makes the whole data directory match and the dataset silently stops being tracked.
Slugging the directory is the fix; weakening the deny block is not.

```
data/<account-slug>/
  shortcodes.json       post index, newest first, with grid view counts
  raw_embed/<sc>.html   cached embed pages (the scrape's source of truth)
  posts.json            parsed metadata + ffprobe media facts
  videos/NNN_<sc>.mp4   NNN = position in the grid, newest first
  frames/<sc>/f01..f09  stills: hook frame, then evenly spaced
  sheets/NNN_<sc>.jpg   3x3 contact sheet per video
  audio/<sc>.wav        16 kHz mono
  transcripts/<sc>.json WhisperX output
  analysis_input.json   one merged record per video
```

## What the data can and cannot tell you

* **View counts are real** — harvested off the reels grid.
* **Like counts are not available.** Embeds zero the field out, so the parser
  writes `null` rather than recording a fake `0`. Comment counts survive.
* **No absolute post dates.** Embeds drop `taken_at_timestamp`; only a relative
  age ("2w") and the grid order are available anonymously.
* Transcripts are ASR output on hard-cut edits with music beds — treat spelling
  of brand names as approximate.

Transcription uses the WhisperX GPU venv at `C:\Users\keita\.venvs\video-edit`
(see the video-edit-toolkit notes). `--batch_size 4` keeps it inside the 4 GB
GTX 1650; raise it on a bigger card.

## Scope

Public posts of a public account, read the same way a logged-out visitor's
browser reads them, at a deliberately slow request rate. No login automation, no
credential handling, no private data.
