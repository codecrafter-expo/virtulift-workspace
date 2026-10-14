"""Complete companion copy without changing source copy, artwork, or review status."""
FIELDS = ('primary', 'headline', 'description')

def complete(saved, fallback):
    return {key: (saved or {}).get(key, '').strip() or fallback[key] for key in FIELDS}

def apply(ads, policy):
    for ad in ads:
        angle = policy['angles'].get(ad['id'], policy['defaultAngle'])
        fallback = {'primary': angle['primary'] + '\n\n' + policy['offer']['primary'],
                    'headline': angle['headline'], 'description': policy['offer']['description']}
        current = next((v.get('copy', {}) for v in reversed(ad['versions']) if not v['archived'] and v.get('copy', {}).get('primary')), {})
        ad['adaptedCopy'] = complete(current, fallback)
        for version in ad['versions']:
            # Historical offers stay intact, including intentionally absent fields.
            if not version['archived']:
                version['copy'] = complete(version.get('copy'), ad['adaptedCopy'])
        for card in ad['cards']:
            card['copy'] = complete(card.get('copy'), ad['adaptedCopy'])
            for version in card['versions']:
                version['copy'] = complete(version.get('copy'), card['copy'])
    return ads
