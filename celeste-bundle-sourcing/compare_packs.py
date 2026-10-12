"""Export dated pack comparisons. Benchmarks are not exact product substitutions."""
import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def compare():
    data = json.loads((ROOT / "pack-observations-2026-10-12.json").read_text())
    records = []
    summaries = []
    for brand in ("valandy", "leafigure", "diravo"):
        product = data[brand]
        local = []
        for size, asin, quotes in product["rows"]:
            assert len(quotes) == len(product["colors"])
            singles = min(Decimal(str(q)) for q in quotes[:4]) if brand == "valandy" else None
            black_single = Decimal(str(quotes[0])) if brand == "valandy" else None
            for color, raw in zip(product["colors"], quotes):
                count = (3 if color.startswith("3 Pack") else 5 if color.startswith("5 Pack") else 1) if brand == "valandy" else 3 if brand == "leafigure" else 5
                if count == 1:
                    continue
                price = Decimal(str(raw))
                n = Decimal(count)
                row = dict(brand=brand, size=size, color_assortment=color, pack_count=count,
                           pack_item_usd=str(price), unit_item_usd=str((price/n).quantize(Decimal('.0001'))),
                           source_size_page_url=f"https://www.amazon.com/dp/{asin}?th=1&psc=1",
                           unit_under_10=price <= 10*n,
                           savings_vs_6_99_singles=str(n*Decimal('6.99')-price),
                           savings_vs_7_99_singles=str(n*Decimal('7.99')-price),
                           shipping='Not included; see source-specific conditional delivery notes',
                           exact_fulfillment_approved=False)
                if singles is not None:
                    row['same_listing_cheapest_single_usd'] = str(singles)
                    row['savings_vs_cheapest_listed_single_repeated'] = str(n*singles-price)
                    row['comparison_scope'] = 'Same-listing price benchmark; mixed-pack colors mostly lack standalone offers'
                    if color in ('3 Packs-black*3', '5 Packs-black*5'):
                        row['matching_black_single_usd'] = str(black_single)
                        row['matching_black_item_savings'] = str(n*black_single-price)
                else:
                    row['comparison_scope'] = 'Cross-product benchmark only; exact single-product equivalence unverified'
                records.append(row)
                local.append(row)
        summaries.append(dict(brand=brand, size_bands=len(product['rows']), pack_combinations=len(local),
                              under_10=sum(r['unit_under_10'] for r in local),
                              cheaper_than_6_99=sum(Decimal(r['savings_vs_6_99_singles']) > 0 for r in local),
                              cheaper_than_7_99=sum(Decimal(r['savings_vs_7_99_singles']) > 0 for r in local),
                              cheaper_than_own_cheapest_single=(sum(Decimal(r['savings_vs_cheapest_listed_single_repeated']) > 0 for r in local) if brand == 'valandy' else None)))
    fields = list(dict.fromkeys(k for row in records for k in row))
    with (ROOT / 'pack-comparisons.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    result = dict(checked_date=data['checked_date'], comparison_basis='Item prices only, equal weight per listed size/assortment; not sales weighted or all customer baskets', summaries=summaries)
    (ROOT / 'pack-comparison-summary.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    compare()
