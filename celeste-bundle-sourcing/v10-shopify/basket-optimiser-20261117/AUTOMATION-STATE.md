# Is the order edit automatic? - honest answer, 2026-11-19

**Yes, as of 08:30 on 2026-11-19. No holes left in the order path.**

| | |
|---|---|
| The rewrite logic runs with no human judgement | **yes**, proven |
| Something keeps it running | **yes** - scheduled task, live |
| It restarts if it dies mid-session | **yes**, proven by killing it |
| Every order shape is handled | **yes** - multi-bundle closed 2026-11-19 |
| Both landing pages are covered | **yes** - V3 added 2026-11-21, tested on #1254 |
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

## The V3 landing page - added 2026-11-21

`8021469331507` sells B1G1F from `/products/ultrasculpt-high-waisted-tummy-
control-leggings-v3-0`. It is the SAME legging as V10: identical SKUs variant
for variant, identical 96-variant grid, same vendor. Two landing pages over one
product, so one supplier catalogue and one BASKET-BOOK serve both, and B1G1F
was already 168/168 rows. V3 needed recognising, not new supplier data.

**The offer comes from the order, not the product's labels.** The product
metafield `custom.offer_family` still reads `b2g1f` and it is tagged
"promo: Buy 2 Get 1 Free". Both are stale. The live automatic discount is
"UltraSculpt Pocket Legging - Buy 1, Get 1 Free", every V3 order ever placed is
two lines at $49.95, and the PDP itself renders exactly two colour cards
(`paid`, `free`). Only `b1g1f` maps to a tier; an unknown `_sb_offer` refuses
rather than being guessed into a basket.

**The arithmetic variant map had to go.** It derived 96 ids from a base and a
step of 32768 - exact for V10, checked all 96. V3's XS-2XL follow the same
step, but its 24 3XL/4XL variants were added later at a different base
(predicted 45111679680563, actual 45111709073459). A planner trusting the
formula would not have recognised a single 3XL or 4XL V3 line: filed as "not
one of ours", rewritten by nothing, bought by nothing - silently, and only for
the largest sizes. Ids now come from `CUSTOMER-VARIANTS.json`, built from the
store by `build_customer_variants.py`.

**Two carts, two property namespaces.** V10 writes `_clx_v10_bundle` /
`_clx_v10_tier`; the V3 cart writes `_sb_set` / `_sb_offer` (and `_sb_pair`,
`_sb_free`, which are labels - the free pair is identified by what Shopify
charged, never by the flag). Both are read.

### The date floor, which this made urgent

V3 has sold B1G1F since October, so the moment the planner could read a V3
order a dry run planned **nineteen** of them - real orders back to `#1227`,
mostly fulfilled - and an armed pass would have rewritten every one. The
watcher's only filter was "paid and not yet tagged"; age was never part of it,
because until now every untagged order was new. Adding a product changed that
assumption retroactively. `ACT_FROM` (2026-11-21) is applied in the Shopify
query and again per order: 0 candidates with it, 19 without.

### Why V3 stays UNMAPPED in AutoDS

Verified in the AutoDS product list: `8021469331507` returns no result, exactly
like V10's `8057659490355`, while V2's `8021462777907` does appear - so the
search does match on Shopify product id and the absence is real.

V3's orders reach AutoDS through the rewritten pack lines, which ARE mapped.
Mapping V3 itself would re-open the double-buy: AutoDS imports the customer's
lines within seconds, the rewrite zeroes them, and AutoDS keeps them anyway -
on `#1253` they were harmless only because no ASIN was attached to them.

Worth knowing, because it explains why this was worth doing at all: V3 **used**
to be mapped. Orders `#1213`-`#1246` show real ASINs and FBA purchases in the
AutoDS Orders tab. It was untracked at some point after 30 October, and since
then a V3 order arrives `Unmonitored` with `BUY N/A - Add Product` and buys
nothing. No customer order was lost to that gap - `#1246` (Oct 30) was the last
V3 order before this work - but the hole was real and open.

### The live test: #1254

Placed through the real V3 landing page by `qa_place_order_v3.py` (CelesteQAbot
UA, 100%-off code, no card details at any point). Black + Hot Fudge in M,
chosen because it resolves to a mixed two-colour pack rather than singles.

    14:34:21  #1254  B1G1F/M  1x Black + 1x Hot Fudge  ->  $14.99 (saving $0.99)
    14:34:21       1x Black + Hot Fudge  CLX-V10-P2-BKHF-M  B0DG22GYB6
    14:34:27     REWRITTEN

