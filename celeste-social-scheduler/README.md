# celeste-social-scheduler

Schedule a batch of videos to a Facebook page and an Instagram business account
from the command line.

Nothing in here posts anything until `arm` is run with an explicit approval
flag. `plan`, `preview`, `doctor`, `discover` and `status` are all safe to run
and re-run.

---

## Why the two platforms work differently

This is the whole design constraint, so it is worth stating plainly.

**Facebook schedules natively.** You hand Meta a `scheduled_publish_time` and
Meta holds the post and publishes it. Once `arm` has run, this machine can be
switched off and the posts still go out. Window: 10 minutes to 6 months ahead.

**Instagram has no scheduling parameter.** The Content Publishing API publishes
immediately. A "scheduled" Instagram post therefore means something local has to
wake up at the slot time and publish it — that is `scheduler/runner.py`, driven
by Task Scheduler every few minutes. **If this machine is asleep at the slot
time, the Instagram post does not go out.** The runner will publish it late when
the machine wakes, up to a 12-hour cutoff, after which the slot is marked
`missed` rather than posted — so a laptop that slept for two days does not wake
up and dump a week of content at once.

Second Instagram constraint: it will not accept uploaded bytes. It fetches the
video from a URL, so every Instagram slot needs its file hosted publicly first.
That is what `host` does, using the store's own Shopify Files CDN. Files are
uploaded as `GenericFile` so the bytes come back unchanged — uploading as
`VIDEO` would make Shopify transcode them and change the encode Instagram
receives. These files are unlisted and attached to no product, collection or
page: **nothing on the storefront changes.**

---

## One-time setup

### 1. The token

The Meta token already on this machine (`META_ACCESS_TOKEN` in
`BrandSearch-pipeline/.env`) is the **ads** system-user token. It carries
`ads_management`, `ads_read`, `business_management` and `public_profile` only,
and reaches zero pages. It cannot post. Scopes cannot be added to a token that
has already been issued, so a new one is required.

business.facebook.com → Business settings → Users → System users

1. select the system user already used for ads
2. **Add assets** → the Facebook page **and** the Instagram account, both with
   full control
3. **Generate new token** → pick the app → tick:
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_manage_posts`
   - `instagram_basic`
   - `instagram_content_publish`
4. `cp .env.example .env` and paste it as `META_PUBLISH_TOKEN`

A system-user token does not expire, so this is done once. If
`instagram_content_publish` is refused at step 3, the app needs Advanced Access
for it under App review → Permissions and features.

The Instagram account must be a **Business or Creator** account and must be
linked to the Facebook page. A personal Instagram account cannot be published to
by any API.

### 2. Dependencies

```
python -m pip install -r requirements.txt
```

`ffprobe` is optional but recommended — without it, duration, aspect and codec
checks are skipped.

### 3. Confirm

```
python -m scheduler.cli doctor
```

This names every missing scope and every unreachable account, and says what to
do about each. Do not go further until it prints `Ready`.

---

## Posting a batch

```
# 1. drop the videos in ./videos  (or pass --videos <folder>)
# 2. optional: captions.csv with columns  filename,caption
#    see captions.csv.example

