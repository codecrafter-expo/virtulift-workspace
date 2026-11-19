# Is the order edit automatic? - honest answer, 2026-11-19

**Yes, as of 08:30 on 2026-11-19. No holes left in the order path.**

| | |
|---|---|
| The rewrite logic runs with no human judgement | **yes**, proven |
| Something keeps it running | **yes** - scheduled task, live |
| It restarts if it dies mid-session | **yes**, proven by killing it |
| Every order shape is handled | **yes** - multi-bundle closed 2026-11-19 |
| A failure reaches a human | **on this machine only** - see below |

The watcher is live: armed, holding the writer lock, polling every 20s against
the permanent Desktop path, started by the `CelesteV10OrderRewrite` task at
logon and re-checked by it every 10 minutes.

**The task is installed.** `CelesteV10OrderRewrite`, registered 07:24 on
2026-11-19 from an elevated run: a logon trigger plus a time trigger repeating
every 10 minutes, `MultipleInstances IgnoreNew`, `RunLevel Limited` so the
watcher itself is never elevated, pointing at the permanent Desktop path. The
Startup shortcut was removed when it registered - one launch path owns logon,
and it is the one that also restarts a dead watcher.

Getting there needed elevation, which is measured rather than assumed. Three
other Celeste tasks sit registered on this machine, so the API is not
blanket-blocked; but from a normal session `Register-ScheduledTask` is denied
every way it can be asked:

| principal | result |
|---|---|
| `-UserId "VIRTULIFT\keita" -LogonType Interactive` | Access is denied |
| `-UserId <SID> -LogonType Interactive` | Access is denied |
| no `-Principal` at all (defaults to the caller) | Access is denied |

So `install_watcher.ps1` **asks Windows for elevation itself** rather than
printing a command to re-run by hand, and prints `elevated` / `NOT elevated` in
its header. It did not before, and the absence cost a confused re-run: "Access
is denied" reads the same whether or not the window was an admin one. A
dismissed prompt still falls back to the Startup shortcut, so the watcher is
never left with no way back - that path ran at 07:17 and did exactly that.

**Self-heal, proven rather than claimed.** The risk worth testing was not the
trigger - `NextRunTime` shows that. It was the writer lock: a hard-killed
watcher leaves `.watcher.lock` on disk, and a new copy that mistook that stale
file for a live claim would log `ANOTHER ARMED WATCHER` and exit, leaving
nothing watching while the task reported success. Silent, and exactly the shape
of failure this project keeps finding. So pid 35812 was killed outright, with
the lock file left behind, and the task fired:

    before     pid 35812
    after kill 0 watcher(s) alive
               .watcher.lock still on disk - as expected after a kill
    after      pid 46160  - REVIVED after 5s
    07:26:25   ARMED - this pass will edit real orders.  (writer lock held, pid 46160)

The OS releases a `msvcrt` byte-range lock when the process dies however it
dies, so the stale file is not a stale claim. Killing it costs nothing but
latency either: every pass re-reads the 25 newest paid, un-rewritten orders, so
an order arriving during the gap is picked up by whichever copy is alive next.

`check_watcher.ps1` still reports whether it is alive, using `watch-orders.log`'s
modified time as the heartbeat - every pass writes a line, so a log older than
~2 minutes means it is dead.

## 1. The logic needs no input - this part is done

`watch_orders.py` polls paid, un-rewritten orders every 20s and for each one
reads the basket from `BASKET-BOOK.csv`, cross-checks it against the live
optimiser, refuses if they disagree, zeroes the customer's lines, adds the
supplier basket, discounts the added lines to the exact net already paid, and
tags `v10-rewritten`. No prompt, no confirmation, no judgement call.

Evidence:

- `coverage_test.py`: **4,872 / 4,872** book rows plan correctly, every added
  SKU ending in the size the customer ordered.
- `#1252` - placed, rewritten, $0.00 balance. Pure packs.
- `#1253` - placed with the watcher armed and nothing else: detected in 13s,
  **rewritten 38s after checkout**, three lines across three suppliers, all
  three now `Pending` in AutoDS at $41.97, the planned cost to the cent.

## 2. What keeps it running - installed 2026-11-19

The branch was merged into `main` first, because the project existed only inside
`.claude/worktrees/variant-combinations-mapping-edc22f/` and a task pointing
there would have stopped firing the moment the worktree was pruned.
`install_watcher.ps1` refuses to install from a worktree for exactly that
reason, and it refused this one until the merge landed. It now runs from the
permanent checkout under `Desktop/celeste-bundle-sourcing/v10-shopify/`.

Why the silence matters: `8057659490355` is unmapped in AutoDS, so an order
nothing rewrites buys **nothing at all** - it does not fall back to four
singles. A dead watcher looks exactly like a quiet day. That is why
`check_watcher.ps1` exists, and why the 6-hour alert does.

The lock was proven against the live process, not just in a unit test: a second
armed copy was started while this one was running, and it logged
`ANOTHER ARMED WATCHER IS ALREADY RUNNING` and exited without touching
anything, while the live one kept polling. The lock file is held open by the OS -
even `cat` on it reports the device busy.