Rewritten about 12 seconds after it landed, unattended. On the order itself:
both V3 lines `currentQuantity` 0 with their original quantity preserved as the
record of what was sold, the pack line added, Package Protection untouched at
1, tagged `v10-rewritten`.

Read `currentQuantity`, not `quantity`, when checking this. `quantity` is what
was originally ordered and never changes, so a correctly zeroed line still
reads 1 there - which looks exactly like a rewrite that did not fire.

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

## The plan change, 2026-12-01 - and what it did NOT break

The store came off Plus. Every pass then died with

    ACCESS_DENIED: This app is not approved to access the Customer object.
    Access to personally identifiable information ... is only available on
    Shopify, Advanced, and Plus plans.

**Order editing is not gated.** That is worth saying first, because "no Plus"
sounds like the whole approach is gone. Probed against a real order without
committing: `orderEditBegin`, `orderEditSetQuantity`, `orderEditAddVariant` and
`orderEditAddLineItemDiscount` all succeed on this plan. Nothing about the
rewrite needs Plus.

What broke was one unused line in `ORDERS_Q`:

    shippingAddress { firstName lastName address1 ... phone }

Asking for PII fails the WHOLE query, not just that field, so a block nothing
read stopped the automation dead. The rewrite works on line items, variants and
money; it never needed a name or an address. **Do not add customer fields back
to any query this automation runs.**

### Two failures, not one

The log is worth reading carefully here. The PII error started on 12-01, but
the automation had already stopped on 11-29, refusing every order with

    REFUSING TO COMMIT: the staged edit would leave $-0.01 outstanding

That was the zero-discount case: when the basket costs exactly what the
customer paid - a $64.95 pack replacing $64.95 of leggings - the right discount
is none at all, and Shopify rejects a discount of $0.00 outright. A solver that
always applies at least a cent cannot express "no discount" and lands a cent
light. The guard caught it every time, which is why no money moved; it just had
nothing to offer instead. `balance_lines` now takes the balance measured after
the adds, returns immediately when it is already zero, and refuses outright
when the basket costs LESS than what it replaces, which no discount can fix.

Six paid orders backed up behind the two of them, the oldest near 100 hours,
each buying nothing. All were rewritten once both were fixed, and all 20
rewritten orders balance against what the customer paid.

The lesson is the alerting one: both failures were loud in the log and silent
everywhere else. `SMTP_HOST` / `ALERT_EMAIL_TO` are still unset, so the 6-hour
alert reached a file and a toast on a machine nobody was looking at.

## Sports bras - rewritten and mapped, 2026-12-02

Three bra lines become ONE supplier trio. Never three singles: one line of
8065744306227 is one Amazon order for a 3-pack, so three lines would buy nine
bras. See bra_rewrite.py; the index is built by build_bra_index.py.

**Mapped in AutoDS and verified.** The Connect flow defaults Supplier Source to
**Aliexpress** - submitting an Amazon ASIN against it silently bounces to the
untracked list and connects nothing, which cost one wasted attempt. Set the
source to Amazon first; AutoDS then pre-fills an ASIN from the product's own
SKUs and connects the whole product.

The result was read back rather than trusted, because this UI put 6 wrong and
10 empty out of 30 on 2026-11-18 while reporting success:

    AutoDS variants tab : 52 rows, 52 distinct ASINs, 52 IN STOCK, 0 out of stock
    BRA-AUTODS-MAPPING  : 52 rows, 52 distinct ASINs
    FNV-1a of both, over sorted "trio|size=asin" : a44a6152

Identical, so every variant points at exactly the ASIN it should. Rerun that
check any time by diffing the Variants tab against BRA-AUTODS-MAPPING.csv -
`build_bra_index.py --csv` regenerates the sheet from Shopify.

Worth noting there are 52 DISTINCT ASINs, not 13: every size of every trio is
its own Amazon child item. And B0DNPYC8CZ, the listing the owner sent, is the
Black+white+blue / Medium pack - already in the set.

## Known limits worth writing down

- `orders(first: 25)` - the 25 newest paid, un-rewritten orders. If the watcher
  is down long enough for 25+ paid orders to pile up, the oldest V10 ones fall
  out of the window and are neither rewritten nor alerted. At real volume that
  is days of downtime, and the repeating 10-minute trigger makes it unlikely,
  but it is a real edge.
- The 20s poll does **not** keep the customer's original lines out of AutoDS -
  `#1253` disproved that. They arrive `Unmonitored` with no ASIN, which Auto
  Order skips rather than attempts, so they are clutter and not risk.
