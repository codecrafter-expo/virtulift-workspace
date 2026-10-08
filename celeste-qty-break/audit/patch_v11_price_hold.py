"""v11 - the pack price must survive a size / length click, and wire in snippets/clx-pack-options.liquid.

Owner, 2026-10-08: "when clicking on new size or length it results in price going to 49.95".

Reproduced on live (audit/data/fix3_probe.json):
    initial     $159.95 $299.70
    click size  $159.95 $299.70 Bundle&Save   (we rewrote it - the theme's fresh html differed from ours)
    click len   $49.95  $54.99                (we skipped - and the theme's single price stayed)

topPrice() de-duplicated against the attribute it wrote LAST time, not against what is in the element now:

    if (el.getAttribute('data-pk-mine') !== html) { el.innerHTML = html; ... }

The theme replaces the element's children on every variant update; the attribute survives that, so the second
identical pack render looked like a no-op and the theme's single-legging price was left on screen. Compare with
the live innerHTML instead - that is the thing we actually care about.

Idempotent: each replacement asserts its `old` appears exactly once, and exits clean if already applied.

    python audit/patch_v11_price_hold.py            # writes theme/snippets/clx-pack.next.liquid
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "theme", "snippets", "clx-pack.liquid")
DST = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")

EDITS = [
    # 1. the fix itself
    ("""      if (el.getAttribute('data-pk-mine') !== html) { el.innerHTML = html; el.setAttribute('data-pk-mine', html); }""",
     """      /* compare with what is ON SCREEN, not with what we wrote last time: the theme replaces these children on
         every size / length change, and an attribute-only check made the second identical pack render a no-op,
         leaving the theme's single-legging price up (owner, 2026-10-08). */
      if (el.innerHTML !== html) { el.innerHTML = html; }
      el.setAttribute('data-pk-mine', html);"""),
    # 2. render the new options snippet
    ("""{%- if pk_features contains 'tcgallery' -%}{%- render 'clx-pack-tcgallery', pg_sid: pk_sid -%}{%- endif %}""",
     """{%- if pk_features contains 'tcgallery' -%}{%- render 'clx-pack-tcgallery', pg_sid: pk_sid -%}{%- endif %}
{%- if pk_features contains 'options' -%}{%- render 'clx-pack-options', pg_sid: pk_sid -%}{%- endif %}"""),
    # 3. document the flag
    ("""                    packpage - hide the Length row's links to other products (Capri)""",
     """                    packpage - hide the Length row's links to other products (Capri)
                    options  - TC's Size / Length rows + the desktop layout fixes (snippets/clx-pack-options.liquid)"""),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    done = 0
    for old, new in EDITS:
        if new in src:
            done += 1
            continue
        n = src.count(old)
        if n != 1:
            raise SystemExit("expected 1 occurrence, found %d:\n  %s" % (n, old[:90]))
        src = src.replace(old, new)
    if done == len(EDITS):
        print("already applied - nothing to do")
        return
    open(DST, "w", encoding="utf-8").write(src)
    print("wrote %s  (%d edits applied, %d already present)" % (DST, len(EDITS) - done, done))


if __name__ == "__main__":
    main()
