"""Rebuild the local merged pool from the two captured CSV sources, without network."""
import csv
import io
import json
from pathlib import Path

root = Path(__file__).resolve().parent
rows = []
for name in ('reviews-batch-1.csv', 'reviews-batch-2.csv'):
    text = (root / 'sources' / name).read_text(encoding='utf-8-sig')
    rows.extend(csv.DictReader(io.StringIO(text)))
assert len(rows) == 4000
assert len({r['review_id'] for r in rows}) == 4000
(root / 'sources/reviews-pool.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Prepared {len(rows)} source records.')
