# Dog Muscle Arms product page
Original-content page in the Celeste store. Draft theme 148418756659, draft product 8187171143731, template `product.gym-dog`.
- Tiers are variants (Single / Duo / Trio), so no discount is involved. "Save" is always measured against the real single price.
- The star row only renders from `reviews.rating` / `reviews.rating_count`. Never hardcode a count.
- Unanswered rows show a "Needs supplier details" note on draft themes and are hidden on the live one.
- `python push.py` pushes `theme/` and refuses the live theme. `python qa.py <url> <out>` checks three widths.
- Draft products do not render on a draft theme, so QA uses a stand-in product with `?view=gym-dog`.
