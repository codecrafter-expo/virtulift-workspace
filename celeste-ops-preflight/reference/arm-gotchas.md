# Per-arm gotchas — canonical path · what always breaks · the check

Distilled from the 2026-07 forensic audit. For each arm: where the current work lives, the failure
that recurs, and the one check that prevents it.

## 1 · Shopify / PDP
- **Canonical:** `Claude Code/halara-pipeline/push_pdp_section_live.py` (+ `CHEATSHEET.md`, `build_pdp_metafields.py`). The theme snapshot in `celeste-shopify-theme/` is a reference, not the edit surface.
- **Breaks:** base64 theme transfers corrupt bytes; templates reject a section that doesn't exist yet; headless capture gets Cloudflare 429/500.
- **Check:** md5-verify every pushed file; push the **section before its template**; verify the preview theme in **real headed Chrome**, not curl. Ignore the empty `celeste-shopify-automation/`.

## 2 · BrandSearch creative
- **Canonical:** `BrandSearch-pipeline/Making Creatives/t4-pipeline/` (`_fal.py`, `multimodel_run.py`, `qc.py`). Competitor data in `analysis/…`, NOT the empty `Kalodata/`.
- **Breaks:** fal spend on wrong per-model args; vision-QC silently passing (stale Google creds); TikTok `creator.video.write` scope is an eligibility wall.
- **Check:** always **DRY-RUN → state cost → human confirm** before spend; ensure `qc.py` forces `celeste-key.json`; for TikTok use native **Shoppable Videos**, not the write API.

## 3 · Klaviyo email
- **Canonical:** `halara-klaviyo-pipeline/` (NOT `Claude Code/halara-pipeline/`, which is the Shopify pipeline — the names collide).
- **Breaks:** Flows BETA API can't update + rate-limits; trigger metrics don't resolve unless Klaviyo↔Shopify is connected; 4 flows (welcome/winback/birthday/vip) still have no flow; birthday date-trigger schema unverified.
- **Check:** create flows as **Draft only**; go-live is a separate explicit `golive`; confirm Shopify↔Klaviyo before assembling; treat delete-and-recreate as the only "update."

## 4 · Bulk image factory
- **Canonical:** `Claude Code/celeste_bulk_image_agent.py` + `config/celeste_image_factory.yml`. The named `celeste_3x4_bulk_agent_pack/` and `Branding/` folders are empty.
- **Breaks:** overwriting source images; non-3:4 output.
- **Check:** idempotent run, **never overwrite source**, validate 1200×1600 (`--mode validate-3x4`) + `qc-vision`.

## 5 · Weekly Meta digest
- **Canonical:** scheduled task `C:\Users\keita\Claude\Scheduled\weekly-meta-ads-digest\SKILL.md` (Mon 08:07).
- **Breaks:** runs appear to stall at the Windsor.ai discovery call — likely `facebook` auth dropping; empty/dormant account produces junk.
- **Check:** watch one run finish end-to-end; re-auth Windsor if it stalls; keep the "no spend → one-line dormant" branch.

## Cross-cutting
- The Meta account is **dormant with a broken pixel** — fixing conversion tracking is upstream of all paid spend.
- The Shopify catalog is **not sync-ready** (1 Active, rest Drafts + duplicates) — clean before any TikTok Shop sync.
