# Cloud trigger for the Instagram publisher (Google Apps Script)

Publishing already happens on GitHub's servers. The **trigger** was the part
still tied to this laptop, and that is what this fixes.

## Why it is needed

`instagram-publisher.yml` declares `on.schedule` with `cron: '7,37 * * * *'`.
GitHub has never honoured it. As of 2026-12-14 the repository had 11 workflow
runs and **every one was `event=workflow_dispatch`; zero were
`event=schedule`** — while the schedule block sits on the default branch, the
workflow reports `state: active`, the repo is not a fork and not archived, and
moving the cron off the top of the hour (the documented remedy for *delayed*
schedules) changed nothing. The problem is not delay; the scheduler simply does
not fire here.

The gap is measurable: on 2026-12-14 nothing published between 01:59Z and
06:27Z while nine slots sat due.

## What it does

Every 10 minutes (`TRIGGER_MINUTES` in Code.gs), on Google's servers, it
asks GitHub how long since the
publisher last finished. If that is over 45 minutes and nothing is currently
running, it dispatches the workflow. That is all. The publish still happens on
GitHub's runners, against the queue on the `scheduler-state` branch, through
the same code path as always.

**It costs almost nothing.** The check runs on Google and uses no Actions
minutes. It only dispatches when the publisher has gone quiet — and while the
laptop is awake its own watchdog gets there first, so this finds a recent run
and does nothing. It adds Actions minutes only when the laptop is off, which is
exactly when you want them.

## Setup (about five minutes, once)

### 1. Make the GitHub token

<https://github.com/settings/personal-access-tokens/new> — a **fine-grained**
token, least privilege:

- **Resource owner:** `codecrafter-expo`
- **Repository access:** Only select repositories → `virtulift-workspace`
- **Permissions:** `Actions` → **Read and write**. Nothing else. (Read-only
  cannot dispatch; `Contents` is not needed.)
- **Expiration:** your call. A fine-grained token cannot be set to never
  expire, so put the expiry date in your calendar — when it lapses the script
  starts failing with HTTP 401 and `testConnection` will say so.

Copy it once; GitHub will not show it again.

### 2. Make the Apps Script project

1. <https://script.google.com> → **New project**, name it
   *Celeste publisher trigger*.
2. Replace the contents of `Code.gs` with this folder's `Code.gs`.
3. **Project Settings** (gear) → **Script Properties** → **Add script
   property**: name `GITHUB_TOKEN`, value the token you just made. **Save.**

> Paste the token only into Script Properties. Never into the script body —
> and never into a chat box, which writes it to history in clear.

### 3. Prove it, then arm it

1. Pick `testConnection` in the function dropdown → **Run**. Approve the
   authorization prompt the first time (it needs `script.external_request` to
   reach api.github.com). **View → Logs** should say `token works` and list
   recent runs. If it says GitHub rejected the token, the Actions permission is
   read-only or the resource owner is wrong.
2. Pick `installTrigger` → **Run**. Logs: `installed: checkPublisher every 10
   minutes`. Re-running it is safe — it clears its own old trigger first.

Check **Triggers** (clock icon) to see it listed, and **Executions** to watch
it work. A healthy execution logs `healthy - run <id> finished N min ago`.

### 4. Prove it for real

Shut the laptop for an hour with slots due, then look at Executions and at the
run list:

```
gh run list --repo codecrafter-expo/virtulift-workspace \
  --workflow instagram-publisher.yml --limit 10
```

A run you did not start, while the laptop was off, is the proof.

## Trigger layers

| layer | interval | threshold | needs the laptop |
|---|---|---|---|
| GitHub `on.schedule` | 7,37 * * * * | — | no — **but never fires** |
| `tools/cron_watchdog.py` (Task Scheduler) | 15 min | 45 min | **yes** |
| this Apps Script | 10 min | 45 min | **no** |
| cloud scheduled task `trig_013Q7ikQFPha7cr34GWeLKro` | 2 h | 150 min | no — **paused, needs repo access** |

Any one of them is enough. They cannot double-post: each stands down while a
run is in flight, and the publisher claims a slot as `publishing` on disk
before it contacts Meta.

## If you would rather not use Google

