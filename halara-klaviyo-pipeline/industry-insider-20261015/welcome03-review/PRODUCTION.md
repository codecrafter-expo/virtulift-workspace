# Welcome 03 — review draft

Saved standalone Klaviyo template: **UG8vLe**. No flow attachment, activation, or send. Subject: **In their own words.** Primary destination: the user-selected UltraSculpt BOGO page. Two pairs $49.95, with free shipping on this offer. Full mobile review: `REVIEW.html`.

## Source and editorial decisions

The user explicitly instructed use of the saved CSV after the import/product-mapping limitations were explained. Source: `celeste-ad-workflow/sources/reviews-batch-2.csv`. Of 172 image-bearing rows, 150 remained after excluding explicit fleece/scrunch/squat/medical terms from candidate titles and bodies. All 150 attachments were inspected in contact sheets; selected files were also opened individually. This is visual source selection, not independent authentication of the reviews, buyers, exact SKU, or reviewer identity.

Three selected records retain their original attached URLs and star values: Soraya W. (5), Imani D. (4), S. King (4). Original bodies, exact excerpts, source handles, IDs and photo dimensions are in `selected-reviews.json`. Two quotations are marked Excerpt; the third begins with an ellipsis because it begins within a sentence. No rewritten testimonial, invented endorsement, verified-buyer badge or aggregate rating/count is included. Review headings are editorial summaries, not extra customer quotations.

Rejected image types included studio/product photography mislabeled as reviewer attachments, mismatched colors, packaging, obvious unrelated garments/patterns, and irrelevant objects. The supplied rows are category imports with blank product IDs. The email labels the quotes as selected store reviews, not authenticated UltraSculpt purchasers. Actual identity and exact-product attribution remain unverified. Review photos display at 176px width, below original 188–208px widths, without AI upscaling, body/face edits, or altered context.

## Generated product artwork

One new image was generated with the built-in image-generation tool using four inspected gallery references: Carbon rear view, Hot Fudge front view, waistband detail and pocket detail. The generated square still life shows two folded pairs on cream, without people or text. Visual review confirmed two distinct garments, matching Carbon/Hot Fudge palette, high-rise waistbands and side pockets. It is a styled product reconstruction, not customer evidence or a technical product photograph.

Master: `assets/two-pair-still-life.png`. Original generation file: `C:/Users/keita/.codex/generated_images/01a14086-8130-78a2-b387-fe5d22b8c836/exec-ac3cf736-d4be-4ec1-8b79-c11bf5c5e1c1.png`. Uploaded to Klaviyo's asset library; permanent asset URL, image ID and content hash in `image-receipt.json`. The artwork appears outside the review cards. The other large image is existing Evening Red product photography, explicitly labeled separately.

Production prompt follows the approved G01 specification in `../welcome03-plan/IMAGE-PROMPTS.md`: exact four product references; square cream-surface top-down still life; exactly two distinct Carbon and Hot Fudge pairs; soft daylight, natural folds, visible waistbands/pockets, accurate seams/hem/material; no added features, logos, props, people, claims or text. `generation-prompt.txt` preserves the exact submitted wording.

## Build and checks

`build_welcome.py` builds responsive HTML, live-text quotes, offer/CTA, plain text, creative metadata and mobile/desktop review wrapper. `save_draft.py` creates or updates only the exact-name standalone review template and renders through Klaviyo. `verify_review.py` reads back HTML/plain text, checks public destination links using CelesteQAbot, and downloads the official opening preview. It never changes flow status.

QA reports are saved separately. Browser and Klaviyo checks do not establish inbox-client compatibility, offer redemption in checkout, review authenticity, or permission provenance. No claims of competitor conversion performance are made. Email 3 remains the current review; no work started on Email 4.

Official Klaviyo upload documentation consulted: https://developers.klaviyo.com/en/reference/upload_image_from_file
