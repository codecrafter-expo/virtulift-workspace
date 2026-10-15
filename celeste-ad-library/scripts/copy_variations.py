"""Resolve individually reviewed cross-ad selections from the current Foreplay copy.

Primary text is reused verbatim, including whitespace and Unicode emphasis. Only
offer headlines and product-proof descriptions use reviewed alternative wording.
"""
from copy import deepcopy
import hashlib
import json
import unicodedata


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def variations(selection, ads, policy, count, base=None, parent_id=None):
    ids = selection['sourceAds']
    if len(ids) != count or len(set(ids)) != count or parent_id in ids:
        raise ValueError('Expected distinct other-ad copy sources: ' + str(parent_id))
    headlines = [h for h in policy['offerHeadlines'] if not base or normalized(h) != normalized(base['headline'])]
    descriptions = [d for d in policy['proofDescriptions'] if not base or normalized(d) != normalized(base['description'])]
    seen = {normalized(base['primary'])} if base else set()
    result = []
    for i, source_id in enumerate(ids):
        source = ads[source_id]
        primary = source['adaptedCopy']['primary']
        if not primary.strip() or normalized(primary) in seen:
            raise ValueError(f'Duplicate or empty primary text for {parent_id}: {source_id}')
        seen.add(normalized(primary))
        result.append({'sourceAdId': source_id, 'sourceBrand': source['brand'],
                       'sourceTitle': source['title'], 'sourceUrl': source['sourceUrl'],
                       'copy': {'primary': primary, 'headline': headlines[i], 'description': descriptions[i]}})
    return result


def apply(ads, policy):
    if policy.get('schemaVersion') != 1:
        raise ValueError('Reviewed copy-variation policy v1 required')
    by_id = {a['id']: a for a in ads}
    for ad in ads:
        selection = policy['foreplay'].get(ad['id'])
        if not selection:
            raise ValueError('Creative copy matching required for ' + ad['id'])
        ad['copyVariationFocus'] = selection['creativeFocus']
        ad['copyVariations'] = variations(selection, by_id, policy, 4, ad['adaptedCopy'], ad['id'])
        for card in ad['cards']:
            choice = selection['cards'].get(card['id'])
            if not choice:
                raise ValueError('Carousel copy matching required for ' + card['id'])
            card['copyVariationFocus'] = choice['creativeFocus']
            card['copyVariations'] = variations(choice, by_id, policy, 4, card['copy'], ad['id'])
    return ads


def workflow_copy(workflow, ads, policy, root):
    by_id = {a['id']: a for a in ads}
    items = {}
    for item in workflow['items']:
        choice = policy['workflow'].get(item['id'])
        if not choice or item['asset'] != choice['asset'] or hashlib.sha256((root / item['asset']).read_bytes()).hexdigest() != choice['assetSha256']:
            raise ValueError('Workflow render needs individual copy matching: ' + item['id'])
        items[item['id']] = {'creativeFocus': choice['creativeFocus'], 'asset': item['asset'],
                             'variations': variations(choice, by_id, policy, 5)}
    return {'schemaVersion': 1, 'items': items}


def write_if_changed(path, value):
    encoded = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if path.exists() and path.read_text(encoding='utf-8') == encoded:
        return
    temp = path.with_suffix('.tmp')
    temp.write_text(encoded, encoding='utf-8', newline='\n')
    temp.replace(path)