python -m scheduler.cli plan --platforms ig,fb --times 09:00,13:00,18:00 --start 2026-12-02
python -m scheduler.cli preview          # read it back
python -m scheduler.cli host             # upload so Instagram can fetch
python -m scheduler.cli arm              # shows what WOULD happen, sends nothing
python -m scheduler.cli arm --i-approve-posting
python -m scheduler.cli install-task --yes   # only needed if there are IG slots
```

`plan` writes `state/queue.json`, which is the single source of truth. Every
later command reads and writes that one file.

### Checking on it

```
python -m scheduler.cli status --remote   # queue state, checked against Meta
python -m scheduler.cli cancel --yes      # unschedule everything not yet posted
```

`state/runner.log` records every publish attempt.

---

## Commands

| Command | What it does | Posts anything? |
|---|---|---|
| `doctor` | credentials, scopes, reachable accounts, quota, tooling | no |
| `discover` | list pages and linked IG accounts, cache them | no |
| `plan` | build the schedule from videos + cadence | no |
| `preview` | print the current schedule | no |
| `host` | upload videos to the Shopify Files CDN | no |
| `arm` | commit the schedule to Meta | **yes, with `--i-approve-posting`** |
| `status` | queue state, optionally checked against Meta | no |
| `cancel` | unschedule everything not yet posted | no (removes) |
| `run-due` | publish Instagram slots that are due | **yes** |
| `install-task` | register the Task Scheduler job | no |
| `remove-task` | delete the Task Scheduler job | no |

### `plan` options

| Flag | Default | Meaning |
|---|---|---|
| `--videos` | `./videos` | folder of `.mp4` / `.mov` / `.m4v` |
| `--platforms` | `ig,fb` | `ig`, `fb`, or both |
| `--account` | first available | page name, page id, or `@handle` |
| `--times` | `09:00,13:00,18:00` | local posting times |
| `--start` | tomorrow | first posting date, `YYYY-MM-DD` |
| `--placement` | `reels` | `reels` or `feed` |
| `--limit` | all | use only the first N videos |

Times are in `CELESTE_TZ` (default `America/New_York`) and DST is handled.
Videos are assigned to slots in filename order, filling each day's times before
moving to the next day.

---

## Safety properties

These are deliberate and tested:

- `arm` refuses without `--i-approve-posting`, and prints the full schedule
  first.
- `arm` refuses while the queue has problems (a slot under 10 minutes out, a
  Facebook slot over 6 months out, more than 50 Instagram posts in any 24h, an
  Instagram slot with no hosted URL).
- `run-due` refuses to do anything unless the queue has been armed.
- `run-due --dry-run` works on a copy and cannot change the queue.
- A slot is written to disk as `posted` immediately, so a crash cannot
  double-post it.
- A lock file stops two runner copies from publishing the same slot.
- A slot more than 12 hours overdue is marked `missed`, never posted.
- `install-task` refuses to run from a git worktree, because worktrees are
  temporary and the registered path would break when one is removed.
- `state/accounts.json` caches page access tokens and is gitignored.

## Known limits

- Instagram slots depend on this machine being awake. For a cadence that must
  not miss, use Facebook (native scheduling) or a hosted runner.
- Instagram carousels and images are not implemented; this is video only.
- `host` needs `SHOPIFY_ADMIN_TOKEN`. Without it, set `public_url` per slot in
  `state/queue.json` by hand, or host the files elsewhere.
- Facebook reel uploads are single-request. A very large file on a slow
  connection may time out; re-run `arm` and the failed slots retry.

## The 2026-12-14 outage: why nothing posted for 41 minutes

Worth reading before changing any timing in this project, because the cause
was not the thing that looked broken.

**Symptom.** Posts stopped going out. Seven slots sat overdue, the oldest 41
minutes late. No alert fired. The Apps Script trigger had been reinstalled at
10 minutes that morning and the run history showed one fire in 90 minutes.

**What it was NOT.** Not the network -- `gh run list` from an interactive
shell took 1-2 seconds throughout the outage. Not Apps Script erroring --
Google sends a "Summary of failures" mail when a trigger throws, and there was
none. Not permissions, and not GitHub cron (that has never fired here: every
health check still reports `0/20 recent runs came from cron`).

**What it was.** Two independent faults, and the second is the one that let
the first go unnoticed for most of a day.

1. **The watchdog was blind.** `cron_watchdog.py` shells out to `gh`, and
   `gh` phones home to check for a new release on every invocation. Measured,
   same command, three runs each:

       as shipped ................ 6.2s, 53.0s, 1.4s
       GH_NO_UPDATE_CHECKER=1 .... 1.2s,  1.3s, 2.0s

   Under Task Scheduler the slow case blew past the 120-second timeout, so the
   watchdog logged `CANNOT REACH ACTIONS` and checked nothing. On 2026-12-14
   that was **16 of 22 runs** -- for roughly three quarters of the day the
   publisher had no safety net whatsoever.

2. **The thresholds were sized for a cadence that no longer exists.** Both
   `STALE_MINUTES` and the watchdog's `--stale-minutes` were 45, chosen when
   the cron was half-hourly. Posts now go out about every 11 minutes, so a
   40-minute gap was inside tolerance: the watchdog ran at 13:02, correctly
   computed 38 minutes, and reported *healthy*. The alert threshold was 180
   minutes, so the outage produced no mail either.

**Fixed.** `GH_NO_UPDATE_CHECKER=1` plus three short retries instead of one
long timeout; `--stale-minutes` 45 -> 12; the scheduled task 15 -> 5 minutes
so a 12-minute threshold can actually be enforced; `HARD_STALE_MINUTES`
180 -> 40.

**The rule this leaves behind.** A staleness threshold is not a tolerance for
a slow trigger -- it is the size of the hole in the net. Keep it below the
tightest posting interval in `queue.json`. If the cadence tightens, tighten
these too, in all three places: `Code.gs`, `cron_watchdog.py`, and the
scheduled task's repetition interval.

**Still open: the laptop-free path.** The watchdog only runs when the laptop
is on and the user is logged in (`LogonType: Interactive`), so it hardens the
net but is not the primary. Laptop-free publishing still rests entirely on the
Apps Script trigger, and that trigger delivers far less often than it is asked
to -- 55-minute median when set to 30, roughly one fire in 90 minutes when set
to 10. Google treats `everyMinutes()` as a request, not a guarantee. Until
there is a second laptop-free trigger (the publisher dispatching its own
successor with a PAT, or an external cron), a quiet Apps Script means a quiet
day, and only the 40-minute alert will say so.

## The watchdog's Windows trigger: -Once expires, -Daily re-arms (2026-12-16)

On 2026-12-14 the watchdog's schedule was tightened from 15 to 5 minutes with:

    New-ScheduledTaskTrigger -Once -At <today 00:02> `
        -RepetitionInterval 5min -RepetitionDuration (New-TimeSpan -Days 1)

