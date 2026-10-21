# Instagram account video study

Downloads the first 100 videos in the observed Reels grid for `thebranding.ai`,
retaining URLs, public captions, visible view counts, file hashes and media facts.
Produces local machine transcripts, sampled visual contact sheets and a browsable
HTML library. Editorial notes are separate from machine output.

## Run

Requires Python, FFmpeg/ffprobe, and the packages in `requirements.txt`. A local
`.deps` folder is supported for packages installed with `pip --target .deps`.

```powershell
python study.py import --input inventory-100.json
python study.py download
python study.py evidence --model small
python study.py report
python prepare_visuals.py
python export_library.py
python verify_archive.py
python backup_text.py
python -m unittest discover -s . -p 'test_*.py'
```

Downloads resume by video ID. The script validates media with ffprobe and SHA-256.
It stops after three consecutive download failures, preserving all progress.
Run `evidence --watch` in another terminal to process each downloaded file as it
arrives. Evidence receipts are separate files, so they do not overwrite download
progress. Ctrl+C stops the watcher; completed receipts are retained.

`data/thebranding.ai/library.html` is the searchable finished study. Open it directly
in a browser; it works offline with the adjacent media folders. `index.html` is the
basic pipeline report. `ANALYSIS.md` synthesizes the account strategy, and
`VIDEO-NOTES.md` / `catalog.csv` contain all 100 individual reviews.
Videos, image evidence, dependency packages and private sessions stay off Git.
Source, URL inventory, captions, transcripts, research notes and receipts can be
backed up. Source captions are retained locally as research evidence, not reused
as original copy.

## Acquisition and access

The checked-in inventory is a snapshot collected directly from the signed-in
Instagram Reels grid on October 20, 2026 (America/New_York). It is the first 100
unique Reels in displayed order, not the top 100 by views. The account displayed
331 total posts; this scope does not claim to analyze every carousel or Story.
Displayed counts are rounded and change over time. Pins may affect grid order.

For a future refresh, `python study.py discover --account HANDLE` uses Instaloader
Reels pagination. Instagram may require an existing authenticated session:

```powershell
python study.py discover --account HANDLE --login YOUR_USERNAME --session PATH_TO_EXISTING_SESSION
```

Alternatively import an observed URL inventory (JSON list with `url`, optional
`views`; or one URL per text line). Do not bypass a login/challenge or repeatedly
retry a rate limit. An optional `--cookies` argument accepts a user-supplied
Netscape cookie file for downloading. Keep it outside Git or in `.private/`.
Never paste passwords, session cookies or API keys into reports.

The yt-dlp profile extractor was marked broken by the installed version; it is
used here only for individual video URLs. Instaloader discovery and downloaded
metadata can also change when Instagram changes its interfaces.

## Analysis quality

Audio uses local faster-whisper, default `small`, CPU/int8. Cached models are used
by default; `--allow-model-download` explicitly permits a model download.
Whisper can mishear speech and hallucinate lyrics. An empty transcript does not
mean a reel has no teaching: the lesson may be on-screen text or visual examples.

Frames are sampled every 2 seconds through the full duration and paginated into
contact sheets. This is sampling, not proof that every frame has been inspected.
Use the original video for quick cuts, small text, audio uncertainty and timing.
Each editorial record in `reviews/ID.json` should identify the main lesson, hook,
visual sequence, CTA, evidence consulted, caveats and reuse principles.
Only an actual editorial record with `reviewed: true` counts as reviewed.

The completed study has 100 downloaded videos, 100 transcripts and 100 editorial
reviews: 74.6 minutes / 462.6 MB. Reviews use full machine transcripts and eight
sampled frames per video, with additional dense sheets where recorded. Future
scrapes generate evidence; they do not automatically write semantic reviews.
The user or an analyst must review new clips and add their editorial records.

The successful run used local Whisper `small` and `base.en`; model names are
recorded per transcript. Optional GPU acceleration uses `--device cuda` and
compatible NVIDIA runtime libraries. `repair_transcripts.py 25 45 62`
uses shorter chunks to recover ASR gaps, retaining the old transcripts.
The exact CTA keyword in #97 remains uncertain. Extracted like counts were
suspect and excluded from performance analysis. Displayed views are rounded,
not unique people or evidence that a hook caused the outcome.

The root workspace ignores `*.ai`, which also matches the working account folder.
`backup_text.py` copies only the selected research text into
`research/thebranding-ai/` for Git backup; it does not move media or weaken that
ignore rule. After cloning, run `python backup_text.py --restore` to restore
working metadata and reports, then `python study.py download` to retrieve videos.
Visual evidence can be rebuilt with `python study.py evidence`; missing images
are regenerated even when a text-only restore includes evidence receipts.
Regenerate eight-frame overviews with `python prepare_visuals.py`.

References: [yt-dlp](https://github.com/yt-dlp/yt-dlp),
[Instaloader usage](https://instaloader.github.io/basic-usage.html).