## 3. Multi-bundle orders - closed 2026-11-19

`order_rewrite.py` used to refuse an order holding more than one bundle:

    order holds 2 bundles; rewrite one order per bundle is not supported yet

A customer buying a 2-pack in 2XL *and* a 3-pack in M in one checkout was
refused and left for a human - which, with `8057659490355` unmapped, meant a
paid order that bought nothing until somebody noticed.

Nothing about it was structurally hard. Each bundle resolves against its own
BASKET-BOOK row, with the same book-vs-optimiser cross-check as before, and the
money invariant does not change at all: it is stated over the whole order, so
the added lines must reproduce the net the customer paid however many bundles
produced it. Two bundles at the same size that want the same pack merge into one
line of quantity 2, because saying "buy two" once is clearer on the order than
saying "buy one" twice.

A bad row in **any** bundle still refuses the **whole** order. A half-rewritten
order is worse than an un-rewritten one: the un-rewritten one is the case the
alert is looking for.

`multi_bundle_test.py` plans synthetic orders built from real book rows and
asserts six things per order - accepted, right bundle count, reconciles to the
cent, no negative line, every SKU in the size that asked for it, and merging
that neither drops nor doubles a pack:

    two bundles / order     600 / 600  planned correctly
    three bundles / order   200 / 200  planned correctly
    same bundle twice       merged to even quantities, $129.90 vs $129.90 paid

`coverage_test.py` still reports **4,872 / 4,872** single-bundle rows, so the
change cost nothing on the path that was already working.

The refusals that remain (`no V10 lines`, `no BASKET-BOOK row`, `book and
optimiser disagree`, `negative total`, `no variant at this size`) are either
nothing to do or a deliberate stop, not a miss.

## The alert was watching the wrong orders

Found while reading `one_pass` for the multi-bundle change, and worth writing
down because it made the 6-hour alert close to decorative.

The age check sat **after** the `continue` that skips a refused order, so only
orders that planned OK were ever aged. Armed, those are exactly the orders that
get rewritten a second later - so the alert watched the case that cannot persist
and skipped the one it was written for: an order the planner refuses, sitting
paid and un-bought, with nothing downstream to notice. Now every V10 order a
pass did not rewrite is aged, refusals included.

## Three robustness fixes made today

**A writer lock.** The `v10-rewritten` tag is written *after* the edit commits,
so two armed watchers reading the same untagged order in the same second would
both plan it and both commit - zeroing the originals once and adding the
supplier basket **twice**, instructing AutoDS to buy two of everything, with
nothing downstream to catch it. Unattended operation makes that reachable (a
logon task plus a manual run). `claim_single_instance()` takes an OS byte-range
lock that Windows releases however the process dies; a second armed copy logs
and exits. Tested: A claims, B refused while A holds, C claims after A exits.

**The installer preflights before it schedules.** It checks the interpreter and
the credential file, then runs a real `--once` dry run and refuses to register
the task unless that completes a pass.

## What is still the owner's

1. **Auto Order** - per-product toggles on the five fulfilment products, plus
   store-level Automatic orders. Until this is on, orders are rewritten
   correctly and nothing is purchased. Watcher first, Auto Order second, is the
   right sequence.
2. **Email alerting** - the last real gap. `SMTP_HOST` / `SMTP_USER` /
   `SMTP_PASS` / `ALERT_EMAIL_TO` are unset, so a failure reaches a file and a
   Windows toast, both of which only land if someone is at this machine. Both
   were tested today and both work (`python alerting.py` ->
   `file, toast, email:not-configured`); email is skipped honestly rather than
   pretending to have sent. Run `setup_alert_email.ps1` to fill it in: it
   prompts for the app password locally and writes it straight into the same
   .env the Shopify token lives in, so the password never passes through a chat
   box, a commit or a transcript.

## Housekeeping done 2026-11-19

- `#1250`-`#1253` tagged `test-order`, the tag report 350715955 already filters
  on. `#1251` mattered more than the rest: it carries **$194.85** and was tagged
  only `exclude-from-reporting`, which nothing filters on, so it had been
  counting as real revenue.
- The three QA discount codes are deleted (700 code discounts -> 697). Two of
  them were not actually spent: `QASHIP-RW1118` had a use left, and
  `QAZERO-RW1119` was an **active 100%-off code with two uses remaining**.
  Leaving that one behind was the larger risk, so all three went rather than
  only the exhausted one. The listing was fully paginated first - a short page
  once hid the live B1G1F discount in this store.

## Known limits worth writing down

- `orders(first: 25)` - the 25 newest paid, un-rewritten orders. If the watcher
  is down long enough for 25+ paid orders to pile up, the oldest V10 ones fall
  out of the window and are neither rewritten nor alerted. At real volume that
  is days of downtime, and the repeating 10-minute trigger makes it unlikely,
  but it is a real edge.
- The 20s poll does **not** keep the customer's original lines out of AutoDS -
  `#1253` disproved that. They arrive `Unmonitored` with no ASIN, which Auto
  Order skips rather than attempts, so they are clutter and not risk.
