"""Apply reviewed English copy without rewriting originals, media or archived offers."""
from copy import deepcopy
import hashlib
import json
import unicodedata

FIELDS = ('primary', 'headline', 'description')

def normalize(text):
    return unicodedata.normalize('NFKC', text).casefold()

def source_hash(ad):
    source = {'copy': ad['originalCopy'], 'cards': [
        {'id': c['id'], 'headline': c.get('headline', ''), 'description': c.get('description', '')}
        for c in ad['cards']]}
    return hashlib.sha256(json.dumps(source, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def apply(ads, policy):
    if policy.get('schemaVersion') != 2:
        raise ValueError('Source-faithful copy policy v2 is required')
    for ad in ads:
        entry = policy['adaptations'].get(ad['id'])
        if not entry or entry['sourceHash'] != source_hash(ad):
            raise ValueError('English source-copy review required for ' + ad['id'])
        ad['adaptedCopy'] = deepcopy(entry['copy'])
        for version in ad['versions']:
            if not version['archived']:
                version['copy'] = deepcopy(entry['copy'])
        for card in ad['cards']:
            card['copy'] = deepcopy(entry['cards'][card['id']])
            for version in card['versions']:
                version['copy'] = deepcopy(card['copy'])
    return ads
