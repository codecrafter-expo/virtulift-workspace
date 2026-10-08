---
name: build-flows
description: Build the Halara Klaviyo email pipeline — regenerate flow definitions, then render + QA + push templates for one or all flows. Use when asked to build, render, or push the email flows. Never sets a flow live.
---

# /build-flows

Run the pipeline end-to-end. Steps:

1. If `.env` is missing, copy `.env.example` to `.env` and tell me to add keys (then continue offline).
2. Ensure deps: if imports fail, create `.venv` and `pip install jinja2 pyyaml requests anthropic typer`.
3. `python -m pipeline.build_definitions`
4. Build flows:
   - If I named a flow, build just that one: `python -m pipeline.cli build --flow <key>`
   - Otherwise build all 9: welcome, abandoned_cart, browse_abandon, post_purchase,
     product_review, back_in_stock, winback, birthday, vip.
5. Report a compact summary: each flow's doctrine result, QA pass/fail, and number of templates pushed
   (with a key present) or "offline render only" (without). List any failures with the exact error.

Constraints:
- Do NOT pass `--create-flow` or `--set-live` here. This command only renders, QA's, and pushes templates.
- Do not print API keys or account data.
