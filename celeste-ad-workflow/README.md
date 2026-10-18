# Celeste ad workflow setup

Start with **CELESTE-BRIEF.docx** (editable in Word) or **CELESTE-BRIEF.md**. Mory Keita, CEO; US market; English; purchases; stronger ad ROAS. The planned offer is Buy 1 Get 1 Free: **two pairs for $49.95 with free shipping**, mixing sizes/colors and no additional discounts. The latest user answer removes the earlier $75 shipping minimum for BOGO. Remaining open items say TO CONFIRM.


- `PERFORMANCE-BASELINE.md`: live Meta and Shopify historical baseline, Aug 22–Oct 12, 2026.
- `REMAINING-INPUTS.md`: decisions and missing business facts for Mory to fill in.
- `meta-*-performance.csv`: campaign, ad and daily Meta results; exact aggregate source receipts under `sources/`.

- `WORKFLOW.md`: guide understanding, six formats, Celeste process, installation and technical notes.
- `REVIEW-RESEARCH.md`: complete page-selection coverage, audience findings and evidence limits.
- `product-page-reviews-annotated.csv`: every selected review, original fields and research tags.
- `attachments/client-brief.pdf`: original six-page attachment.
- `attachments/UltraSculpt-PDP-simple-BOGO.pdf`: user's seven-page page/bag mockups; interpreted in `PDF-REFERENCE-NOTES.md` as source material, not deployment instructions.
- `skill-source/create-ads-with-agents/`: exact upstream skill source, installed at `C:\Users\keita\.codex\skills\create-ads-with-agents`.
- `sources/`: original review CSVs, source configuration, exact 300-record selection, analysis and installation/source receipts.
- `setup-state.json`: sequential manual research state; no paid generation authorization.

The setup is complete; actual creative production and final offer configuration are later work. Live store, reviews, review counts, discounts and campaigns were not changed.

## Reproduce the review analysis

From this folder, run these commands in order:

```powershell
python prepare_review_pool.py
node reconstruct_reviews.cjs
python analyze_reviews.py
```

The reconstruction refuses to overwrite an existing selection whose ordered IDs differ. Analysis tags are overlapping keyword matches, not a claim of statistically representative sentiment or testimonial authenticity.

Local article/page snapshots and `.tools/` are ignored by Git. The installed skill has no install hook. Its optional POSIX-only state helper cannot be used unchanged on Windows; this setup uses a manual ledger. Source download links and SHA-256 receipts are retained for verification.

## Guard: run this after ANY ad build

```bash
python celeste-ad-workflow/meta_ad_guard.py
```

Exit 1 means at least one ad will never serve. Read-only, never writes to Meta.
Add `--all` for paused ads, `--adset <id>` to scope it.

It exists because 32 ads sat ACTIVE at zero impressions for 19 hours with no
disapprovals and no issues - every API call had returned 200. **A successful write
is not evidence an ad can serve; only impressions are.** See
[META-MULTI-TEXT-ADS.md](META-MULTI-TEXT-ADS.md) for the full cause and the correct
5-variation shape.
