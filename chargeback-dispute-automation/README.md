# Celeste chargeback dispute automation

Reads every Shopify Payments dispute, decides whether it is worth contesting,
writes the evidence, and tells you what it did and why.

Two chargebacks on this account were **lost with `evidenceSentOn: null`** —
$59.89 given away because nobody filed anything before the deadline. That is
the problem this exists to stop.

---

## Quick start

```powershell
python run.py preflight      # can this token do the job?
python run.py status         # what is open and how long is left
python run.py plan           # decide + draft everything, write nothing
python run.py respond --yes  # file the responses
python run.py watch --days 5 # exit code 3 if a deadline is near
```

`plan` is the default mode and never writes. Read the packet it drops in
`out/` before you run `respond`.

---

## What "filing" actually means

The Admin API has **no submit mutation**. There is only
`disputeEvidenceUpdate`, which *saves* evidence. Shopify then sends whatever is
saved to the issuing bank when the evidence deadline passes.

So saving is not a harmless draft — it is your response, scheduled. That is why
`respond` requires `--yes`, why every write is appended to `out/audit-log.jsonl`,
and why `plan` exists at all.

---

## The API cannot file. This is permanent.

`read_shopify_payments_dispute_evidences` and
`write_shopify_payments_dispute_evidences` are **restricted scopes**. Per
[Shopify's access-scope docs](https://shopify.dev/docs/api/usage/access-scopes),
to be granted them an app must use **public distribution** and **dispute or
chargeback management must be a core part of what it does** -- "apps outside
the dispute space aren't granted these scopes".

A custom app for one store cannot hold them, now or later. Adding them to the
app configuration does nothing; the scopes are simply not issued. This was
tested against the live account: the app went from 161 to 188 scopes and the
two dispute-evidence scopes were still absent.

So the write step is done in the Shopify admin, not through the API. What this
tool does is everything up to that point: read the records, decide whether to
contest, draft and verify the wording, and hand over a packet that is pasted
into the admin's chargeback response form.

`plan --simulate-evidence` is therefore the normal mode. `respond` is kept
because the mutation is correct and would work for an app that holds the
scopes, but it cannot run here.

### The other limit: protected customer data

This app is not approved for protected customer data, so the Order API will not
return the customer's name, email, phone or addresses. That turns out not to
matter: **Shopify prefills those fields on the evidence record itself** from its
own copy of the order. The automation leaves them exactly as Shopify set them
and never writes customer PII — which is also why the prose is scanned for
emails, phone numbers and street addresses before anything is sent.

The one casualty is `fulfillment.events.city`, which Shopify withholds. Events
are therefore reported as state and country ("TX, US"). The full address is
already on the evidence record, so nothing is lost.

---

## How it decides

`cbauto/classify.py` scores each dispute from the record and returns
**CONTEST**, **ACCEPT**, **REVIEW** or **SKIP**, always with the signals that
produced it.

It does not fight everything. Contesting a chargeback you cannot evidence costs
the dispute fee anyway, delays a refund the cardholder is owed, and a pattern of
losing representments is visible to the acquirer. Hard rules, which no score can
override:

| Situation | Outcome |
|---|---|
| Order already refunded in full | ACCEPT |
| Order cancelled | ACCEPT |
| No delivery proof at all, on a "not received" claim | ACCEPT |
| Evidence already submitted | SKIP |
| Deadline passed | SKIP |

Otherwise it weighs delivery confirmation (carrier scans beat a bare delivered
flag, which beats a supplier record), whether delivery predates the chargeback,
IP distance from the delivery address, payment attempts, AVS/CVV where present,
and Shopify's own fraud assessment.

---

## Supplier delivery proof

Many Celeste orders ship from the fulfilment partner, and Shopify ends up with
no fulfillment or no carrier scans. Order **#1227** is the worked example: it
sits at `ON_HOLD` in Shopify with zero fulfillments, while AutoDS shows it
delivered on 11 Nov 2026 under tracking `GTTYM3757315078TT`.

That proof is carried in `data/supplier_delivery.json`, keyed by order name, and
is validated before use — a delivered status with no delivery date, a delivery
dated before the order, a missing screenshot or a record with no `recorded_by`
is **rejected rather than quietly filed**. These statements go to a bank.

Back-office lines in a supplier feed ("sent to automation", "status manually
updated to Pending") are kept out of the bank-facing timeline; they describe
your workflow, not the parcel. The unfiltered history stays in the local packet
so you see everything.

---

## What stops it from lying

Every packet is verified before it can be written:

- every money figure, date and tracking number in the generated prose must
  exist in the facts fetched from Shopify or a validated supplier record — a
  number that does not is a **blocking error**, not a warning;
- the prose is scanned for emails, phone numbers and street addresses;
- store policies are quoted verbatim, and a policy still containing placeholder
  text (`$[threshold]`, `[LINK]`) is **dropped rather than quoted**;
- existing evidence text written by a human is flagged before it is replaced,
  and `--keep-existing` protects it outright.

Sentences whose facts are missing are dropped, never filled with something
plausible.

---

## Layout

```
run.py                      entry point
cbauto/
  config.py                 credentials and paths
  shopify.py                GraphQL client, scope + PII error handling
  model.py                  Dispute / OrderFacts / Shipment / EvidenceState
  fetch.py                  disputes, orders, evidence, policies
  supplier.py               AutoDS-style delivery records, validated
  classify.py               the decision engine
  narrative.py              the written response + PII guard
  evidence.py               packet assembly + fact verifier
  files.py                  attachment upload (unverified, see below)
  submit.py                 the write + audit log
  report.py                 console output and packet markdown
  cli.py                    commands
data/supplier_delivery.json supplier delivery proof
data/evidence/              screenshots and documents
out/                        generated packets + audit-log.jsonl
tests/test_pipeline.py      offline tests, no network
```

Credentials come from `Claude Code/halara-pipeline/.env` and are never stored
here. Override with `CELESTE_ENV_FILE`.

Requests identify as `CelesteQAbot` per the workspace rule, so nothing this runs
is counted as a shopper session.

---

## Tests

```powershell
python tests/test_pipeline.py
```

21 tests, stdlib only, no network or credentials. They cover the decision rules,
the PII guard, the fact verifier catching invented numbers, and supplier record
validation.

---

## Attaching the evidence files

Generate them with:

```powershell
python run.py plan --attachments --simulate-evidence --dispute 1227 --mailbox "celestelamourvirtue@gmail.com" --inbound-found 0
```

The admin form keeps its file input inside a shadow root, so an automation
uploader cannot address it, and the "Add files" button opens a native OS picker
that automation cannot drive. `tools/attach-bridge.js` gets around that with a
normal file input in the light DOM: the automation fills it with real File
objects, those same objects are handed to Shopify's own input, and the events a
real file pick fires are dispatched with `composed: true` so they cross the
shadow boundary. The files are genuine; the page's own upload code does the
rest. The script carries the step-by-step procedure.

The form's limits: `.png`, `.jpg` or `.pdf`, 2.5 MB per field, **3.5 MB total
across all four fields**. The generated pack for #1227 came to 0.43 MB.

## Known gap

`cbauto/files.py` uploads an attachment via staged upload + `fileCreate` and
hands the file id to `disputeEvidenceUpdate`. The staged-upload steps are the
standard Admin API flow, but **the final attachment hop has never run against
this account**, because the write scope is missing. Give it one supervised run
before trusting it. If an upload fails, the written text still goes through —
the attachment is never allowed to take the response down with it.
