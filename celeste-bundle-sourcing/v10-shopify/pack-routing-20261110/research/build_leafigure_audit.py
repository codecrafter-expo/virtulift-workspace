"""Normalize the read-only Leafigure observations; no network or store mutations."""
from pathlib import Path
from datetime import datetime, timezone
import json
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
family = json.loads((HERE / 'leafigure-two-family.json').read_text(encoding='utf-8'))
children = json.loads((HERE / 'leafigure-two-children.json').read_text(encoding='utf-8'))
soup = BeautifulSoup((HERE / 'leafigure-two-family.html').read_text(encoding='utf-8'), 'html.parser')
chart = soup.select_one('#a-popover-sizeGuide')
chart_rows = [[cell.get_text(' ', strip=True).replace('\xa0', ' ') for cell in row.select('th,td')]
              for row in chart.select('tr')]
presets = []
names = {
    'two-1': ('Everyday', ['Black', 'Navy Blue'], ['Black', 'Carbon']),
    'two-2': ('All Black', ['Black', 'Black'], ['Black', 'Black']),
    'two-3': ('Soft Mix', ['Black', 'Grey'], ['Black', 'Volcanic Ash']),
    'two-4': ('Earth Mix', ['Black', 'Army Green'], ['Black', 'Grass Grey Green']),
}
for pid, (label, colors, store_colors) in names.items():
    variants = []
    for child in children:
        if child['expected']['preset_id'] != pid:
            continue
        dims = child['expected']['dimensions']
        selected = {item['id'].replace('inline-twister-row-', ''): item.get('label', '')
                    for item in child.get('selected', [])}
        visible_verified = (selected.get('fit_type') == 'Fit Type: ' + dims[0]
                            and selected.get('size_name') == 'Size: ' + dims[1]
                            and selected.get('color_name') == 'Color: ' + dims[2])
        assert child['current_child_verified'] and visible_verified, child['asin']
        variants.append({
            'supplier_size': dims[1],
            'supplier_fit_type': dims[0],
            'supplier_color_label': dims[2],
            'supplier_child_asin': child['asin'],
            'supplier_url': 'https://www.amazon.com/dp/' + child['asin'] + '?th=1&psc=1',
            'supplier_quantity': 1,
            'garments_per_supplier_unit': 2,
            'observed_pack_price_usd': float(child['price'].replace('$', '').replace(',', '')),
            'observed_availability': child.get('availability', '').strip(),
            'selected_labels_verified': visible_verified,
            'captured_at_utc': child['captured_at_utc'],
            'html_sha256': child['html_sha256'],
        })
    assert len(variants) == 3
    presets.append({
        'preset_id': pid, 'preset_label': label,
        'supplier_colors_in_pack': colors,
        'existing_store_palette_candidate': store_colors,
        'existing_store_palette_note': 'Names are a proposed crosswalk only. Supplier Navy Blue/Grey/Army Green are not verified colorimetric matches to Carbon/Volcanic Ash/Grass Grey Green product photos.',
        'color_combination_change_required': False,
        'variants': variants,
    })

