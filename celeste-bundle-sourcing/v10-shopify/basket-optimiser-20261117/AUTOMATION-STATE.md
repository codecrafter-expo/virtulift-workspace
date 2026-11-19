# Is the order edit automatic? - honest answer, 2026-11-19

**The decision is. The process is not yet.** Three things have to be true for
"every customer order, no human input" and as of right now one of them is.

| | |
|---|---|
| The rewrite logic runs with no human judgement | **yes**, proven |
| Something keeps it running 24/7 | **no**, nothing is installed |
| Every order shape is handled | **almost** - one gap, below |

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

## 2. Nothing keeps it running - this is the actual gap

Every run so far has been in the foreground of a Claude session. The log stops
at `00:13:46`, which is when that session's process was stopped. There is no
scheduled task, no service, nothing at logon. **An order arriving right now
would not be rewritten.**

And because `8057659490355` is unmapped in AutoDS, an order nothing rewrites
buys **nothing at all** - it does not fall back to buying four singles. The
failure is silent: the order looks normal in Shopify, AutoDS shows no buyable
line, and the first symptom is a customer asking where their leggings are.

`install_watcher.ps1` fixes this, but **it cannot be run from here yet.**

### Why not: this project only exists in a temporary worktree

All 59 commits live on `claude/variant-combinations-mapping-edc22f`, inside

    ...\.claude\worktrees\variant-combinations-mapping-edc22f\...

`C:\Users\keita\OneDrive\Desktop\celeste-bundle-sourcing\` exists but has no
`v10-shopify/basket-optimiser-20261117` in it. A worktree is removed by
`git worktree prune`, by cleanup, or by finishing the branch - so a scheduled
task pointing at this path would quietly stop firing. The installer therefore
**refuses to install from a worktree** rather than letting that be set up.

So the order of operations is: **land the branch on main, then install from the
Desktop path.** That is one decision and one command.

## 3. The one order shape that is not handled

`order_rewrite.py` refuses an order holding more than one bundle:

    order holds 2 bundles; rewrite one order per bundle is not supported yet

A customer buying a 2-pack in 2XL *and* a 3-pack in M in the same checkout is
refused, alerted after 6h, and needs a human. Everything else is covered: the
refusals above it (`no V10 lines`, `no BASKET-BOOK row`, `book and optimiser
disagree`, `negative total`, `no variant at this size`) are either nothing to do
or a deliberate stop, not a miss.

How common that is depends on real traffic, and no V10 bundle order has been
placed by a real customer yet, so there is no rate to quote. It is a known hole,
not a surprise waiting to happen.

## Two robustness fixes made today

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

1. **Decide whether to merge** `claude/variant-combinations-mapping-edc22f` into
   `main` so the code lives at a permanent path.
2. Then: `powershell -ExecutionPolicy Bypass -File install_watcher.ps1`
3. **Auto Order** - per-product toggles on the five fulfilment products, plus
   store-level Automatic orders. Until this is on, orders are rewritten
   correctly and nothing is purchased. Watcher first, Auto Order second, is the
   right sequence.
4. **Email alerting.** `SMTP_HOST` / `SMTP_USER` / `SMTP_PASS` / `ALERT_EMAIL_TO`
   are unset, so a failure currently reaches a file and a Windows toast - which
   only lands if someone is at this machine. For something that runs unattended
   and fails silently, email is worth 5 minutes.
5. Housekeeping: exclude `#1250`-`#1253` from reporting; the spent QA discount
   codes can go.

## Known limits worth writing down

- `orders(first: 25)` - the 25 newest paid, un-rewritten orders. If the watcher
  is down long enough for 25+ paid orders to pile up, the oldest V10 ones fall
  out of the window and are neither rewritten nor alerted. At real volume that
  is days of downtime, and the repeating 10-minute trigger makes it unlikely,
  but it is a real edge.
- The 20s poll does **not** keep the customer's original lines out of AutoDS -
  `#1253` disproved that. They arrive `Unmonitored` with no ASIN, which Auto
  Order skips rather than attempts, so they are clutter and not risk.
