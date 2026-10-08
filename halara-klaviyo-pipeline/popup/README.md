# Celeste L'Amour signup popup (Alo-style)

Mobile-first email capture popup copying Alo's "Stay in the Know" layout:
full-bleed model photo, bottom-anchored white text stack, style-preference
radios, black CONTINUE button, fine-print legal.

## Files

| File | Purpose |
|---|---|
| `celeste-signup-popup.html` | Standalone preview. **DRY RUN by default** — logs the Klaviyo payload to console instead of subscribing. Open with `?live=1` to actually subscribe. |
| `celeste-signup-popup.liquid` | Production Shopify snippet with trigger + suppression logic. Install steps are in the file header. **Installing it is the human-gated go-live step.** |

## Wiring

- Klaviyo account: Celeste L'Amour (`RwqmDP` — public API key, safe to embed)
- Target list: `R7g5UR` ("Email List", single opt-in)
- Endpoint: `POST https://a.klaviyo.com/client/subscriptions/` (client API, revision 2024-10-15)
- Style preference radio → profile property `Style Preference` (Leggings / Dresses & Sets / Everything)
- `custom_source: "Mobile Signup Popup"` for attribution in Klaviyo

## Background image

Custom shot (two models, pink activewear, tennis court), uploaded to the
store's Files CDN on 2026-08-23 from `Downloads\leggings-mobile-portrait-800x1400.jpg`:
`https://cdn.shopify.com/s/files/1/0670/5181/4963/files/celeste-popup-tennis-pink.jpg`
(Shopify file id `gid://shopify/MediaImage/28776962195507`.)
Swap by replacing the one `url(...)` in the CSS. Pick images without
baked-in infographic text (most PDP images have text — check first).

## Behavior (snippet)

- Shows once after 4.5s; full-screen on mobile, centered 420px card on desktop
- Dismiss → suppressed 30 days; subscribe → 180 days (localStorage)
- Skipped in theme editor and with `?no_popup=1`
- ESC / backdrop click / ✕ all dismiss

## Before go-live checklist

1. Preview theme link on a real phone (not just devtools)
2. Confirm the 15% offer actually exists (welcome flow / discount code) — the
   popup promises "15% off your next order"; there is currently no verified
   welcome flow sending that code (see arm-gotchas: welcome flow not built)
3. Confirm /policies/terms-of-service and /policies/privacy-policy exist
4. Test one real signup with a burner email → check profile lands in
   list R7g5UR with `Style Preference` set
