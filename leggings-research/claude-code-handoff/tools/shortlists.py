#!/usr/bin/env python
"""Build the two priority shortlists and the full retained reference set.

Rules enforced here, not left to judgement:
  * one brand may appear at most once inside each 15-ad set;
  * a set is never padded -- if fewer than 15 qualify, the shortfall is stated
    and the remainder is left empty rather than filled with weaker formats;
  * cross-set brand overlap is computed and disclosed;
  * ranking is evidence first (recorded run duration), then reviewer confidence,
    then whether it was confirmed at full size. Run duration is a longevity
    proxy only -- never spend, ROAS, purchases or profit.

Everything reviewed and eligible is retained in `reference-set.json`, including
creatives that did not make a top 15. That is deliberate: the user asked for the
whole aggregated set, not just the winners.
"""
import json, os, sys, collections, datetime, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from integrate import canon, collect, unit_map, FORMATS  # noqa: E402

ROOT = os.path.dirname(HERE)
COORD = os.path.join(ROOT, 'work', 'coordinator')
CONF = {'high': 3, 'medium': 2, 'low': 1, None: 0}


def rank_key(row):
    return (-(row['days_recorded'] or 0), -CONF.get(row.get('confidence'), 0),
            0 if row.get('reviewed_full_size') else 1, row['code'])


def rows_for(fmt, entries, units, strict_only=True):
    out = []
    for code, e in entries.items():
        if e.get('primary_format') != fmt or not e.get('leggings'):
            continue
        u = units.get(code)
        if not u:
            continue
        brand = canon(e.get('brand_verified')) or canon(u.get('brand'))
        if not brand:
            continue
        if strict_only and e.get('confidence') == 'low':
            continue
        out.append({
            'code': code, 'brand': brand, 'id': u['id'], 'ad_id': u.get('ad_id'),
            'advertiser_page': u.get('advertiser'), 'api_brand_id': u.get('brand_id'),
            'foreplay_url': u.get('foreplay_url'), 'link_url': u.get('link_url'),
            'local_image': u.get('image'), 'media_sha256': u.get('sha256'),
            'duplicate_group': u.get('dup_group'), 'same_file_ad_ids': u.get('dup_ids'),
            'days_recorded': u.get('days'), 'live': u.get('live'),
            'started_running': u.get('started'), 'display_format': u.get('fmt'),
            'primary_text_raw': u.get('primary'), 'headline_raw': u.get('headline'),
            'link_description': None,
            'link_description_status': 'not available in observed API schema',
            'cta': u.get('cta'),
            'visible_text_ocr': e.get('visible_text_ocr'),
            'primary_format': fmt, 'format_name': FORMATS.get(fmt),
            'secondary_tags': e.get('secondary_tags', []),
            'why_this_format': e.get('why'),
            'confidence': e.get('confidence'),
            'reviewed_full_size': e.get('reviewed_full_size'),
            'reviewer': e.get('reviewer'), 'review_date': e.get('review_date'),
            'evidence_label': 'longevity-based candidate',
            'claim_limitations': (
                'Recorded run duration and live flag only. No spend, ROAS, purchase, CPA or '
                'delivery-continuity data exists for this ad. Any review count, rating, customer '
                'number or endorsement visible in the creative is that advertiser\'s own source '
                'claim, independently unverified, and is never a claim Celeste may make.'),
        })
    out.sort(key=rank_key)
    return out