That looks right and is not. A `-Once` trigger with a one-day repetition
duration stops when the day ends and **never re-arms**. The watchdog ran until
2026-12-14 20:07 and then silently stopped: `LastRunTime` froze, `NextRunTime`
went BLANK, `NumberOfMissedRuns` climbed to 47, and the task still reported
State=Ready, which reads like health. Two days of publishing ran with no
safety net, and the only visible symptom was the publisher drifting back to
~50-minute gaps.

The original was a DAILY trigger carrying a repetition, which re-arms every
morning. Restore it that way:

    $trig = New-ScheduledTaskTrigger -Daily -At "00:02"
    $trig.Repetition = (New-ScheduledTaskTrigger -Once -At "00:02" `
        -RepetitionInterval (New-TimeSpan -Minutes 5) `
        -RepetitionDuration (New-TimeSpan -Hours 23 -Minutes 55)).Repetition
    Set-ScheduledTask -TaskName "Celeste Instagram cron watchdog" -Trigger $trig

**Check `NextRunTime` after any change to this task.** It is the only field
that distinguishes a live repeating trigger from an expired one; `State` says
Ready either way, and `Get-ScheduledTask` prints the 5-minute interval whether
or not the trigger will ever fire again.

Also worth knowing: GitHub's native `on.schedule` cron, which had never fired
for this repo, **started firing on 2026-12-15** (12-15 03:31, 12-15 23:47,
12-16 11:41). It is no longer dead, so it is a second trigger that can be
leaned on rather than a known-broken one.
