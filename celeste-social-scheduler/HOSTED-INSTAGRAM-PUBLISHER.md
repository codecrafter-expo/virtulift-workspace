# Publishing Instagram with the laptop off

Written 2026-12-12 as a plan, built 2026-12-13. Facebook needs none of this --
Meta holds those posts and publishes them whatever the laptop does. This is
only about the Instagram side, which until now existed nowhere but
`state/queue.json` on one Windows machine.

## What was built

`.github/workflows/instagram-publisher.yml` on the workspace repo. Every 30
minutes it checks out `celeste-social-scheduler`, pulls the queue from the
orphan `scheduler-state` branch, runs `python -m scheduler.runner`, and commits
the queue back if anything changed. It needs one secret, `META_PUBLISH_TOKEN`,
and nothing else.

`tools_remote_cutover.py` is the switch: `--check` reports readiness and
changes nothing, `--go` hands over, `--rollback` takes it back.

**This reverses the plan's own recommendation.** It preferred a small Linux
box and called Actions "scruffier", which it is. It is also the only option
that needs no new account and no money, and the three objections to it each
have an answer now: lateness is absorbed by the 12-hour tolerance, the commit
noise is kept off `main` by giving the state its own orphan branch, and
concurrent writes are prevented by a `concurrency` group plus a rebase-retry on
push. If the lateness ever starts to matter, the box is still there to move to
-- the runner itself does not change.

## Answers to what the plan left open

Every question in "Worth confirming" turned out to make the move cheaper, not
harder:

| Question | Answer |
|---|---|
| Does `META_AD_ACCOUNT_ID` have to move? | **No.** It is only read by `adlib.resolve`, and all 275 pending Instagram slots carry a `public_url`, so that path is never entered |
| Is `SHOPIFY_ADMIN_TOKEN` needed to publish? | **No.** Only `host.py` uses it, at arming time |
| Where does the Facebook page token come from? | Fetched at run time from the slot's own `page_id` through the publish token -- so `META_PAGE_ID` does not have to move either |
| Does tagging the product cost a call? | **No.** `config.product_tag_id()` is a pinned catalog id; `resolve_product_ids` returns it without touching the network |
| The 25 blocked Facebook videos? | They move with the Instagram half for free. `run_facebook_publishes` runs on every pass, so the hosted runner posts them on 18-19 December without the laptop |

The net of all four: **the hosted runner needs exactly one credential.** That
is a much smaller thing to stand up, and a much smaller thing to leak.

## Double-posting: now prevented in code, not by procedure

This was the plan's "one real risk", and procedure alone was never going to be
enough -- it only takes one re-enabled scheduled task to put every reel out
twice, publicly, on the brand account.

So the queue now names its publisher. `queue["publisher"]` is stamped with the
id of the runner allowed to post it; `config.runner_id()` is
`CELESTE_RUNNER_ID` or the hostname; and `runner.main` stands down when they
disagree. A queue with no stamp runs anywhere, which is how every queue built
before this behaved.

That is why `--go` stamps the queue *before* it disables the Windows tasks. In
between, both machines read a queue that says `github-actions`, so the laptop
takes itself out of service while its task is still enabled. There is no window
where both publish, and no window where neither does.

`state/runner.lock` is still a single-machine file lock. It was never going to
help across two machines; now it does not have to.

## Running it

    python tools_remote_cutover.py --check      # readiness, changes nothing
    python tools_remote_cutover.py --go         # hand over
    python tools_remote_cutover.py --rollback   # take it back

`--go` refuses to start while `runner.lock` is fresh, and refuses to overwrite
an existing `scheduler-state` branch without `--force`, because overwriting it
would discard whatever the hosted runner has published since.

Two things it cannot do from here, and will remind you about:

1. **The workflow must be on the default branch.** GitHub only fires `schedule`
   triggers from the default branch. On a feature branch the file is inert.
2. **`gh secret set META_PUBLISH_TOKEN`.** Until that exists the run reaches
   `config.publish_token()`, exits non-zero and publishes nothing. Which is the
   right failure -- loud, and on the right side.

## Watching it

The `scheduler-state` branch's commit history *is* the publishing log: one
commit per run that changed something. `gh run list --workflow=instagram-publisher.yml`
shows the runs, and a failed run uploads `runner.log` as an artifact.

## What stays on the laptop


Arming and planning. `host` needs the local render files to upload, and
`normalise` needs ffmpeg. That is fine — those are things you run deliberately,
not things that must survive overnight. The split is clean: **build here,
publish there.**

## Still open

- **Rotate `META_PUBLISH_TOKEN`.** It was pasted into a chat prompt and sits in
  `history.jsonl`, and on 2026-12-12 a traceback printed it into three
  scratchpad logs (since scrubbed). Standing it up as a GitHub secret is the
  natural moment to replace it: generate the new one, set the secret and both
  `.env` files, verify a publish, then revoke the old one.
- **Two slots are stuck in flight.** `028-ig` and `042-ig` are status
  `publishing` from a run that died mid-upload. The runner deliberately will
  not retry those -- it cannot tell a failed upload from a successful one whose
  response was lost. Check @celestelamourr for them, then re-arm or cancel by
  hand.
- **Instagram's rate limit.** Read `content_publishing_limit` rather than
  trusting a number; Meta's docs quote both 100 and 50 in different places. At
  roughly 33 posts a day the queue has room, but the limit is per rolling 24h
  and shared with anything else posting to the account.
- **GitHub disables a cron after 60 days of repository inactivity.** The queue
  runs out on 28 December, so it will not bite this batch -- but it would bite
  a refilled queue on a quiet repo. Commits made by the workflow itself do not
  reliably count as activity.
