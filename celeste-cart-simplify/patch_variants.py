# -*- coding: utf-8 -*-
"""
Three offer-cue designs on ONE draft theme, switched by URL. DRAFT ONLY.

WHY A SWITCHER INSTEAD OF THREE THEMES. All three variants restyle the SAME element
(a.pdp-promo-pill) from the SAME stylesheet, so they cannot coexist without a discriminator.
Three theme copies would also put the store at the 20-theme cap with nothing to spare.
Instead `?offer=a|b|c` sets data-offer-variant on <html> and the CSS keys off it, so the
owner can flip between them on a real phone, on the real product, with real prices.

    ...?offer=a    A - outlined pill
    ...?offer=b    B - editorial rule
    ...?offer=c    C - de-buttoned band
    ...            no parameter  ->  exactly what is live today, unchanged

That last line matters: with no parameter the draft is byte-identical in behaviour to live,
so the owner can A/B against the current bar by adding and removing one query string.

The switcher script lives in clx-qty-break.liquid because that snippet already ships JS and
renders on precisely the two PDPs that carry an offer. None of this is intended for live -
when a winner is chosen, that one variant's rules get promoted and this whole block is cut.

Run order:  patch_parity.py -> patch_offer.py -> patch_variants.py
"""
import io, os, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PARITY = 'new/assets/hl-pdp-parity.css'
QB = 'new/snippets/clx-qty-break.liquid'

# Filled from the design review's synthesised spec. Each entry is the declaration block for
# the pill, its text span and its chevron, for each breakpoint.
VARIANTS = {}  # populated by build_variants() below


def rule(sel, decls):
    """decls is a list of (prop, value) - every value explicit, no var() indirection."""
    body = '\n'.join('  %s: %s !important;' % (p, v) for p, v in decls)
    return '%s {\n%s\n}\n' % (sel, body)


def build_css(spec):
    """spec: {variant, pill, text, arrow, pill_mobile, pill_desktop} -> scoped CSS."""
    v = spec['variant'].lower()
    root = 'html[data-offer-variant="%s"] body.hl-pdp-page #MainContent .shopdev' % v
    pill = '%s .pdp-promo-pill.pdp-promo-pill' % root
    out = ['\n/* ---- VARIANT %s: %s ---- */' % (spec['variant'], spec['name'])]
    out.append(rule(pill, spec['pill']))
    if spec.get('text'):
        out.append(rule('%s .pdp-promo-text' % pill, spec['text']))
    if spec.get('arrow'):
        out.append(rule('%s .pdp-promo-arrow' % pill, spec['arrow']))
    if spec.get('pill_mobile'):
        out.append('@media (max-width: 1023px) {\n%s}\n' % _indent(
            rule('%s .pdp-mobile-summary-price .pdp-promo-pill.pdp-promo-pill' % root,
                 spec['pill_mobile'])))
    if spec.get('pill_desktop'):
        out.append('@media (min-width: 1024px) {\n%s}\n' % _indent(
            rule('%s .pdp-rating-promo-row .pdp-promo-pill.pdp-promo-pill' % root,
                 spec['pill_desktop'])))
    return '\n'.join(out)


def _indent(block):
    return ''.join('  %s\n' % ln if ln.strip() else '\n' for ln in block.rstrip('\n').split('\n'))


SWITCHER = """

{%- comment -%}
  DRAFT ONLY - offer-cue variant switcher. `?offer=a|b|c` sets data-offer-variant on <html>,
  which the variant rules in assets/hl-pdp-parity.css are scoped to. With no parameter the
  attribute is never set and the page renders exactly as live. Remove this block, and the
  variant rules, once a winner is chosen.
{%- endcomment -%}
<script>
(function () {
  try {
    var m = /[?&]offer=([abc])/i.exec(window.location.search);
    if (!m) return;
    var v = m[1].toLowerCase();
    document.documentElement.setAttribute('data-offer-variant', v);
    // A small, removable label so the owner always knows which one they are looking at.
    window.addEventListener('DOMContentLoaded', function () {
      var tag = document.createElement('div');
      tag.textContent = 'variant ' + v.toUpperCase();
      tag.setAttribute('style', [
        'position:fixed', 'left:8px', 'bottom:8px', 'z-index:2147483647',
        'background:#121212', 'color:#fff', 'font:600 11px/1 ui-sans-serif,system-ui,sans-serif',
        'letter-spacing:.08em', 'text-transform:uppercase',
        'padding:6px 9px', 'border-radius:3px', 'pointer-events:none', 'opacity:.82'
      ].join(';'));
      document.body.appendChild(tag);
    });
  } catch (e) {}
})();
</script>
"""


def apply(variants):
    """variants: list of spec dicts from the design review."""
    css = io.open(PARITY, encoding='utf-8', newline='').read()
    assert 'VARIANT A:' not in css, 'parity already carries variants - rebuild from patch_parity.py'
    header = (
        '\n\n/* ============================================================================\n'
        '   OFFER-CUE VARIANTS - DRAFT ONLY (cl 2026-10-07)\n'
        '   Scoped to html[data-offer-variant="a|b|c"], set by the ?offer= switcher in\n'
        '   snippets/clx-qty-break.liquid. With no parameter NONE of these rules match and\n'
        '   the page renders exactly as live. Promote the winner and delete the rest.\n'
        '   ============================================================================ */\n'
    )
    blocks = ''.join(build_css(s) for s in variants)
    io.open(PARITY, 'w', encoding='utf-8', newline='').write(css + header + blocks)
    print('patched  %-44s +%d bytes (%d variants)' % (PARITY, len(header) + len(blocks), len(variants)))

    qb = io.open(QB, encoding='utf-8', newline='').read()
    assert 'offer-cue variant switcher' not in qb, 'switcher already present'
    io.open(QB, 'w', encoding='utf-8', newline='').write(qb.rstrip('\n') + '\n' + SWITCHER)
    print('patched  %-44s +%d bytes (switcher)' % (QB, len(SWITCHER)))


if __name__ == '__main__':
    from variant_specs import VARIANT_SPECS   # written from the design review output
    apply(VARIANT_SPECS)
