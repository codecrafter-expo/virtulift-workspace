# Resume here — paused 2026-10-11

## Do this first when you come back

1. **Rotate the Foreplay API key.** It was pasted into chat, so it is in the transcript and
   `history.jsonl` permanently. It currently lives only in `claude-code-handoff/.env`
   (gitignored, verified with `git check-ignore`; it is in no committed file and no log).
   After rotating, update `.env` and nothing else needs to change.
2. Check credits before any fetch: **7,924 of 10,000 remained at pause.**
3. Run `python tools/wave2_slice.py --workers 4`, then dispatch four workers on
   `work/wave2/BRIEF.md`. That brief is written and ready.

## State of the work

### Budget

| | |
|---|---|
| Credits at start | 10,000 |
| Spent | ~2,076 |
| **Remaining at pause** | **7,924** |

Spend breakdown: 1 auth probe · 25 calibration · 73 brand-id resolution · ~1,973 brand ad fetches ·
~4 on free/404 endpoint probes.

### Two API facts that must not be relearned the expensive way

- **`/api/discovery/ads` silently ignores the `query` term.** The echoed `filters` never contain it.
  A leggings query returned SilkSilky pyjamas, sneakers and an air purifier. This is why the original
  cache is full of AARP, Beto O'Rourke, Atlassian and RSPB ads. **Never spend on keyword ad search.**
- **`/api/discovery/brands?query=<name>` DOES honour the query**, ~1 credit per brand returned.
  `/api/brand/getBrandsByDomain?domain=<host>` also works. Resolve ids there, then use
  `/api/brand/getAdsByBrandId`. That is the only precise way to spend.
- `/api/board/ads?board_id=<id>` exists but returns 0 for a board owned by someone else, so the
  shared `#clothing` board (103 ads) is not reachable by API. Its grid is virtualised and would not
  render in the browser pane either. **Still unharvested — see Open threads.**

### Library

| | |
|---|---|
| Records at session start | 1,750 |
| Records now | 3,718 |
| Records with local media | **3,718 of 3,718 — every record now has a picture** |
| Media files on disk | ~1,700+ unique |
| Brands fetched this session | 56 new |

### Review completed (wave 1) — 1,008 visual units

| Lane | Units | Eligible | Rejected |
|---|---|---|---|
| Agent A | 283 | 131 | 152 |
| Agent B | 283 | 196 | 87 |
| Agent C | 283 | 137 | 146 |
| Coordinator (back-filled media) | 159 | 128 | 31 |

Outputs: `work/agent-{A,B,C}/classifications.json` + `report.md`,
`work/coordinator/classifications.json`.

### Review NOT started (wave 2)

~1,943 new records from 56 brands. `tools/wave2.py` was mid-run at pause — it downloads media,
indexes unreviewed records as `W0001+`, and builds contact sheets. **Re-run it; it is resumable**
(`work/wave2/media.json` is its checkpoint). Then slice and dispatch.

## The finding that shapes the deliverable

**Format 13 Social proof is nearly absent from everything reviewed so far.** Across 1,008 units,
four independent reviewers found strict matches for only **two brands**:

- **LSKD** `rH92FTxnsdtJYixxmGlk` — "13,000+ 5 STARS" in the largest type on the frame. Textbook.
- **Ionix Labs** `U0436` — "★★★★★ 4.9 Rating | 150,000+ Reviews" at headline level.

The checkpoint's claim of 3 strict matches does not survive review: Ionix Labs `Zeue6ppFY03jB78nhxdz`
and Cellumove `xu5HAwEzIS2xonk3lGis` are both **14 Combination**, and the Cellumove creative never
shows the leggings at all (the model holds a sealed poly bag). Details in
`work/coordinator/checkpoint-qa.md`.

Wave 2 is the last chance to find 13 more unique-brand format-13 references. If it does not produce
them, **report the real number and a clearly marked reserve — do not pad the set.**

Product hero (05) is healthy: 13 of the checkpoint's 15 confirmed, plus strong new candidates
including Calzedonia, Sand Cloud, DHVANI, Go Colors, LSKD and FIERCEPULSE.

## Open threads

- [ ] Wave-2 download/index/sheets → slice → 4 workers → integrate.
- [ ] The shared `#clothing` board (103 ads, Oner Active seen in it) is still unharvested. Options:
      ask the user to export it from Foreplay, or screenshot-scroll it manually in the pane.
- [ ] Run `tools/integrate.py all` once wave 2 lands: merges every classification into
      `library.json`, writes `work/coordinator/coverage-matrix.{json,md}` and `FINAL_GALLERY.html`.
- [ ] Build the final two shortlists with the one-brand-per-set rule, plus the full retained
      reference set (the user wants everything reviewed kept, not just the top 15s).
- [ ] FIGS should be relabelled 07 Product drop, not 05. FunAvocado's brand identity is unverified.
- [ ] Brand consolidations to apply: `Joan` → Fanka (same brand_id), `Cellumove Fitwear` → Cellumove,
      `22 Things You Need To Own` / `22 Words Presents` → one publisher, not a brand.
      See `work/coordinator/brand-verification.md`.

## Method rule that must survive the pause

Eligibility is decided **from the pixels only** — never from brand, category, headline or copy.
Evidence and the defect this corrected are in `work/coordinator/eligibility-method.md`.
