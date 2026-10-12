# celeste-leggings-ad-formats

The **`celeste-leggings-ads`** skill: six ad formats for Celeste L'Amour leggings — three statics
and three videos — with the brand's verified fact ledger, prompt skeletons and hard gates.

Structure adapted from @adilinthewildtempo, *"High-Performing Ads: 6 Formats for E-commerce and
Services"* (higgsfield.ai, 2026-10-03), a teardown of ~10,000 e-commerce ads. The formats and the
prompt architecture come from there; the facts, the claims ledger and the eight gates are Celeste's.

## Layout

| File | What it holds |
|---|---|
| `SKILL.md` | The workflow, the eight gates, the six formats, the test-and-scale loop |
| `references/facts-ledger.md` | Verified products, prices, colourways, sizes, offer, shipping — and the query to re-verify them |
| `references/claims-ledger.md` | What may and may not appear on a Celeste ad, and why |
| `references/static-formats.md` | Formats 1–3 with prompt templates and the PROOF check |
| `references/video-formats.md` | Formats 4–6 with prompt templates, the post pass and the pre-ship checklist |
| `references/prompt-architecture.md` | The 14-block video prompt skeleton and the static layout method |

## Canonical path and install

**This folder is canonical.** The skill is loaded from the personal skills directory, so a copy
lives there too. After editing anything here, re-sync:

```bash
rm -rf "$HOME/.claude/skills/celeste-leggings-ads" && cp -r celeste-leggings-ad-formats "$HOME/.claude/skills/celeste-leggings-ads"
```

Edit here, never there — the installed copy is a build artefact.

## The gates, in one line each

| | |
|---|---|
| **G1** | Leggings in frame 0; fit turn by 3s; never face-first |
| **G2** | No review counts, no "most popular", no "free exchanges", no body claims |
| **G3** | Read the live offer from the Function — discount listings don't show B2G1F |
| **G4** | A Celeste watermark isn't ownership; rights per creator; no third-party logo |
| **G5** | No paid traffic to an out-of-stock PDP |
| **G6** | Never publish unasked — stage it, send the preview, wait |
| **G7** | Storefront scripts identify as `CelesteQAbot`; exclude Bronx sessions |
| **G8** | Shopify beats the brief, and say so |

## Related

- `fal-video-prompting` — model choice, reference-token syntax, negative prompts
- `celeste-ops-preflight` — the run/spend/publish guardrail
- `pdp-gallery-teardown` — competitor gallery → shot list, upstream of format 1
