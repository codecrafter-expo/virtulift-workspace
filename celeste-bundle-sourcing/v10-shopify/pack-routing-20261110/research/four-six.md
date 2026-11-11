# Four- and six-pack supplier audit - 10 November 2026

Fresh rendered Amazon pages confirmed all eight presets and all 44 size-specific child ASINs in their current catalogs. Eight example children were opened individually. Other sizes were catalog-verified, not individually checked for stock or delivery. No Shopify or AutoDS mapping was installed.

| Offer | V10 preset | Supplier composition | Example child | Sizes | Selected example price |
|---|---|---|---|---|---|
| 4-pack | All Black | 4 Packs - Black/Black/Black/Black | [B0H98NXG6R](https://www.amazon.com/dp/B0H98NXG6R?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large | $24.99 |
| 4-pack | Everyday | 4 Packs - Black/Grey/Navy/Wine | [B0H98PL5LQ](https://www.amazon.com/dp/B0H98PL5LQ?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large | $19.99 |
| 4-pack | Cool Mix | 4 Packs - Black/Grey/Navy/Army Green | [B0H98NVNVP](https://www.amazon.com/dp/B0H98NVNVP?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large | $24.99 |
| 4-pack | Rich Mix | 4 Packs - Black/Navy/Brown/Wine | [B0HKMVL47L](https://www.amazon.com/dp/B0HKMVL47L?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large | $24.99 |
| 6-pack | All Black | Black,black,black,black,black,black | [B0DHG8X7K4](https://www.amazon.com/dp/B0DHG8X7K4?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large / 3X-Large | $41.39 |
| 6-pack | Dark Mix | Black,black,black,gray,navy,brown | [B0F1D3MWZM](https://www.amazon.com/dp/B0F1D3MWZM?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large / 3X-Large | $41.39 |
| 6-pack | Core Mix | Black,black,gray,gray,navy,navy | [B0F1CXR8RN](https://www.amazon.com/dp/B0F1CXR8RN?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large / 3X-Large | $41.39 |
| 6-pack | All Colours | Black,gray,navy,burgundy,army Green,brown | [B0DHGBBJSZ](https://www.amazon.com/dp/B0DHGBBJSZ?th=1&psc=1) | Small / Medium / Large / X-Large / XX-Large / 3X-Large | $35.99 |

These example links open Large for four-packs and X-Large for six-packs. Use `four-six.json` -> `presets[].children[]` for the exact selected-size child URL.

- One supplier pack per whole offer: buy quantity **1**, never 4 or 6. A dedicated Shopify pack variant must carry the whole pack price; six separate component cart lines cannot be fixed just by changing AutoDS links.
- Four-packs offer S through 2XL; six-packs S through 3XL. Neither offers XS or 4XL. No selectable length is present: 7/8 and precise Full Length equivalence are not established.
- Rich Mix four-pack Large has December 12-27 delivery, fastest December 10-24, in the observed Bronx 10462 context. Other example children showed November delivery. Recheck the real customer destination.
- All packs use one shared size. A changed color composition or mixed sizes must not route to the original preset pack.
- Current supplier fabric is 78% polyester/22% spandex. Both have side pockets; four-pack also describes an inner waistband pocket. They are different brands from SINOPHANT and exact Celeste fit/shade/construction equivalence remains unverified.
- The original six-pack ASIN B0F1D3NGD9 is a 3 Black + Gray + Brown + Cassis XL mix despite the URL slug. The All Colours XL child is B0DHGBBJSZ.
- The LZYVOO page repeats inconsistent 4-pack/3-pack feature copy even though its title/selector identify six. Do not reuse that bullet as a claim.
- Public listing prices exclude destination-specific tax/shipping and are not landed COG. No purchase was made.
