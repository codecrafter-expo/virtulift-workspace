# Pre-flight auth + inputs checklist

## Verify connector auth (do a cheap read first)
Confirm each connector an arm needs is actually authorized by running a low-cost read. If it errors,
STOP and re-authorize — in claude.ai **Settings → Connectors**, or `/mcp` in Claude Code. Never
proceed on a dead connector (this is exactly what silently broke the Meta digest).

Cheap reads to probe with:
- Shopify → `get-shop-info`
- Windsor.ai → `get_connectors` (confirm the `facebook` connector is present)
- Klaviyo → `get_account_details`
- Supabase → `list_projects`

## Per-arm connectors to confirm live
- **Shopify/PDP:** Shopify · Windsor.ai (`facebook`) · Firecrawl/BrandSearch (competitor capture)
- **BrandSearch creative:** `FAL_KEY` · `ELEVENLABS_API_KEY` · Vertex `celeste-key.json` · Meta Marketing token · Shopify (product tagging)
- **Klaviyo:** `KLAVIYO_API_KEY` live **AND** Klaviyo↔Shopify connected (or trigger metrics like Checkout Started won't resolve)
- **Image factory:** `OPENAI_API_KEY`
- **Meta digest:** Windsor.ai `facebook` connector — the run stalls at discovery if this auth dropped; confirm it returns data end-to-end

## Inputs & stubs — confirm NON-EMPTY before running
Real, canonical targets:
- `Claude Code/halara-pipeline/` (Shopify push harness)
- `halara-klaviyo-pipeline/` (email pipeline)
- `BrandSearch-pipeline/Making Creatives/t4-pipeline/` (creative engine)
- `Claude Code/celeste_bulk_image_agent.py` + `Claude Code/images/` (295 variant folders)

EMPTY stubs — never target these (they look real but hold nothing):
- `celeste-shopify-automation/`
- `BrandSearch-pipeline/Kalodata/`  (real data is in `Making Creatives/analysis/`)
- `Claude Code/celeste_3x4_bulk_agent_pack/`
- `Claude Code/Branding/`
