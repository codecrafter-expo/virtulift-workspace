# Experiment 1 — Can a 0-follower bound account post shoppable video via API?

Companion to [../tiktok-shop-mcp-architecture.md](../tiktok-shop-mcp-architecture.md) §3.5 and
[../phase-0-validation-plan.md](../phase-0-validation-plan.md) §3. This probe turns the
highest-risk unknown into a one-command yes/no.

## What it does

Runs the real creator pipeline against a **development shop** and prints a verdict:

```
creator auth → token exchange → Get Shop Products → Upload video
   → Precheck → poll result → Post Shoppable Video → poll status → VERDICT
```

Two gates decide the outcome:
- **Gate A (token):** does the bound 0-follower account return `user_type=1`? (answered at the `token` step)
- **Gate B (post):** does `Post Shoppable Video` get accepted and reach `post_status=SUCCESS`?

## Setup

```powershell
pip install -r requirements.txt
$env:TTS_APP_KEY    = "your_app_key"
$env:TTS_APP_SECRET = "your_app_secret"
```

App must have the **`creator.video.write`** scope enabled and a Redirect URL set (Partner Center → App & Service → Manage API). Bind a 0-follower TikTok account to your dev shop as Official/Marketing first.

## Run

```powershell
# 1. get the creator auth link (open it, approve with the bound account)
python tts_creator_probe.py auth-url

# 2. exchange the ?code=... from your redirect URL  (this alone answers Gate A)
python tts_creator_probe.py token --auth-code PASTE_CODE_HERE

# 3. full posting probe (auto-picks a product if you don't pass one)
python tts_creator_probe.py probe --video .\test.mp4
#   optional: --product-id 123  --anchor-title "Shop now"  --caption "..."
```

## Reading the result

| Signal | Meaning |
|---|---|
| `token` step → `user_type=1` | Bound account **can** hold a creator token → automation possible |
| `token` step → `user_type≠1` | Closed — self-sell posting stays manual/scheduler |
| Post `ACCEPTED` + `post_status=SUCCESS` | **API auto-posting works at 0 followers** — the big win |
| `170001002` / `170001010` | Eligibility / collaboration gate — account or product not cleared |
| `170001020` | Hit the shoppable-video **frequency cap** → that's the number for Experiment 2 |
| `105005` | Scope missing — enable `creator.video.write` and re-authorize |

## Endpoint map (all verified against the docs)

| Step | Method / path | Version |
|---|---|---|
| Token get/refresh | `GET auth.tiktok-shops.com/api/v2/token/{get,refresh}` | — |
| Get Shop Products | `GET /affiliate_creator/202509/shop_products` | 202509 |
| Upload Video File | `POST /affiliate_creator/202505/videos/video_files` (multipart) | 202505 |
| Precheck | `POST /affiliate_creator/202511/videos/precheck_task` | 202511 |
| Precheck Result | `GET /affiliate_creator/202601/videos/precheck_tasks/{task_id}` | 202601 |
| Post Shoppable Video | `POST /affiliate_creator/202603/videos` | 202603 |
| Video Status | `GET /affiliate_creator/202509/videos/{video_id}/status` | 202509 |

## Caveats

- Probe-grade code: single file, tokens stored plaintext in `.tts_tokens.json`, synchronous polling. Not production.
- Region hosts assumed global; if your app is region-scoped, adjust `AUTH_HOST`/`API_HOST`.
- `cover_uri`/`music_id` on Post are optional here; if Post rejects for a missing cover, pass `--cover-uri`/`--cover-ms`.
- Signing includes the JSON body but excludes the multipart upload body — per TikTok's algorithm.
