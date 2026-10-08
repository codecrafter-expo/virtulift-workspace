# Post-run verification + secrets hygiene

## Verify the output actually landed (by arm)
- **Shopify push:** GET the live asset back and md5-compare to what you pushed; open the preview
  theme URL in real Chrome and confirm price, bundle, installments, JSON-LD render.
- **Creative:** file exists in `t4-pipeline/assets/final/`, passed `qc.py` (FTC claims + pHash IP
  similarity ≥16 + vision QC), and the spend ledger matches the DRY-RUN estimate.
- **Klaviyo:** template ids cached in `manifest.json`; flow created as **Draft**; confirm it is NOT
  live unless a human said "set it live."
- **Image factory:** every output is 1200×1600, source untouched, manifest resumable.
- **Meta digest:** a digest actually rendered in-chat (headline + table + recs) and a
  `<run-summary>` was emitted — not a transcript that ends at the discovery call.

## Log every run (one line)
`what changed · canonical path touched · spend · anything left Draft/held · rollback if live`

## Secrets hygiene (a live gap in the audit)
- Real, live-looking keys are sitting in cleartext on the OneDrive-synced tree:
  - `halara-klaviyo-pipeline/.env.example` = a real Klaviyo `pk_…` + Anthropic `sk-ant-…` (it's a
    byte-copy of `.env`, not a placeholder)
  - `BrandSearch-pipeline/.env` = Meta token/secret; `t4-pipeline/.env` = `FAL_KEY`, `ELEVENLABS_API_KEY`
- **Do:** rotate every exposed key; replace `.env.example` with placeholder values only; confirm
  `.gitignore` excludes `.env*`; add OneDrive "don't sync" or move secrets out of the synced tree.
- **Rule going forward:** never commit or sync a real key; `.env.example` holds placeholders only;
  a pre-flight fails if a live-looking key appears in any tracked/synced/example file.
