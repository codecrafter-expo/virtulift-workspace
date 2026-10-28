# TikTok links for the watermarked videos

Twelve of the 44 batch-2 sources carry the floating TikTok wordmark and @handle.
Two are already downloaded clean; **ten are still needed**.

## Where to put them

```
C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\videos_nw
```

Save each file under the **exact** name in the table — the pipeline looks them
up by video id, not by title.

## The one rule that matters

**The frame count must match.** Every cut, caption mask and paint track is keyed
to the current file's frame numbering. A download that differs in frame count,
fps or resolution will silently paint the *wrong* frames while the render still
reports success — the failure is invisible unless someone looks at the result.

Both clean downloads so far came back frame-identical at 576×1024, so this
normally works. `reapply.py` checks it anyway and refuses to swap a file that
does not match, so a bad download cannot quietly corrupt a render.

## The ten still needed

| rank | save as | frames | size | link |
|---|---|---|---|---|
| #29 | `7500400789542849838.mp4` | 1286 | 576×1024 | https://www.tiktok.com/@newlifegained/video/7500400789542849838 |
| #34 | `7575659858871979295.mp4` | 870 | 576×1024 | https://www.tiktok.com/@ababyandabulldog/video/7575659858871979295 |
| #37 | `7546361754247384375.mp4` | 2089 | 576×1024 | https://www.tiktok.com/@kileekat/video/7546361754247384375 |
| #42 | `7532674694579883277.mp4` | 1434 | 576×1024 | https://www.tiktok.com/@influencedqueens/video/7532674694579883277 |
| #43 | `7584986078252256525.mp4` | 892 | 576×1024 | https://www.tiktok.com/@as_told_by_lisa/video/7584986078252256525 |
| #45 | `7557542930043424013.mp4` | 1169 | 576×1024 | https://www.tiktok.com/@vonnakv/video/7557542930043424013 |
| #50 | `7549907241655078175.mp4` | 809 | 576×1024 | https://www.tiktok.com/@shelbylowery_/video/7549907241655078175 |
| #56 | `7552003732091702541.mp4` | 1241 | 576×1024 | https://www.tiktok.com/@newlifegained/video/7552003732091702541 |
| #58 | `7558493530621054221.mp4` | 862 | 576×1024 | https://www.tiktok.com/@natachacarlile/video/7558493530621054221 |
| #65 | `7565727248020409614.mp4` | 1313 | 576×1024 | https://www.tiktok.com/@vonnakv/video/7565727248020409614 |

Plain list to paste into a downloader:

```
https://www.tiktok.com/@newlifegained/video/7500400789542849838
https://www.tiktok.com/@ababyandabulldog/video/7575659858871979295
https://www.tiktok.com/@kileekat/video/7546361754247384375
https://www.tiktok.com/@influencedqueens/video/7532674694579883277
https://www.tiktok.com/@as_told_by_lisa/video/7584986078252256525
https://www.tiktok.com/@vonnakv/video/7557542930043424013
https://www.tiktok.com/@shelbylowery_/video/7549907241655078175
https://www.tiktok.com/@newlifegained/video/7552003732091702541
https://www.tiktok.com/@natachacarlile/video/7558493530621054221
https://www.tiktok.com/@vonnakv/video/7565727248020409614
```

Already downloaded clean, no action needed: **#21** (`7542540834751794462`,
1301 frames) and **#64** (`7573557814497479950`, 803 frames).

## Reapplying is one command — nothing has to be redone

Every edit lives in data, not in the rendered files, so dropping in a clean
source and re-rendering reproduces all of it exactly:

| what | where |
|---|---|
| frame cuts and caption masks | `scripts/batch2/state/plan2_final.json` |
| paint discs, per frame | `work/paint_b2/<vid>.json` |
| the checked tracks they came from | `work/follow/<vid>_f*.json` |
| which tracks were refused, and why | `work/paint_b2/_report.json` |
| per-track second-opinion verdicts | `scripts/batch2/state/tailcheck.json` |

Once files are in `videos_nw/`:

```bash
python -I reapply.py
```

It checks every clean source against the current one for width, height, frame
count and fps; swaps only the ones that match exactly; re-renders just those;
then audits each result for all four defect classes. A file that does not match
is reported and left alone rather than used.
