#!/usr/bin/env python
"""Merge every cached raw API response into library.json in ONE pass.

mass_fetch.py writes raw responses only. Merging inline would rewrite a
100MB+ library.json once per request - O(n^2). This replicates library.merge's
per-record semantics exactly (same fields, same provenance and observation
history, same preservation of prior classifications) but writes once.
"""
import os, sys, glob, html, json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import library  # noqa: E402

ROOT = str(library.ROOT)
ads = library.read(library.ROOT / 'library.json', {})
before = len(ads)
files = sorted(glob.glob(os.path.join(ROOT, 'raw', 'api', '*.json')))
print('raw response files: %d | library before: %d' % (len(files), before), flush=True)

for i, f in enumerate(files, 1):
    try:
        with open(f, encoding='utf-8-sig') as fh:
            response = json.load(fh)
    except Exception as e:
        print('  skip %s (%s)' % (os.path.basename(f), type(e).__name__))
        continue
    provenance = os.path.relpath(f, ROOT).replace(os.sep, '/')
    observed = (response.get('metadata') or {}).get('processed_at')
    for source in response.get('data', []):
        if not isinstance(source, dict) or not source.get('id'):
            continue
        key = str(source['id'])
        previous = ads.get(key, {})
        refs = previous.get('source_files', [])
        if provenance not in refs:
            refs.append(provenance)
        snapshots = previous.get('observations', [])
        snapshot = {'processed_at': observed, 'running_duration': source.get('running_duration'),
                    'live': source.get('live'), 'started_running': source.get('started_running'),
                    'source_file': provenance}
        if snapshot not in snapshots:
            snapshots.append(snapshot)
        ads[key] = {**previous, 'id': key, 'advertiser': source.get('name'),
                    'brand': library.alias(source.get('name') or 'Unknown'),
                    'source': source,
                    'primary_text_raw': source.get('description'),
                    'primary_text_display': html.unescape(source.get('description') or ''),
                    'headline_raw': source.get('headline'),
                    'link_description': None,
                    'link_description_status': 'not available in observed API schema',
                    'source_files': refs, 'observations': snapshots,
                    'classification': previous.get('classification',
                                                   {'status': 'unreviewed', 'primary_format': None,
                                                    'secondary_tags': []}),
                    'leggings_relevance': previous.get('leggings_relevance', 'unreviewed'),
                    'profitability': 'unknown; no conversion or spend data'}
    if i % 250 == 0:
        print('  %d/%d files, library=%d' % (i, len(files), len(ads)), flush=True)

library.write(library.ROOT / 'library.json', ads)
print('DONE library: %d -> %d (+%d)' % (before, len(ads), len(ads) - before))
