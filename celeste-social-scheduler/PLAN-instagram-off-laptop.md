# Moving the Instagram half off the laptop

Written 2026-12-12. Facebook needs none of this — Meta holds those posts and
publishes them whatever the laptop does. This is only about the Instagram side,
which today exists nowhere but `state/queue.json` on one Windows machine.

## The good news: less has to move than it looks

I expected media hosting to be the hard part. It isn't — it is already done.

| Thing | Where it lives now | Has to move? |
|---|---|---|
| Media bytes | **Already public**: 170 slots on Shopify's CDN, 143 on facebook.com | **No** |
| `scheduler/` package | Repo copy is **byte-identical** to the live copy | **No** — the repo is already the deployable artifact |
| `state/queue.json` | Local disk, rewritten every 5 min | **Yes** |
| Meta token + config | Local `.env` + two fallback `.env` files | **Yes** |
| The 5-minute trigger | Windows Task Scheduler | **Yes** |

`host.py` uploads every Instagram file to Shopify Files as a `GenericFile` and
records the CDN link on the slot, because Instagram's API refuses uploaded
bytes and fetches from a URL instead. That constraint, which looked like a
burden, is what makes this migration cheap: the laptop is not serving anything.

I verified the repo/live comparison module by module. Every file matches except
`assets.py`, which is repo-only and which nothing in the runtime imports. There
is no drift to reconcile before deploying.

## The one real risk: double-posting

This is the part to get right. If the laptop and a remote host are both live at
once, **every post goes out twice** — the queue is the only thing preventing it,
and two copies of the queue cannot coordinate.

`state/runner.lock` is a single-machine file lock. It is not a distributed lock
and will not save you here.

So the cutover is not "start the remote one" — it is **"stop the local one, move
the state, then start the remote one,"** in that order, with proof at each step.
Disable the Windows tasks outright rather than letting them sit Ready.

## Options

**A. Small always-on Linux box** (Hetzner CX22 ~€4/mo, or a Fly.io machine).
Runs the existing Python unchanged under a real cron. State stays a JSON file
on its disk. No rewrite, no new failure modes, and the thing that runs in
production is the thing already tested for three weeks.

**B. GitHub Actions on a cron.** Free, and the repo is already there. But the
schedule is best-effort — 5 minutes is the floor and runs are routinely 5–15
minutes late or skipped under load — and the queue would have to be committed
back every run, which is noisy and invites concurrent-write conflicts. The
12-hour late tolerance absorbs the lateness, so this *works*; it is just
scruffier.

**C. Supabase (pg_cron + Edge Function).** Already connected, but Edge Functions
are TypeScript — this would mean rewriting the publishing path, including the
container polling, comment posting and product tagging. A rewrite to solve a
hosting problem is the wrong trade.

**Recommendation: A.** The migration is then almost entirely configuration, and
the blast radius is small enough to reverse in minutes.

## Migration steps

1. **Rotate the Meta token first.** `META_PUBLISH_TOKEN` is already flagged as
   exposed (it was pasted into a chat prompt and sits in `history.jsonl`).
   Standing it up on a new host is the natural moment. Generate first, update
   both `.env` files, verify, then revoke.
2. **Consolidate the config.** `config.py` reads this project's `.env`, then
   falls back to `BrandSearch-pipeline/.env` and `Claude Code/halara-pipeline/.env`.
   Those will not exist remotely. `META_AD_ACCOUNT_ID` is read by the publish
   path but is *not* in the project `.env` — it is coming from a fallback today.
   Collect every key into one file before deploying, or the first ad-library
   slot fails at publish time.
   Known keys: `META_PUBLISH_TOKEN`, `META_PAGE_ID`, `META_AD_ACCOUNT_ID`,
   `CELESTE_TZ`, `CELESTE_GRAPH_VERSION`. Confirm whether `SHOPIFY_ADMIN_TOKEN`
   is needed at publish time or only for `host` at arming time.
3. **Dry-run on the box with the real queue, publishing nothing.** Add a
   `--dry-run` that resolves media URLs and builds containers but never calls
   `media_publish`. A container costs nothing and expires in 24h, so this proves
   credentials, timezone handling and URL resolution without posting.
4. **Cut over, in this order.** Disable `CelesteSocialScheduler` and
   `CelesteSocialSchedulerWake`; confirm no python process holds the lock; copy
   `state/queue.json` across; start the remote cron; watch the first publish
   land end to end, comment and product tag included.
5. **Keep the laptop as cold standby** for a week — tasks disabled, queue
   intact. If the box dies, re-enabling is one command.

## What stays on the laptop

Arming and planning. `host` needs the local render files to upload, and
`normalise` needs ffmpeg. That is fine — those are things you run deliberately,
not things that must survive overnight. The split is clean: **build here,
publish there.**

## Worth confirming before building

- **Timezone.** The box will be UTC; `CELESTE_TZ` is `America/New_York`. Slot
  times are stored UTC so this should be fine, but a dry-run across a
  `publish_at_local` boundary is the cheap proof.
- **Rate limit.** 27 of 100 used in the rolling 24h at the time of writing, at
  roughly 39 posts/day — comfortable. Meta's own docs quote both 100 and 50 in
  different places, so read `content_publishing_limit` rather than trusting a
  number.
- **The 25 blocked Facebook videos.** They are `armed`, which means the *local
  runner* publishes them, not Meta. They move with the Instagram half, or they
  need the laptop on for 18–19 December.