The Claude cloud scheduled task above does the same job with **no new token
anywhere** — it uses the Claude↔GitHub connection you already have. It is built
and paused, failing only with *"GitHub access to this repository is not enabled
for this session"*, which a run cannot grant itself. To fix: a new chat on
claude.ai, ask it to add `codecrafter-expo/virtulift-workspace` to the cloud
environment, then recreate the task from that chat.

Cloudflare Workers Cron and Vercel Cron both work too, and both need the same
fine-grained token in their own secret store — so they are the same five
minutes of setup with one more account involved.

**Postiz, Buffer and Metricool are not alternatives here.** They are
publishers, not triggers. Swapping to one means giving up Instagram product
tagging by variant id, the resolution and bitrate gate, the duplicate-publish
lock and the queue itself. The local Postiz in `C:\Users\keita\postiz` is also
self-hosted on this laptop, so it dies with it — and its Cloudflare tunnel was
repurposed for the creative gallery.

## It now tells you when it breaks

The failure that mattered was never a loud one. It was the quiet one: the token
lapses, executions start failing in a panel nobody has open, and reels silently
stop going out while the laptop is off. Three things close that.

**Token expiry warning.** GitHub returns a token's expiry date on every
response, so the script reads it and emails you once a day when fewer than
**14 days** remain, with the replacement steps in the mail.

> **Verified 2026-12-14: nothing in this path expires.** `testAlert` printed
> every header GitHub returned and `github-authentication-token-expiration`
> was absent — the PAT in use has no expiry date. The Meta publish token is a
> `SYSTEM_USER` token reporting `expires_at: NEVER` with every scope it needs,
> and GitHub Actions authenticates itself. So this warning no-ops today. It is
> kept because it is correct and free, and it starts working on its own the day
> the token is replaced with an expiring one — the day nobody would remember to
> re-add it.
>
> The trade-off worth knowing: a token that never expires also never stops
> working if it leaks. This one is scoped to `Actions: read and write` on this
> repository alone, so the blast radius is triggering and cancelling workflow
> runs — not reading source. Revoke it at
> https://github.com/settings/personal-access-tokens if it is ever exposed.

**Hard-stale alarm.** If the newest finished run is more than **180 minutes**
old — four missed half-hourly cycles — you get an email. This catches the
genuinely dangerous case: dispatches accepted, log cheerfully reading
"dispatched", and nothing ever publishing.

**Failure mail with the reason in it.** Time-driven triggers already email the
owner when a run throws, but that mail is terse. The script now sends one that
names what broke first, then rethrows so the execution is still recorded as
failed.

Every alert is capped at one per day per kind, so a persistent fault does not
bury you. No email address appears anywhere in this file or the repository:
`Session.getEffectiveUser()` resolves to whoever owns the script.

> **Re-pasting this version asks for authorization again.** Sending mail is a
> new permission, so the first run after you paste shows the consent screen a
> second time. That is expected — approve it, or alerts silently never arrive,
> which would defeat the point.

## Cadence, and why the number here is only a request

Changed to 10 minutes on 2026-12-14. Set it in `TRIGGER_MINUTES` in `Code.gs`,
then **re-run `installTrigger`** -- editing the file alone changes nothing,
because the trigger lives in the Apps Script project, not in this repo.

That distinction is not pedantic. On 2026-12-14 this file said 30 minutes and
the real median gap between runs was **55 minutes**, with a worst gap of 238.
The deployed trigger had drifted from the source. So after changing it, verify
against the run history rather than this README:

```
gh run list --repo codecrafter-expo/virtulift-workspace --limit 40 \
   --json createdAt --jq '.[].createdAt' | sort
```

**Faster costs money, but not monotonically.** Each fire is a billable Actions
run on a private repo, against a $12/month compute allowance rather than free
minutes -- and GitHub rounds every job UP to a whole minute. A run is ~22s of
overhead plus ~30s per reel, so over an 18-hour window at ~100 posts/day:
55 min ~= $14, 30 min ~= $17, **15 min ~= $35**, **10 min ~= $26**. Fifteen is
dearer than ten because its runs carry ~1.4 posts (~64s, billed as two minutes)
while ten carries ~0.9 (~49s, billed as one). They straddle the 60-second
boundary by seconds, so trust the ordering more than the amounts. Buying a faster trigger buys spacing only -- `due_slots()`
returns every due slot, so even a slow trigger drains the backlog and posts
all 100. It just posts them in bursts.
