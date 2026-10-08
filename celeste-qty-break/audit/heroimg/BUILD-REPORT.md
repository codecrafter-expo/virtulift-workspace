# Pack-hero image BUILD report (saved by the lead from the agent's reply)

- 24 images (22 packs + 2 Custom Pack tiles) copied from Downloads into the kit's outputs/raw (Downloads untouched).
- Duplicates: 3pack-core "(1)" is byte-identical -> plain file used. UltraSculpt 6pack-black-light: chose the "(1)"
  version (group fills 69% x 52%, in line with the other 6-packs; the plain file's group is only 46% x 33%, ~35% smaller).
  Plain alternative ready at audit/heroimg/alt/clx-pack-us-6pack-black-light.PLAIN.jpg (swap: copy over outputs/tiles
  and `python audit/heroimg/upload_tiles.py --write --replace clx-pack-us-6pack-black-light.jpg`).
- fit_to_site: all 24 -> 1024x1188 (2414:2800 shape), no resize/upscale. One flag (US 6pack staple, ankles at 85.02% vs
  the 85% Customize-band limit = 0.2px rounding; on real tiles the ankles stop 2.6px above the bar on phones, 4.6px desktop) - kept.
- Tiles: 24 JPEGs 600x696, q86, progressive, sRGB, 18-26 KB (504 KB total) in celeste-pack-hero-kit/outputs/tiles/
  (builder: tools/make_tiles.py). Custom Pack tiles cropped from raw so the bag sits 22.5%-75% of the height, clear of
  the live wordmark (13%) and label (86%).
- Upload: 24 NEW assets on dev theme 146164154419 (assets/clx-pack-{us,sc}-{3pack,6pack}-<slug>.jpg, -custom.jpg);
  read-back size + MD5 match; nothing else on the theme changed; CDN 200.
- Patch: audit/patch_v3_images.py (10 edits: img-data, img-js, img-css) - "image" on all 22 default presets by kit job
  order (anchored on whole tier lists), custom_image/custom_image6 per product, custom-tile fallback to DEF, live
  wordmark + "Custom Pack" kept over the photo at 13% / 86% (z-index), wordmark in ink, photo centred, a tile drops
  its photo if one of its colours disappears from the product. Dry run clean (audit/heroimg/dryrun_patch_images.py),
  idempotent, node --check passes; diff audit/heroimg/patch_v3_images.diff.
- Preview (in-browser only): audit/heroimg/preview_{us,sc}_{3pack,6pack}_{m,d}.png, preview_board.png, preview_checks.json.
- Open: one Custom Pack photo serves both tiers (TC has a 6-garment version); wordmark spans ~75% of the tile vs TC's
  logo ~41%; optional ?width=300 on the CDN (8.6 KB vs ~20 KB) not applied.
