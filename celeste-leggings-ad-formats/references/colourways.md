# Colourways — what the page actually offers

Refreshed **2026-10-14** from the LIVE product page, not from the variant payload
and not from a preview theme.

## The six the page offers

These are the only colours a customer can pick. Any ad showing a colour outside
this list is advertising something the store will not sell them.

| # | Colour | Reads as |
|---|---|---|
| 1 | **Black** | true black |
| 2 | **Hot Fudge** | deep dark chocolate brown, warm |
| 3 | **Volcanic Ash** | dark slate navy-teal |
| 4 | **Carbon** | mid charcoal grey |
| 5 | **Evening Red** | deep dark red, burgundy-leaning |
| 6 | **Grass Grey Green** | muted sage |

Hot Fudge is the page's own default selection.

## The trap this file exists to prevent

**The variant payload lists 29 colours. The page offers 6.**

`/products/<handle>.js` returns every colour the product has ever carried —
Almond Milk, Tibetan Red, Majolica Blue, Pink Power, Fusion Coral and 24 others,
all reporting `available: true`. None of them are selectable on the page.

Reading the payload and believing it put a pale cream legging into two finished
ads. Almond Milk is in the payload, is marked in stock, and is not on the page.

**Check the rendered page, not the API.** The reliable test is which colour names
appear in the page's *visible text*:

```js
// in the browser, on the live product page
const all = [...];                    // the 29 from the payload
all.filter(c => document.body.innerText.includes(c));
// -> the 6 that are really offered
```

A payload-only check reports all 29. A visible-text check reports the 6.

## Two more corrections from the same pass

- **Compare-at is $59.95**, not $59.99. Confirmed in the variant data and in the
  rendered page, which shows $59.95 and $49.95 and no $59.99 anywhere. An offer
  card had been shipped carrying the wrong figure.
- **Do not use the preview theme** for this. `?preview_theme_id=146337497139`
  now returns a Shopify error page; the live URL is the source of truth.

## Reference photographs

The real product photo per colour is the safest way to pin a colour in a prompt —
a name alone let "Almond Milk" render as optic white. Variant images:

```js
// from the payload
const seen = {};
for (const v of d.variants)
  if (!seen[v.option1] && v.featured_image) seen[v.option1] = v.featured_image.src;
```

Uploaded as generation references so far:

| Colour | Higgsfield reference |
|---|---|
| Hot Fudge | `b4cdb7d2-5f8c-4208-ae44-ec5bd80ddbe3` |
| Almond Milk | `113ea2a1-abb9-442c-bb98-e5d96eda3213` — kept for provenance; **not offered, do not use in ads** |

## Other page facts confirmed in the same fetch

- Price **$49.95**, compare-at **$59.95**
- Lengths: 7/8 and Full
- Sizes: XS – XXL (six, not five — `references/landing-page.md` says XS–XL)
- Aggregate rating shown: 4.6 from 10,837 reviews
