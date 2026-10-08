# Environment routing — Cowork vs Claude Code

The OneDrive-synced Cowork sandbox blocks `git init`, `rmdir`, Playwright/Chromium egress, and
large/locked writes. That single fact caused several audit roadblocks. Route by task type:

## Use CLAUDE CODE (real filesystem + real network)
- git, repo work, folder reorg / `rmdir`
- deploys (Vercel, Render) and CLI theme pushes (`push_*_live.py`)
- Playwright / headed Chrome / scraping past Cloudflare bot walls
- anything writing many files or needing unrestricted internet

## Use COWORK (fast, MCP-native, safe)
- research, competitor/PDP analysis, docs, spreadsheets, reports
- connector reads+writes via MCP (Shopify, Windsor.ai, Klaviyo)
- drafting prompts, dashboards, and running this pre-flight

## By arm
| Arm | Task | Environment |
|---|---|---|
| Shopify/PDP | live theme push (`push_pdp_section_live.py`) | Claude Code |
| Shopify/PDP | funnel diagnosis + report | Cowork (MCP + docx/xlsx) |
| BrandSearch | creative gen, Kalodata scrape, QC | Claude Code |
| Klaviyo | `/build-flows`, `/ship-flow`, `run.ps1` | Claude Code |
| Klaviyo | read metrics / list state | Cowork (Klaviyo MCP) |
| Image factory | `celeste_bulk_image_agent.py` | Claude Code (Python + OpenAI) |
| Meta digest | scheduled weekly pull | Cowork (Windsor.ai MCP) |
| Dashboard | edit + `vercel` deploy | Claude Code |

## Handoff tip
Cowork cannot see Claude Code's outputs unless they're written to a shared folder. Pass results by
writing a file to the Desktop (or a repo the other side can read), not by assuming shared state.
