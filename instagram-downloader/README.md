# instagram-downloader

Paste 1–20 (or more) public Instagram usernames, get every video with its caption. No login.

**Use it:** double-click `Instagram Downloader` on the Desktop (it opens `app.pyw`), or:

```powershell
uv run --script download.py nasa natgeo --limit 25
```

Results go to `Downloads\instagram`: one folder and one ZIP per account, holding
`DATE_ID.mp4` + `DATE_ID.txt` (the caption) pairs and `videos.csv` (views, likes, comments,
caption). `Sorted videos` holds the same files ranked by views (`001` = most viewed), in `By views`
and `By account`; they are hard links, so they use no extra space. `all-videos.csv` combines every account, most viewed first. `report.txt` lists
anything missing, with links. Running the same list again resumes and picks up new posts.

## How it works

Instaloader lists the whole account logged out; yt-dlp fetches each video at up to 1080p,
with Instaloader's 720p copy as the fallback. ffprobe checks every file. Rate limits are
waited out (2 to 30 minutes at a time) and failures are retried at the end of the batch.
`uv` supplies both packages, and the window upgrades them on every run because Instagram
changes break old versions. Needs `uv` and `ffmpeg` on PATH.

## Known limits (checked 2026-12-23)

- **Reels hidden from the main grid can't be listed logged out**: the Reels tab returns 401.
  On @thebranding.ai the grid had 139 of 140 known Reels. Pasting a hidden Reel's link works.
- **Views are blank logged out**: Instagram sends likes and comments but not views. Fill them with
  `uv run --script download.py --import-counts counts.json`, where the file maps each shortcode to
  `{"views": 1, "likes": 1, "comments": 1}`. Counts are a snapshot, dated in the `counted` column.
- Stories, highlights and private accounts need a login, so they are not supported.
- 1080p files are often VP9, because Instagram only offers H.264 up to 720p for many Reels.

Tests: `python -m unittest test_download`
