# Celeste ad workflow setup

Start with **CELESTE-BRIEF.docx** (editable in Word) or **CELESTE-BRIEF.md**. Known facts are prefilled and open items say TO CONFIRM. The requested offer is Buy 1 Get 1 Free. Customers may mix sizes/colors; shipping is free at $75 or more; no additional discounts apply. The two-pair price and remaining eligibility details are still open.

- `WORKFLOW.md`: guide understanding, six formats, Celeste process, installation and technical notes.
- `REVIEW-RESEARCH.md`: complete page-selection coverage, audience findings and evidence limits.
- `product-page-reviews-annotated.csv`: every selected review, original fields and research tags.
- `attachments/client-brief.pdf`: original six-page attachment.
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
