# V10 Select Offer revision

Replaces only the former `clx-pair__offer` banner with three horizontal radio segments. The user requested the live Grün’s “How many Adults?” interaction, adapted to the existing Celeste BOGO tiers. This revision does not bring back Bundle & Save comparison cards or Gifts Unlocked.

| Choice | Pairs | Offer total |
| --- | ---: | ---: |
| Buy 1 Get 1 Free | 2 | $64.95 |
| Buy 2 Get 2 Free | 4 | $114.95 |
| Buy 3 Get 3 Free | 6 | $159.95 |

Tier 2 is selected initially, matching the previous V10 default. Native radios support arrow keys and a visible keyboard focus ring. Longer labels use two lines within the same pill row. The active mint segment and grey-to-green savings badge follow measured live Grün’s behaviour; Celeste's existing DM Sans is retained.

The user's follow-up simplifies the premade colour selector into **Select Bundle**, with four equal buttons in a single row, short names and colour dots. No helper paragraph or visible long colour lists remain. Preset IDs and exact colour contents are retained; screen-reader labels include the contents, and tapping a preset updates the original pair photos below. Scoped font rules prevent the theme's global Mukta/11.5px span overrides from shrinking the new selector.

Changes remain in theme `147038044211` (UNPUBLISHED), product `8057659490355` (DRAFT), template `square-hero-v10`. V7/V8 and product media were not edited. The original draft-review-only Add to Bag behaviour remains: no real cart or checkout integration is enabled by this change.

Evidence:

- `baseline.json`: fresh pre-change Shopify state.
- `before/`: rollback files for this revision.
- `research/`: live mobile/desktop reference measurements and read-only interaction capture script.
- `deployment-verification.json`: 24 V10 file checksums match; 22 V7 source checksums unchanged.
- `qa_toggle.py` / `qa-summary.json`: bot-labelled responsive and interaction QA. Screenshots are retained locally in ignored `qa/`.

Edit `../src/` and rebuild using `../build.py`. Upload only V10-named files to the existing unpublished theme. Do not publish or modify V7 when revising V10.