audit = {
    'verified_at_utc': datetime.now(timezone.utc).isoformat(),
    'status': 'current_user_selected_two_pack_supplier',
    'supersedes': 'two-pack.json (SINOPHANT historical source audit)',
    'source': 'https://www.amazon.com/Leafigure-Leggings-Pockets-Waisted-Control/dp/B0D6B1PGNH?th=1&psc=1',
    'mutations': 'None. Amazon read-only page loads; no Shopify/AutoDS/account/cart/order changes.',
    'supplier': 'Leafigure',
    'supplier_parent_asin_from_details': 'B0DJ4N6D76',
    'reference_child_asin': 'B0D6B1PGNH',
    'supplier_pack_quantity': 1,
    'garments_per_pack': 2,
    'current_supplier_sizes': ['Small-Medium', 'Large-X-Large', 'XX-Large'],
    'fit_type_to_route': 'Regular',
    'other_family_fit_type_not_mapped': 'Capri',
    'fabric': {'product_details': '92% Polyester, 8% Elastane', 'brand_comparison_table': '92% Polyester, 8% Spandex'},
    'construction': {'side_pockets': 2, 'high_waist': True, 'advertised_waistband_inches': 5, 'evidence': 'SIDE POCKET and HIGH WAIST feature bullets; two visible pocketed garments in primary image.'},
    'length': {
        'supplier_variant_label': 'Regular',
        'supplier_comparison_label': 'Ankle',
        'supplier_subtitle': 'Ankle-Length Full Cut',
        'size_chart_inseam_inches': {'Small-Medium': [26, 26.5], 'Large-X-Large': [26, 26.5], 'XX-Large': [26, 26.5]},
        'separate_7_8_and_full_length_variants_verified': False,
        'note': 'Do not map storefront 7/8 and Full Length as separate supplier products. Regular is the only audited fit type; Capri is a different family option.',
    },
    'supplier_size_chart': {
        'label': 'US Regular',
        'raw_headers': chart_rows[0],
        'raw_rows': chart_rows[1:],
        'note': 'Amazon table has repeated Hip headings; raw source retained without relabeling ambiguous columns.',
        'clear_measurements_inches': [
            {'supplier_size': 'Small-Medium', 'brand_label': 'S-M', 'waist': [24, 28], 'hip_first_column': [32, 37], 'inseam': [26, 26.5]},
            {'supplier_size': 'Large-X-Large', 'brand_label': 'L-XL', 'waist': [29, 32], 'hip_first_column': [37, 41], 'inseam': [26, 26.5]},
            {'supplier_size': 'XX-Large', 'brand_label': 'XXL', 'waist': [32, 38], 'hip_first_column': [41, 45], 'inseam': [26, 26.5]},
        ],
    },
    'presets': presets,
    'missing_combinations': [],
    'routing_contract': {
        'order_line_quantity': 1,
        'fixed_pack_only': True,
        'one_size_for_entire_pack': True,
        'route_key': ['preset_id', 'supplier_size', 'supplier_fit_type'],
        'exact_child_asin_required': True,
        'never_use_parent_asin_as_buy_id': True,
        'custom_colors_or_mixed_sizes_eligible': False,
    },
    'ready_for_automatic_fulfillment': False,
    'limits': [
        'Twelve exact child catalog mappings and observed availability verified; no AutoDS import, connection, monitoring, auto-order, purchase or end-to-end fulfillment test was performed.',
        'Observed stock and prices are browser-session snapshots, not destination-specific price/shipping/tax guarantees. Shipping destination shown was The Bronx 10462.',
        'Only combined Small-Medium, Large-X-Large and XX-Large are exposed. Do not invent distinct XS, S, M, L, XL, 3XL or 4XL supplier variants. Storefront labels need an explicit honest size crosswalk and supplier sizing.',
        'Source Regular / Ankle with 26-26.5 inch chart inseam does not establish separate 7/8 and Full Length choices.',
        'Exact color-combination labels match desired presets, but storefront shade photos, cut and fabric parity with Leafigure are not physically verified.',
    ],
    'evidence_files': ['leafigure-two-family.json', 'leafigure-two-children.json', 'leafigure-two-targets.json', 'leafigure-two-main.png', 'leafigure-two-family.html'],
}
(HERE / 'leafigure-two-pack.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8', newline='\n')

lines = [
    '# V10 Leafigure pocketed two-pack audit - 10 November 2026',
    '',
    'This is the replacement two-pack supplier selected by the user. It supersedes the historical SINOPHANT audit in `two-pack.json` / `two-pack.md`.',
    '',
    'All four desired color combinations exist in all three supplier sizes. All 12 child pages were opened individually and their visible color, size and Regular selection matched the catalog. Each showed **In Stock** in the observed browser session. No Shopify or AutoDS state changed.',
    '',
    '| V10 preset | Exact supplier color | Small-Medium | Large-X-Large | XX-Large | Observed price for one two-pack |',
    '|---|---|---|---|---|---|',
]
for preset in presets:
    variant = preset['variants']
    links = ['[' + v['supplier_child_asin'] + '](' + v['supplier_url'] + ')' for v in variant]
    prices = '/'.join('$' + format(v['observed_pack_price_usd'], '.2f') for v in variant)
    lines.append('| ' + preset['preset_id'] + ' ' + preset['preset_label'] + ' | ' + variant[0]['supplier_color_label'] + ' | ' + ' | '.join(links) + ' | ' + prices + ' (S-M / L-XL / XXL) |')
