# -*- coding: utf-8 -*-
"""Which synthesized option tiles a product is allowed to show. ONE source of truth.

THE PROBLEM THIS SOLVES. On a Halara-cloned PDP most of the "Warmth" and "Length" tiles are not
Shopify variant options at all - they are sibling PRODUCTS, rendered from three json metafields
(custom.pdp_warmth_links / pdp_length_links / pdp_plus_size_links) that
sections/shopdev-halara-legging-product-page-new.liquid appends to the real option grid.

Those three metafields are GENERATED, catalog-wide, from the Halara source data, by both
bsc_axis.py and bsc_meta.py. So deleting tiles by hand is not durable: the next run of either
script faithfully restores every one of them. A merchandising decision to show fewer choices has to
live somewhere the generators read, or it is not a decision - it is a thing that quietly comes back.

That is what this file is. The generators call curate() on their way out, so a curated product
converges on the SAME trimmed list whether it was last touched by hand or by a full rebuild.

HOW TO READ AN ENTRY. Keys are product handles. Under each, a tile family maps to the list of
labels that may survive; everything else in that family is dropped. An EMPTY list means the family
is suppressed entirely, and because the section wraps the Warmth row in
`{%- if bsc_warm != blank and bsc_warm.size > 0 -%}` that removes the heading with it. A family not
named here is left exactly as generated.

This never invents a tile. It can only remove, so a label listed here that the generator did not
produce simply does not appear - curate() cannot resurrect a dead sibling, and audit() reports any
such stale rule rather than failing silently.
"""
from __future__ import annotations

# handle -> {family: [labels allowed]}, family in {'length', 'warmth', 'plus'}
# 2026-10-01, merchant decision: these two leggings asked too much of the shopper - a Warmth row of
# six tiles and a Length row of eight, nearly all of them links to other products. Reduced to one
# question with three answers (plus size), which is the whole point.
CURATION = {
    'ultrasculpt-everyday-legging-b2g1f-49-95': {
        'length': ['7/8 Length', 'Full Length', 'Capri'],
        'warmth': [],
    },
    'lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings': {
        'length': ['7/8 Length', 'Full Length', 'Capri'],
    },
}

FAMILIES = ('length', 'warmth', 'plus')


def is_curated(handle, family):
    return family in (CURATION.get(handle) or {})


def curate(handle, family, rows):
    """Filter generated tile rows through the policy. Returns a NEW list; rows are never rewritten.

    Rows are whatever the generator produced - dicts carrying at least `label`. Matching is on
    label, case- and space-insensitive, because the generators take labels verbatim from Halara
    and those arrive with inconsistent spacing.
    """
    allowed = (CURATION.get(handle) or {}).get(family)
    if allowed is None:
        return list(rows or [])
    keep = {_norm(a) for a in allowed}
    return [r for r in (rows or []) if _norm(r.get('label')) in keep]


def _norm(s):
    return ' '.join(str(s or '').split()).lower()


def audit(handle, family, rows, also_present=()):
    """Labels this policy asks for that nothing can supply. Empty list = policy is clean.

    A rule can go stale when the sibling product it names is unpublished or renamed. Nothing breaks -
    curate() just drops it - so this is reported, not raised.

    also_present is the product's REAL variant option values for this family. A policy entry names
    the whole intended row, which is deliberately readable as the finished UI ("Length shows 7/8,
    Full, Capri"), but only the sibling LINKS ever appear in `rows` - "7/8 Length" is a real option
    value and lives on product.options. Without this argument every such entry would report as
    missing, and the one signal worth having here would be pure noise.
    """
    allowed = (CURATION.get(handle) or {}).get(family)
    if not allowed:
        return []
    have = {_norm(r.get('label')) for r in (rows or [])}
    have |= {_norm(v) for v in also_present}
    return [a for a in allowed if _norm(a) not in have]


def describe():
    out = []
    for handle, fams in CURATION.items():
        for fam, labels in sorted(fams.items()):
            out.append('%-70s %-7s -> %s' % (handle[:70], fam, labels if labels else 'SUPPRESSED'))
    return '\n'.join(out)


if __name__ == '__main__':
    print(describe())
