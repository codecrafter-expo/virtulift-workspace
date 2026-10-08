# yt-loop-live

A YouTube Live broadcast that runs forever, looping a library of videos.

Built for a kids' content channel, but the pipeline is content-agnostic.

---

## Before anything else: the content has to be yours

This repo deliberately contains **no downloader**. Point it at a folder of
videos you own outright or have a written license for.

Rebroadcasting another channel's catalog on a 24/7 loop is the single most
reliably fatal thing you can do to a YouTube channel:

- **Content ID runs on live streams in real time.** A match doesn't wait for
  review — it can terminate the broadcast mid-stream and, on a monetized
  channel, redirect revenue to the claimant.
- **A full catalog rebroadcast reads as deliberate**, which escalates from
  Content ID claim to manual copyright strike. Three strikes terminates the
  channel and every other channel linked to the account.
- The exposure is not theoretical for someone running multiple accounts on
  one identity — terminations propagate.

If the goal is a toy/kids loop channel, the viable sources are: footage you
film yourself, stock you've licensed for broadcast, CC-BY content with proper
attribution, or public domain. Anything else is renting a channel from
someone who can evict you instantly.

---

## How it works

```
source/          your owned mp4s, any format
   |
   |  1_normalize.ps1     ONE-TIME, slow. Transcode everything to an
   v                      identical spec (720p30 / yuv420p / AAC 44.1k).
normalized/               Skipping this is why most DIY loops glitch.
   |
   |  2_build_playlist.ps1  concat manifest, optionally shuffled
   v
playlist.txt
   |
   |  3_stream.ps1        ONE long-lived ffmpeg, -stream_loop -1,
   v                      supervised with exponential backoff
YouTube RTMP ingest
```

The normalize step is the load-bearing one. ffmpeg's concat demuxer does not
renegotiate codec parameters between files — feed it a 24fps mono clip
followed by a 30fps stereo clip and you get corrupt timestamps, drifting
audio, and a push that stalls an hour later. Normalizing once up front means
the live process never has to make a decision.

---

## Setup

### 1. YouTube side

Live streaming is not on by default:

- Verify your phone number, then **wait 24 hours** for live access to activate
- No Community Guidelines strikes in the last 90 days
- Studio → **Create → Go live → Stream** tab → copy the **persistent** stream
  key (reusable across restarts — do *not* use a one-off "Stream now" key)
- Set **Latency: Normal** — the most tolerant of brief reconnects
- Set **"Made for kids" = Yes** if the content is directed at children. This
  is a legal COPPA obligation, not a preference. It disables live chat,
  comments, and notifications on the broadcast.

### 2. Local side

```powershell
# scripts live here; media lives outside OneDrive (see config.ps1)
cd "$env:USERPROFILE\OneDrive\Desktop\yt-loop-live"

# stash the key — never inline it into a script or a prompt
Set-Content -Path .\.stream_key -Value 'xxxx-xxxx-xxxx-xxxx-xxxx' -Encoding ascii

# drop your owned videos in C:\yt-loop-media\source\ then:
.\1_normalize.ps1
.\2_build_playlist.ps1 -Shuffle
.\3_stream.ps1 -DryRun     # inspect the command, key redacted
.\3_stream.ps1             # go live
```

### 3. Daily rotation

`-stream_loop -1` fixes the play order at launch, so without intervention the
channel plays the identical sequence forever. `4_refresh.ps1` reshuffles and
bounces the stream; register it as a 4am scheduled task (command in the file's
header comment).

---

## Run it on a VPS, not this desktop

"Forever" is the requirement, and a Windows desktop cannot deliver it —
Windows Update reboots, sleep states, and your residential upstream all end
the stream. `deploy/vps_setup.sh` provisions an Ubuntu box in one shot;
systemd handles restarts more reliably than the PowerShell supervisor.

Normalize on the desktop where you have CPU, then upload only the finished
`normalized/` clips. A $6 VPS should mux and push, never transcode a library.

### Bandwidth math

Sustained 24/7, this is the number that picks your host:

| Preset | Video | Total | Per day | **Per month** |
|---|---|---|---|---|
| 720p30 *(default)* | 2500k | 2.63 Mbps | 28.4 GB | **~0.85 TB** |
| 1080p30 | 4500k | 4.63 Mbps | 50.0 GB | **~1.50 TB** |

Most budget VPS plans cap at 1 TB/month, which 1080p blows through around day
20 — after which you're throttled or billed for overage. 720p is the correct
default here: nobody needs 1080p for toy footage, it fits the cap, and it
halves CPU. Raise it in `config.ps1` only against a plan with 2 TB+.

---

## Two things that will bite you later

**Reused / repetitious content.** YouTube's monetization policy explicitly
targets looped and repetitive uploads. A 24/7 loop channel can stream fine
indefinitely while being permanently ineligible for the Partner Program. More
distinct footage helps — a 20-minute loop is far more exposed than a 4-hour
one. `2_build_playlist.ps1` warns below 1 hour.

**Made-for-kids economics.** The COPPA designation disables personalized ads,
which is where most of the RPM lives. Kids content monetizes well below what
the view counts suggest, and no live chat means no memberships or Super Chat
either. Worth modelling before you invest in a content library.

---

## Notes

**The Live Streaming API isn't needed.** Your existing token at
`clip-playbook/.google_token.json` has `youtube.upload` + `youtube.readonly`,
which is insufficient for `liveBroadcasts.insert` — that needs the full
`https://www.googleapis.com/auth/youtube` scope. Re-authing for it isn't worth
it: you create one persistent broadcast in Studio and never touch it again.
The API only earns its keep if you're rotating broadcasts programmatically.

**Copy mode.** `$CopyMode = $true` in `config.ps1` stream-copies the
normalized files instead of re-encoding — near-zero CPU, viable because
normalization already produced the exact output spec. Loop-boundary
timestamps are less forgiving, so watch the first few cycles. Default is off.

**Logs.** `C:\yt-loop-media\logs\stream-<timestamp>.log`, one file per
supervisor run, with every ffmpeg exit code and restart interval.