lines += [
    '',
    'One supplier unit is **two leggings**. Use **one Shopify order line, quantity 1**, tied to the exact child ASIN for the pack color and supplier size. Both garments are the same supplier size. The generic details ASIN `B0DJ4N6D76` is a family identifier, not the orderable child Buy ID.',
    '',
    '## Product and fit evidence',
    '',
    '- Product title: Leafigure 2-Pack High Waist Leggings with Pockets for Women.',
    '- Two side pockets are explicitly advertised and visible in the primary image.',
    '- Fabric: 92% polyester, 8% elastane (the brand comparison table calls the same share spandex).',
    '- Regular style, Ankle length in the brand comparison table. Subtitle says Ankle-Length Full Cut. Route Regular only; Capri is a separate option.',
    '- Supplier size-chart inseam: 26-26.5 inches for all three sizes. No separate 7/8 and Full Length variants were established.',
    '- Machine wash, imported, elastic waistband; feature copy advertises a 5-inch high waistband.',
    '',
    '| Supplier size | Supplier chart brand label | Waist (in) | Hip, first chart column (in) | Inseam (in) |',
    '|---|---|---|---|---|',
    '| Small-Medium | S-M | 24-28 | 32-37 | 26-26.5 |',
    '| Large-X-Large | L-XL | 29-32 | 37-41 | 26-26.5 |',
    '| XX-Large | XXL | 32-38 | 41-45 | 26-26.5 |',
    '',
    'The raw Amazon table repeats Hip headings; ambiguous extra columns are preserved in JSON without reinterpretation. S/M and L/XL are combined supplier sizes, not separately verified garments. XS, 3XL and 4XL were not exposed.',
    '',
    '## Color and operational limits',
    '',
    'No preset color-combination changes are required. Existing store color-name candidates are Navy Blue -> Carbon, Grey -> Volcanic Ash and Army Green -> Grass Grey Green. These are proposed name crosswalks only, not proof that the shade, fabric or silhouette shown in the current store photos is identical.',
    '',
    'The mapping is suitable for preparing fixed-pack routes. It is **not yet an activated or end-to-end tested AutoDS fulfillment connection**. Custom colors or mixed sizes cannot be sent to a fixed two-pack Buy ID. Customer-address availability, final shipping, taxes and seller must be checked at fulfillment; observed destination was The Bronx 10462.',
    '',
    'Evidence: `leafigure-two-family.json`, `leafigure-two-children.json`, `leafigure-two-targets.json`, `leafigure-two-main.png`, and the captured source HTML. JSON contains capture times and per-page SHA-256 hashes.',
]
(HERE / 'leafigure-two-pack.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')

old = HERE / 'two-pack.json'
historical = json.loads(old.read_text(encoding='utf-8'))
historical['status'] = 'superseded_historical_supplier'
historical['superseded_by'] = 'leafigure-two-pack.json'
historical['superseded_reason'] = 'User replaced SINOPHANT two-pack source with Leafigure pocketed B0D6B1PGNH.'
old.write_text(json.dumps(historical, indent=2) + '\n', encoding='utf-8', newline='\n')
old_md = HERE / 'two-pack.md'
text = old_md.read_text(encoding='utf-8')
notice = '> SUPERSEDED: Historical SINOPHANT audit only. The user-selected replacement is documented in [leafigure-two-pack.md](leafigure-two-pack.md). Do not use these Buy IDs for the current two-pack routing.\n\n'
if not text.startswith('> SUPERSEDED:'):
    old_md.write_text(notice + text, encoding='utf-8', newline='\n')
print('Saved Leafigure audit with 4 presets / 12 verified child ASINs. Marked prior source historical.')