def pick_unique(rows, n=15):
    chosen, seen, bench = [], set(), []
    for r in rows:
        if len(chosen) < n and r['brand'] not in seen:
            seen.add(r['brand'])
            chosen.append(r)
        else:
            bench.append(r)
    return chosen, bench


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target', type=int, default=15)
    a = ap.parse_args()
    entries, rejections, sources = collect()
    units = unit_map()

    hero_all = rows_for('05', entries, units)
    feat_all = rows_for('01', entries, units)
    sp_all = rows_for('13', entries, units)
    hero, hero_bench = pick_unique(hero_all, a.target)
    feat, feat_bench = pick_unique(feat_all, a.target)
    sp, sp_bench = pick_unique(sp_all, a.target)

    hb = set(r['brand'] for r in hero)
    sb = set(r['brand'] for r in sp)
    overlap = sorted(hb & sb)

    # Disclosed reserve: creatives where aggregate social proof is a LEADING but
    # not sole device. These are Combination by the strict rule, and are offered
    # separately rather than used to pad the 13 set.
    reserve = []
    for code, e in entries.items():
        if e.get('primary_format') == '13' or not e.get('leggings'):
            continue
        tags = ' '.join(str(t) for t in (e.get('secondary_tags') or [])).lower()
        if '13' in tags or 'social proof' in tags or 'aggregate' in tags or 'trustpilot' in tags:
            u = units.get(code)
            if not u:
                continue
            brand = canon(e.get('brand_verified')) or canon(u.get('brand'))
            if not brand:
                continue
            reserve.append({'code': code, 'brand': brand, 'id': u['id'],
                            'local_image': u.get('image'),
                            'primary_format': e.get('primary_format'),
                            'format_name': FORMATS.get(e.get('primary_format') or ''),
                            'secondary_tags': e.get('secondary_tags', []),
                            'days_recorded': u.get('days'), 'live': u.get('live'),
                            'started_running': u.get('started'),
                            'headline_raw': u.get('headline'),
                            'primary_text_raw': u.get('primary'),
                            'foreplay_url': u.get('foreplay_url'),
                            'why_not_strict_13': e.get('why'),
                            'claim_warning': e.get('claim_warning'),
                            'reviewer': e.get('reviewer'),
                            'evidence_label': 'longevity-based candidate'})
    seen_r, reserve_unique = set(), []
    reserve.sort(key=lambda r: -(r['days_recorded'] or 0))
    for r in reserve:
        if r['brand'] not in seen_r:
            seen_r.add(r['brand'])
            reserve_unique.append(r)

    # everything eligible, by format -- the full retained set
    ref = collections.defaultdict(list)
    brands_all = set()
    for code, e in entries.items():
        if not e.get('leggings'):
            continue
        u = units.get(code)
        if not u:
            continue
        brand = canon(e.get('brand_verified')) or canon(u.get('brand'))
        if brand:
            brands_all.add(brand)
        f = e.get('primary_format') or 'unclassified'
        ref[f].append({'code': code, 'brand': brand, 'id': u['id'],
                       'local_image': u.get('image'), 'days_recorded': u.get('days'),
                       'live': u.get('live'), 'started_running': u.get('started'),
                       'headline_raw': u.get('headline'), 'primary_text_raw': u.get('primary'),
                       'foreplay_url': u.get('foreplay_url'), 'link_url': u.get('link_url'),
                       'secondary_tags': e.get('secondary_tags', []),
                       'why_this_format': e.get('why'), 'confidence': e.get('confidence'),
                       'reviewer': e.get('reviewer'),
                       'evidence_label': 'longevity-based candidate'})
    for f in ref:
        ref[f].sort(key=lambda r: -(r['days_recorded'] or 0))

    out = {
        'built_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'sources': sources,
        'target_per_set': a.target,
        'product_hero_05': {
            'qualified_unique_brands': len(hero),
            'shortfall': max(0, a.target - len(hero)),
            'selected': hero,
            'additional_qualifying_not_selected_one_per_brand_rule': len(hero_bench),
        },
        'features_benefits_01': {
            'qualified_unique_brands': len(feat),
            'shortfall': max(0, a.target - len(feat)),
            'selected': feat,
            'additional_qualifying_not_selected_one_per_brand_rule': len(feat_bench),
        },
        'social_proof_13': {
            'qualified_unique_brands': len(sp),
            'shortfall': max(0, a.target - len(sp)),
            'selected': sp,
            'additional_qualifying_not_selected_one_per_brand_rule': len(sp_bench),
        },
        'social_proof_reserve_disclosed_as_combination': {
            'note': 'Aggregate social proof is a leading device here but shares the frame with '
                    'other mechanisms, so these are Combination under the strict rule. Offered as '
                    'recreatable references, NOT counted toward the 15.',
            'unique_brands': len(reserve_unique),
            'entries': reserve_unique,
            'total_including_same_brand_variants': len(reserve),
        },
        'cross_set_brand_overlap': overlap,
        'distinct_brands_across_both_sets': len(hb | sb),
        'reference_set_counts': dict((f, len(v)) for f, v in sorted(ref.items())),
        'distinct_brands_with_eligible_creative': len(brands_all),
    }
    os.makedirs(COORD, exist_ok=True)
    json.dump(out, open(os.path.join(COORD, 'final-shortlists.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    json.dump({'built_at': out['built_at'], 'by_format': ref,
               'brands': sorted(brands_all)},
              open(os.path.join(COORD, 'reference-set.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)

    print('reviewed entries:', len(entries), '| rejections:', len(rejections))
    print('distinct brands with an eligible leggings creative:', len(brands_all))
    print('05 hero  : %d unique brands selected (shortfall %d), %d further qualifying held back'
          % (len(hero), out['product_hero_05']['shortfall'], len(hero_bench)))
    print('13 social: %d unique brands selected (shortfall %d), %d further qualifying held back'
          % (len(sp), out['social_proof_13']['shortfall'], len(sp_bench)))
    print('01 feats : %d unique brands selected (shortfall %d), %d further qualifying held back'
          % (len(feat), out['features_benefits_01']['shortfall'], len(feat_bench)))
    print('13 reserve (disclosed Combination): %d unique brands, %d total'
          % (len(reserve_unique), len(reserve)))
    print('cross-set overlap:', overlap or 'none')
    print('reference set by format:', out['reference_set_counts'])


if __name__ == '__main__':
    main()
