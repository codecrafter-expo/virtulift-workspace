"""Analyze the exact page-selected review corpus; no network or storefront writes."""
from pathlib import Path
import collections
import csv
import datetime
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT / 'sources/product-page-reviews.json').read_text(encoding='utf-8'))
assert len(rows) == 300 and len({r['review_id'] for r in rows}) == 300
patterns = {
    'pockets_phone_storage': r'pocket|phone|keys',
    'softness_comfort': r'soft|comfy|comfort|second skin|without feeling tight|without squeezing',
    'fit_shaping': r'fit|flatter|sculpt|smooth everything|compression|snatch|hug|curves|muffin',
    'waistband_stays_put': r'waistband|waist actually stays|roll down|stayed put|didn.t budge',
    'exercise': r'gym|yoga|pilates|5k|10-mile|crossfit|spin class|weightlifting|hiking|workout',
    'daily_life_travel': r'errands|coffee|work and|travel|flight|everyday|lounging|kids|shift',
    'wash_durability': r'wash|pill|fad[ei]|keep their shape',
    'repeat_purchase_color': r'second pair|fourth pair|four\b|every color|every single color|backup pair|repurchase|bought more',
    'unsupported_fleece': r'fleece|lined',
    'unsupported_scrunch': r'scrunch',
    'needs_test_opacity': r'squat.proof|squat.test|opaque|see.through',
}
counts = collections.Counter()
records = []
for r in rows:
    text = r['review_title'] + ' ' + r['review_body']
    tags = [key for key, pattern in patterns.items() if re.search(pattern, text, re.I)]
    counts.update(tags)
    records.append({**r, 'research_tags': '; '.join(tags), 'evidence_scope': 'category_pool_displayed_on_product_page', 'testimonial_status': 'provenance_not_independently_verified'})
with (ROOT / 'product-page-reviews-annotated.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
dates = [datetime.datetime.strptime(r['review_date'], '%m/%d/%Y').date().isoformat() for r in rows]
stats = {
    'captured_date': '2026-10-12', 'page_selected_reviews': len(rows),
    'source_pool_records': 4000, 'displayed_rating': 4.6, 'displayed_count': 10837,
    'selected_rating_distribution': dict(collections.Counter(r['rating'] for r in rows)),
    'selected_fit_distribution': dict(collections.Counter(r['fit_value'] for r in rows)),
    'selected_date_range': [min(dates), max(dates)],
    'unique_bodies': len({r['review_body'] for r in rows}),
    'theme_record_counts': dict(counts),
    'method': 'Overlapping case-insensitive keyword matches in title plus body, not survey prevalence or independent proof.',
    'selected_ids_sha256': hashlib.sha256('\n'.join(r['review_id'] for r in rows).encode()).hexdigest(),
}
(ROOT / 'sources/review-analysis.json').write_text(json.dumps(stats, indent=2), encoding='utf-8')
print(json.dumps(stats, indent=2))
