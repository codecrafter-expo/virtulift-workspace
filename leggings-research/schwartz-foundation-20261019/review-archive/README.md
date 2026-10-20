# Observed Amazon review archive

Internal research archive of 725 unique review IDs recovered from root CUA outputs and assigned collector B saved browser captures. This is a record of observed reviews, not a claim to have scraped every review on Amazon.

Run `node wave-3/archive-observed-reviews.mjs` from the research folder to refresh it after additional browser reads. The script performs no network access and does not read any other transcript. It deduplicates by review ID, retains multiple observations, and cross-checks the current ledger and original inspection manifest.

- `review-index.json`: navigation index, coverage and source identity.
- `reviews/`: normalized review bodies, metadata, media elements/URLs, and provenance.
- `source-excerpts/`: exact review-only output excerpts, never account/navigation/cart UI.
- `capture-log.json`: timestamp, tool call, transcript line, and output item.
- `missing-prior-review-ids.json`: prior IDs without a recoverable body.

Images and videos are tracked only where an element or URL was observed. Browser-downloaded media are copied into media/ and verified by content signature and SHA-256 hash. See media-download-manifest.json for saved, observed-only, and failed status. No customer media visual content is inspected by this script, and duplicate thumbnail URLs do not establish unique media counts. International reviews remain tagged by their displayed country and are separate from the United States research sample.

A displayed verified-purchase badge is captured metadata, not independent authentication. An apparently complete visible body may still differ from a review after expansion or from a later edit. Public reports should use brief paraphrases and source links, not republish this archive.
