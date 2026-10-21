# Higgsfield pull — 20/21 October 2026

Everything Higgsfield rendered in the requested window, in one place.
Open [`index.html`](index.html) in a browser to watch them; `manifest.json` carries the
metadata for every job including the ones that produced no file.

## What came back

| | |
|---|---|
| Jobs in window | 25 |
| Completed, video downloaded | 18 (150.7 MB) |
| Production finals | 4 |
| Blocked by the content filter (`nsfw`) | 7 |
| Failed | 0 |

**There are no Higgsfield videos from 20 October.** Every job in the window was
submitted on 21 October between 00:59 and 03:52 local — one overnight session. The
previous video job before that night was 14 October.

## The four finals

| Job | Production | What it is |
|---|---|---|
| `2414c18c` | `leggings-research/siim-land-2026-10-20/final20` | 20s source-faithful talking UGC, shipped as `celeste-superfoods-style-20s.mp4`. Ledger state: `rendered_for_user_review` |
| `b06d17e7` | `celeste-ad-workflow/productions/2026-10-21-selfie-story` | 30s native 1080p selfie story, the main render |
| `cdb83a65` | `celeste-ad-workflow/productions/2026-10-21-selfie-story` | 4s phone-placement bridge that replaced the defective table transition |
| `d33a2aff` | `celeste-ad-workflow/productions/2026-10-21-leggings-reveal` | Revision 2 narration render; the project is still at `narration_revision_pending_voice_selection` |

The other 14 downloads are the 15s `siim-land` draft batch and eleven renders that no
tracked production references — kept because they are finished video from the window.

## Coverage

`higgsfield generate list` caps a page at 100 jobs and has no offset flag. That single
page is strictly descending and reaches back to 2026-01-12, so it covers this window in
full — nothing is paginated out. `marketing-studio` manages avatars, products and hooks
rather than renders, so it holds no additional video.

## Reproducing

```bash
higgsfield generate list --video --size 100 --json > video_jobs.json
python -I pull_videos.py      # downloads + writes manifest.json
python -I build_gallery.py    # writes index.html from the manifest
```

`videos/` is gitignored, matching the convention in the other production folders — the
renders live on disk and on the Higgsfield CDN, and the manifest records a sha256 for
each one.
