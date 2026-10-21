# Higgsfield pull — 13–14 and 20–21 October 2026

Everything Higgsfield rendered across both windows, in one place. Open
[`index.html`](index.html) in a browser to watch them; `manifest.json` carries the
metadata for every job including the ones that produced no file.

## What came back

| | 13–14 Oct | 20–21 Oct | Total |
|---|---|---|---|
| Jobs | 25 | 25 | 50 |
| Video downloaded | 25 | 18 | 43 (291.3 MB) |
| Blocked by the content filter | 0 | 7 | 7 |
| Production finals | 0 | 4 | 4 |

Two distinct sessions. **Nothing was rendered on 15–19 October**, and **no video job
exists on 20 October** — that set all falls on the 21st between 00:59 and 03:52.

## The four finals

All four come from the 21st. Resolved by matching job ids against the production
ledgers, not guessed from duration.

| Job | Production | What it is |
|---|---|---|
| `2414c18c` | `leggings-research/siim-land-2026-10-20/final20` | 20s source-faithful talking UGC, shipped as `celeste-superfoods-style-20s.mp4`. Ledger state: `rendered_for_user_review` |
| `b06d17e7` | `celeste-ad-workflow/productions/2026-10-21-selfie-story` | 30s native 1080p selfie story, the main render |
| `cdb83a65` | `celeste-ad-workflow/productions/2026-10-21-selfie-story` | 4s phone-placement bridge that replaced the defective table transition |
| `d33a2aff` | `celeste-ad-workflow/productions/2026-10-21-leggings-reveal` | Revision 2 narration render; still at `narration_revision_pending_voice_selection` |

## Everything else

No tracked production references any other job in either window, so nothing else is
marked final. The gallery groups them by the concept inferred from each prompt:

**20–21 Oct** — face-reference tests (7), full-length 30s single-shot attempts (6),
a four-part `C01 "Comment Reply"` set (SEGMENT 1–3 of a 36s cut, with segment 1
rendered twice), the siim-land 15s draft batch, and single talking-presenter,
frame-join and direct-response spots.

**13–14 Oct** — home-look outfit changes (9), multi-look wardrobe runs (5), model
turnarounds (4), pilates looks (2), product-only garment films (2), ivory-box
unboxings (2) and one model-plus-legging. Pure concept exploration; all 25 completed.

The `C01` segments are worth noting — they are three consecutive 12s pieces of one
36-second ad, not three alternatives.

## Coverage

`higgsfield generate list` caps a page at 100 jobs and has no offset flag. That single
page is strictly descending and reaches back to 2026-01-12, so it covers both windows
in full — nothing is paginated out. `marketing-studio` manages avatars, products and
hooks rather than renders, so it holds no additional video.

## Reproducing

```bash
higgsfield generate list --video --size 100 --json > video_jobs.json
python -I pull_videos.py      # downloads + writes manifest.json
python -I build_gallery.py    # writes index.html from the manifest
```

To widen the window, add a date to `WINDOW` in `pull_videos.py` and re-run — files
already on disk are kept, not re-fetched.

`videos/` is gitignored, matching the convention in the other production folders — the
renders live on disk and on the Higgsfield CDN, and the manifest records a sha256 for
each one.
