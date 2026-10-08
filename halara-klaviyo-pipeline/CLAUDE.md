# Celeste L'Amour × Klaviyo Email Pipeline — project memory

You (Claude Code) operate this repo for me. It generates Celeste L'Amour (shapewear, bodysuits,
waist trainers & activewear) email templates from a brand module kit, pushes them to Klaviyo, and
creates lifecycle flows — repeatably and idempotently. (The repo folder + the `HALARA_FROM_*` env-var
names are legacy; the brand is Celeste L'Amour everywhere it reaches a recipient.)

## Golden rules (do not break)
1. **Never set a flow live unless I explicitly say "go live" / "set live" in my message.**
   Default to creating flows in **Draft**. The go-live step is mine, on purpose.
2. **Offer doctrine:** an email may carry a discount only if its YAML has `offer_ok: true`.
   Never add an offer to a mid-funnel email. `make`/build will fail if this is violated — keep it that way.
3. **Brand is Celeste L'Amour, palette locked:** forest #0F3F1C · sage #7FAE7D · gold #F4D24B ·
   pink #E87AA8 · cream #F5F5F2; Oswald (display) + Jost (body). Edit copy in `flows/*.yaml`, not the
   macros, unless I ask. No "Halara" in any email/template/flow name — `links.yaml` + macros are Celeste.
4. **Don't print my API keys** or paste account data into the chat. Manifest stores IDs only.

## How it's wired
- `links.yaml` — **source of truth for every embedded URL** (real, verified celestelamour.com
  collection/product/page links + socials). `render_qa` injects these into every macro; a flow's
  `seed_copy`/`by_module` may override a CTA href, but **never to a dead link** — `render_qa.qa()`
  fails the build if any rendered `href` isn't celestelamour.com, an allow-listed social domain, or a
  Klaviyo Liquid tag (`{% unsubscribe %}` / `{% manage_preferences %}` / `{{ event.* }}`). Dynamic CTAs
  resolve by module `mode`: `viewed`→`{{ event.URL }}`, `cart`→`{{ event.extra.checkout_url }}`, else a
  real collection fallback (`defaults.shop_url`). Keep links real — update `links.yaml`, not the macros.
  `links.yaml` also holds the `images:` block — real Shopify-CDN product/collection assets (jpg/png only,
  never webp; `&width=600` for email weight). `qa()` likewise fails the build on any `<img src>` that isn't
  a `cdn.shopify.com`/`celestelamour.com` asset or a Liquid var, so no `via.placeholder` image can ship.
- `flows/<key>.yaml` — source of truth per flow (trigger, emails: delay/intent/offer/modules/seed_copy).
- `modules/kit.html.j2` — 21 Jinja2 macros (the locked kit) + `_base.html.j2`.
- `golden_flows/<key>.definition.json` — DERIVED from YAML by `pipeline/build_definitions.py`.
- `pipeline/*.py` — generate (copy) · render_qa (assemble + lint) · push_templates · assemble_flow (beta flow create) · klaviyo · claude · manifest · cli.
- `manifest.json` — name→template_id, by_email, flow ids (seeded with 4 live cart IDs).
- 9 flows / 32 emails: welcome, abandoned_cart, browse_abandon, post_purchase, product_review,
  back_in_stock, winback, birthday, vip.

## Environment
- Python only (no Make/WSL needed). If deps are missing, create `.venv` and
  `pip install jinja2 pyyaml requests anthropic typer`.
- Keys live in `.env` (`KLAVIYO_API_KEY`, `ANTHROPIC_API_KEY`, `HALARA_FROM_EMAIL`, `HALARA_FROM_LABEL`).
  With no Klaviyo key the build runs **offline** (render + QA, skips push). With no Anthropic key,
  copy falls back to each email's `seed_copy`.

## Canonical commands
```bash
python -m pipeline.build_definitions                      # regenerate flow definitions from YAML
python -m pipeline.cli build --flow <key>                 # render + QA + push (push auto-skips w/o key)
python -m pipeline.cli build --flow <key> --no-push       # offline render + QA only
python -m pipeline.cli build --flow <key> --create-flow   # also create the flow in Klaviyo (DRAFT)
python -m pipeline.cli golive --flow <key>                # set live — ONLY when I explicitly ask
```
Flow keys: welcome · abandoned_cart · browse_abandon · post_purchase · product_review ·
back_in_stock · winback · birthday · vip.

## Default workflow when I say "build everything" / "run the pipeline"
1. `python -m pipeline.build_definitions`
2. For each of the 9 flows: `python -m pipeline.cli build --flow <key>`
3. Report: per-flow doctrine result, QA pass/fail, template IDs pushed (count, not keys), and where build HTML landed.
4. Do **not** create or set live any flow unless I asked. If I asked to create, use `--create-flow` (Draft) and report the flow IDs.

## Adding a flow
Drop a new `flows/<key>.yaml` (copy an existing one), run `python -m pipeline.build_definitions`,
then `python -m pipeline.cli build --flow <key>`. No code changes needed.

## Offer doctrine, corrected 2026-09-20 (customer-journey audit)
Only **WELCOME15** exists in Shopify. COMEBACK15, THANKYOU10, REVIEW10, BIRTHDAY20, COMEBACK15WB, LASTCALL20 and
VIP15 do **not** — an email that prints one sends the shopper to a checkout error. Before adding any `offer:` block,
check the code with `codeDiscountNodeByCode` in Shopify admin, or leave the email offer-free.

What was corrected in these sources (live emails were fixed separately as library copies — see
`Gym Shark/celeste-pdp-build/journey-audit/klaviyo/`):
- `modules/kit.html.j2`: announcement "Complimentary shipping on orders $79+" → "Free shipping on US orders $75+";
  trust icons "Fast & free shipping" → "Free shipping over $75" and "Free returns & exchanges" → "30-day returns"
  (there are no exchanges, and returns are not free); shipping block "On orders $79+" → "On orders $75+";
  offer-card defaults: code COMEBACK15 → WELCOME15, and the expiry line now only renders when a flow sets one;
  cross-sell defaults now point at live products with "Shop now" instead of a hard-coded $39.95.
- `links.yaml`: featured products renamed/repriced to the live catalogue (UltraSculpt™ Everyday Legging $44.95,
  UltraSculpt™ Lace Flare $49.95); `classic_scrunch` repointed — its old URL 301s to the home page.
- `flows/abandoned_cart.yaml`, `flows/abandoned_cart_added.yaml`: E4 is offer-free (no COMEBACK15, no 24-hour
  expiry, no "Buy 2 get 3 free" banner); $79 → $75 everywhere.
- `flows/post_purchase.yaml`: E4 offer-free (no THANKYOU10).
- `flows/welcome.yaml`: no "expires in 10 days" / "48 hours" claims (WELCOME15 has no end date), no "Up to 50% off"
  banner.
Still carrying non-existent codes and untouched on purpose: `flows/product_review.yaml` (REVIEW10 — review emails
are the user's), `flows/birthday.yaml`, `flows/winback.yaml`, `flows/vip.yaml` (not live).
Shipping truth: free **Economy** shipping over $75 (US). Returns: 30 days, unworn, with tags; no exchanges.
