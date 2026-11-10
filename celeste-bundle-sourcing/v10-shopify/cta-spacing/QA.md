# V10 delivery spacing and subtitle

Updated only the unpublished V10 palette and template in theme `147038044211`.

- Changed the subtitle to: “A soft, high waisted fit that moves with you.”
- Reduced the delivery-divider-to-CTA gap from 34px to 12px. The previous 18px ETA margin and 16px purchase block padding stacked together; an empty hidden delivery-note margin also needed to remain hidden after the ETA margin was removed.
- Kept the delivery strip's internal padding, CTA dimensions, trust statements, prices and product gallery unchanged.
- Live draft checks at 320px, 393px and 1440px confirm a 12px gap, no horizontal page overflow, exact subtitle copy and trust statements below the button.
- Main gallery image and thumbnail metadata/order match the saved baseline at 393px and 1440px.
- Bot-labelled browser checks blocked cart writes and checkout navigation. Promotional overlays and Shopify preview chrome were dismissed or hidden only within QA.
- Admin readback confirms all 26 V10 file hashes match the build manifest, with just two remote files changed. The theme remains unpublished.

Run `python celeste-bundle-sourcing/v10-shopify/cta-spacing/check_spacing.py final` to repeat the read-only layout check. Screenshots are stored under the ignored `qa/cta-spacing/` folder.
