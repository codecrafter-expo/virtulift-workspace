r"""v10 (owner 2026-10-06, plan decision 6 "switch the pack page to True Classic's thumbnail rail + main image"): the
pack page's gallery LOOK becomes TC's (snippets/clx-pack-tcgallery.liquid, 'tcgallery' feature): desktop rail + one
photo + arrows + hover zoom x3 in TC's two 608 px columns; phone full-bleed with the first two photos paired and a 4 px
progress bar. Run AFTER v9 is live (push_tc_pack.py would otherwise carry it along)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "theme", "snippets", "clx-pack.next.liquid")
P = os.path.join(ROOT, "tools", "push_tc_pack.py")

WIDGET = [
("render the TC gallery look",
r"""{%- if pk_features contains 'guide' -%}{%- render 'clx-pack-guide', pg_sid: pk_sid, pg_product: pk_p -%}{%- endif %}""",
r"""{%- if pk_features contains 'guide' -%}{%- render 'clx-pack-guide', pg_sid: pk_sid, pg_product: pk_p -%}{%- endif %}
{%- if pk_features contains 'tcgallery' -%}{%- render 'clx-pack-tcgallery', pg_sid: pk_sid -%}{%- endif %}"""),
("doc",
r"""                    guide    - TC's Length "Compare" pop-up + tile "Size Guide", for leggings (snippets/clx-pack-guide.liquid)""",
r"""                    guide    - TC's Length "Compare" pop-up + tile "Size Guide", for leggings (snippets/clx-pack-guide.liquid)
                    tcgallery - TC's gallery look: desktop rail + one photo + hover zoom, phone paired first slide + bar"""),
]
PUSH = [
("deploy the snippet",
r"""    "snippets/clx-pack-guide.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-guide.liquid"),
}""",
r"""    "snippets/clx-pack-guide.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-guide.liquid"),
    "snippets/clx-pack-tcgallery.liquid": os.path.join(ROOT, "theme", "snippets", "clx-pack-tcgallery.liquid"),
}"""),
("feature on the pack page",
r"""pk_features: 'gallery,packpage,guide', pk_default_tier: 6 %}""",
r"""pk_features: 'gallery,packpage,guide,tcgallery', pk_default_tier: 6 %}"""),
]


def apply(path, edits):
    s = open(path, encoding="utf-8").read()
    n = 0
    for name, old, new in edits:
        if s.count(old) == 1:
            s = s.replace(old, new); n += 1; print("  ok   " + name)
        elif s.count(new) == 1:
            print("  skip (already applied)  " + name)
        else:
            raise SystemExit("FAIL %s: old text found %d times in %s" % (name, s.count(old), os.path.basename(path)))
    open(path, "w", encoding="utf-8", newline="").write(s)
    print("%d edit(s) -> %s" % (n, os.path.relpath(path, ROOT)))


if __name__ == "__main__":
    apply(W, WIDGET)
    apply(P, PUSH)
