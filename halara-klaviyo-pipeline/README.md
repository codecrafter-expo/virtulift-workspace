# Halara × Klaviyo — Email Pipeline

Declarative, idempotent pipeline that **generates** every email from a 17-module brand kit,
**pushes** them as Klaviyo templates, and **assembles** the flows headlessly. Built for Claude Code.

## What's here
```
flows/*.yaml            # SOURCE OF TRUTH: intent, delay, modules, offer, copy_brief, seed_copy
modules/kit.html.j2     # 21 Jinja2 macros = the locked brand kit (forest/sage/gold/pink · Oswald/Jost)
modules/_base.html.j2   # head, resets, dark-mode, 600px container
golden_flows/*.json     # flow definitions (triggers + time-delays + send-email actions), {{TPL:..}} slots
pipeline/*.py           # generate · render_qa · push_templates · assemble_flow · klaviyo · claude · manifest · cli
manifest.json           # state: template name->id, by_email, flow ids (seeded with the 4 live cart IDs)
build/                  # rendered HTML output
```

## Getting started
New to Claude Code? See **SETUP.md** for install + run steps (Windows/WSL/macOS).

## Setup
```bash
make install                 # pip deps + playwright chromium
cp .env.example .env         # add KLAVIYO_API_KEY, ANTHROPIC_API_KEY, HALARA_FROM_*
```
The pipeline runs **offline too**: with no `ANTHROPIC_API_KEY` it renders from each email's `seed_copy`;
with no `KLAVIYO_API_KEY` it skips the push. So `make cart` works immediately for local render + QA.

## Run
```bash
make cart        # render + QA + push 4 cart templates (idempotent upsert)
make browse      # 3 browse templates
make welcome     # 8 welcome templates
make all         # everything

# headless flow creation (beta) — creates the flow in DRAFT, nothing sends:
python -m pipeline.cli build --flow abandoned_cart --create-flow
# the single intentional approval step:
python -m pipeline.cli golive --flow abandoned_cart
```

## How it works
1. **Generate** — `claude.py` fills copy slots from the YAML brief (or seed_copy offline).
2. **Render + QA** — Jinja macros assemble the email; `render_qa.qa()` enforces the DoD
   (subject<50, preview≠subject, unsubscribe + manage_preferences tags, mobile media query,
   dark-mode rules, img alt). Build fails on any miss.
3. **Offer doctrine** — `assert_offer_doctrine()` fails the build if any email carries an offer
   without `offer_ok: true` (sanctioned only on welcome E1 + each flow's single last-chance email).
4. **Push** — name-keyed idempotent template upsert; ids cached in `manifest.json` (templates + by_email).
5. **Assemble** — `assemble_flow.py` fills the definition (`{{TPL:..}}` from manifest, metric/list ids
   resolved at runtime), POSTs via the **beta** Flows API (`revision: 2024-10-15.pre`), creates in DRAFT,
   and never deletes a LIVE flow. `golive` flips status after approval.

## Notes / caveats (handled, not yours)
- Flow create is **beta + rate-limited**; the client backs off on 429. Flows can't be *updated* via API,
  so structural changes do **delete-draft-and-recreate** (guarded against live flows).
- The relative `profile_filter` ("no Placed Order since flow start") is the one under-documented block;
  validate its exact keys against the Flows Postman collection on first run, then it's cached.
- CODE/HTML templates (what we push) need **no Klaviyo approval** — only drag-and-drop partner templates do.

## Live cart template IDs (already pushed)
E1 `Yh2Dzf` · E2 `TYSzBb` · E3 `Y5RSHq` · E4 `UHeSB2`


## Flows covered by `make all`
| Flow | Trigger | Emails | Offer |
|---|---|---|---|
| Welcome | Added to List | 8 | E1 10% · E7 15% |
| Abandoned Cart | Checkout Started | 4 | E4 15% COMEBACK15 |
| Browse Abandonment | Viewed Product | 3 | none |
| Post-Purchase | Placed Order | 4 | E4 10% THANKYOU10 |
| Product Review | Fulfilled Order | 2 | E2 10% REVIEW10 |
| Back in Stock | Back in Stock | 2 | none |
| Win-Back / Sunset | Segment (Lapsed) | 4 | E3 15% · E4 20% (sunset) |
| Birthday | Date (birthday) | 2 | 20% BIRTHDAY20 |
| VIP / 2nd Purchase | Segment (VIP) | 3 | E3 15% VIP15 |

**9 flows · 32 emails.** Trigger types supported: metric, list, segment, date.
Add a new flow = drop a `flows/<key>.yaml`, run `make defs`, then `make <target>`.

## Industry Insider rebuild — October 15, 2026

See [the delivery index](industry-insider-20261015/DELIVERY.md) for 49 saved email templates and nine FINAL draft replacement flows. The [visual review](industry-insider-20261015/REVIEW.html), source backups and QA reports are included. Nothing was activated or sent.
