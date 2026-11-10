# V10 benefit and control polish

Only four V10 theme files changed in unpublished theme 147038044211. No product, shared icon, gallery, pricing, V7/V8 or live-theme changes.

- Pair controls: remove white circular backgrounds, shadows and borders; use 14px light chevrons with 1.5px strokes. Retain 40x44px targets, keyboard focus indication and the existing swipe/navigation implementation.
- Compare Length: match Size Chart's computed Mukta stack, 14px size, 400 weight, 23.1px line height and #333 color.
- Benefits: Sculpt & Squat-Proof (waist/shrink), Super Soft & Opaque (feather), Deep Pockets (phone), Fits Every Body (ruler). Reuse existing Lucide line icons with the original #009370 color.

Verified at 320px, 393px and 1440px with CelesteQAbot and cart/checkout writes blocked. Two benefits per row; each label is one line. Font sizes are 14px desktop, 13px mobile, and 11.5px at narrow 320px widths. Exact label text, computed type/color equality, icon color, 14px chevrons and no horizontal overflow passed. Main gallery metadata/order/URLs and thumbnails match the existing 62-image baseline at 393px and 1440px. Visually inspected mobile/desktop benefits, pair cards and length controls. Promotional overlays were hidden only in the QA browser for screenshots.

All four uploaded checksums match the generated build; the other 22 V10 files retain their prior checksums. Local screenshots and measurements are in ignored qa/polish. Rollback source: prior commit 6e6b707f. No JavaScript changed, so the prior arrow/swipe interaction checks remain applicable.
