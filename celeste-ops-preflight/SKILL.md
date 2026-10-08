---
name: celeste-ops-preflight
description: >
  Operating guardrail plus pre-flight and post-run verification for Mory's Celeste L'Amour /
  Virtulift workflows. Use BEFORE running, shipping, pushing, deploying, launching, generating,
  syncing, or spending on ANY arm — Shopify/PDP, BrandSearch creative, Klaviyo email flows, the
  bulk image factory, the weekly Meta ads digest, or TikTok Shop — and whenever choosing between
  Cowork and Claude Code. It locks the canonical (most-updated) file path, routes the task to the
  right environment, verifies connector auth is live, checks secrets hygiene, catches empty stubs,
  enforces DRY-RUN cost and tracking gates before any ad/creative spend, and runs output
  verification (byte / visual / draft checks) after. Trigger on "run / ship / push / deploy /
  launch / generate / sync / pre-flight / is this ready / what am I missing" for the Celeste stack.
---

# Celeste / Virtulift Ops Pre-Flight & Verification

A guardrail wrapper for Mory's Celeste L'Amour operation. Run it BEFORE and AFTER any workflow arm
so the recurring mistakes from the 2026-07 audit stop repeating: editing a superseded or empty-stub
file, running in the wrong environment, hitting a dead connector, leaking secrets, spending before
tracking is verified, or leaving outputs half-finished.

## When to use
Trigger before running / shipping / pushing / deploying / launching / generating / syncing /
spending on any arm (Shopify/PDP · BrandSearch creative · Klaviyo · image factory · Meta digest ·
TikTok Shop), when the user asks "is this ready / what am I missing / pre-flight this," or when
deciding Cowork vs Claude Code.

## Protocol — run in order; STOP for a go/no-go before the RUN step
1. **Lock the canonical path** — confirm the exact current file/folder for this arm; never edit a
   superseded or empty-stub copy. → `reference/arm-gotchas.md`
2. **Route the environment** — Cowork vs Claude Code for this task type. → `reference/environment-routing.md`
3. **Verify auth** — do a cheap read on every connector this arm needs; if it errors, STOP and
   re-authorize. → `reference/preflight-checklist.md`
4. **Check inputs & stubs** — required inputs exist and are non-empty. → `reference/preflight-checklist.md`
5. **Secrets check** — no live keys in synced/tracked files or in `.env.example`. → `reference/verification-and-secrets.md`
6. **Gates** — for any ad/creative spend: DRY-RUN → state the cost → get an explicit human
   "confirm"; before any paid push: verify the pixel/conversion tracking is live.
7. **Run.**
8. **Verify output** — arm-specific byte / visual / draft / logged checks. → `reference/verification-and-secrets.md`
9. **Log** — one line: what changed, canonical path touched, spend, and anything left as Draft/held.

## What a pre-flight returns
A short **GO / NO-GO** with: canonical path locked, environment chosen, each connector OK or blocked,
gates cleared, and any blocker to fix first. Then wait for confirmation before RUN.

## House rules (always true here)
- Filesystem / git / deploy / browser-capture → **Claude Code**. Research / docs / reports / MCP
  reads+writes → **Cowork**. (OneDrive sandbox blocks git, rmdir, Playwright, large writes.)
- **Nothing paid or published auto-fires.** A human confirms every spend and every go-live.
- **Byte-verify** Shopify theme pushes (md5); verify live pages in **real Chrome, not curl**.
- **Klaviyo flows create as Draft only**; go-live is a separate, explicit step.
- If you touched a live/paid/store-wide surface, say so in the log and name the rollback.

## Companion assets
- The forensic map of every arm: `Celeste-Operating-Console.html` (on the Desktop).
- The reusable audit prompt: `Virtulift-Workflow-Audit-MASTER-PROMPT.md`.
- Best paired with the **n8n MCP** so the control plane can actually run these on a schedule.
