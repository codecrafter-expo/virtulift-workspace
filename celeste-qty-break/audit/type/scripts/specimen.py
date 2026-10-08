"""Specimen panel (same HTML for TC's Modernist and every candidate) + baseline probe JS."""

# rows of segments: (text, font-size px, weight, letter-spacing px, extra css)
ROWS = [
    ("qty", [("Quantity:", 14, 400, .42, ""), (" 3", 14, 700, .42, "")]),
    ("badge", [("BEST DEAL", 9, 700, 0, "")]),
    ("tiers", [("6-Pack", 15, 400, 0, ""), ("   3-Pack", 15, 700, 0, ""), ("   Singles", 15, 400, 0, "")]),
    ("subs", [("Save $111", 12, 400, 0, ""), ("   Save $39", 12, 700, 0, ""), ("   28 colors", 12, 400, 0, "")]),
    ("colors", [("Colors:", 14, 400, .42, ""), (" Black, Navy", 14, 700, .42, ""), (" +1 More", 14, 700, .42, "text-decoration:underline;")]),
    ("tile", [("Top Seller", 12, 700, 0, ""), ("   Customize", 12, 700, 0, ""), ("   More", 14, 700, 0, "")]),
    ("bundle", [("Your Bundle", 14, 700, 0, ""), (" | tap to customize", 14, 400, 0, ""), ("   0 / 3", 14, 400, 0, "")]),
    ("slots", [("Black", 14, 700, 0, ""), (" M", 14, 700, 0, ""), ("   Heather Gray", 14, 700, 0, ""), (" M", 14, 700, 0, "")]),
    ("per", [("$33.33", 23, 700, 0, ""), ("/shirt", 17, 400, 0, ""), ("   $119.97", 17, 400, 0, "text-decoration:line-through;"), (" $99.99", 17, 400, 0, "")]),
    ("code", [("$80", 20, 700, .16, ""), (" 20% OFF with FALLSALE", 14, 700, .16, ""), ("   Apply Code", 14, 700, 0, "")]),
    ("ship", [("Arrives", 14, 400, 0, ""), (" 10/07 - 10/12", 14, 700, 0, ""), ("   Ships Free", 14, 700, 0, "")]),
    ("btn", [("Select A Size", 16, 700, 0, ""), ("   Add To Cart", 16, 700, 0, ""), ("   Add To Bundle", 16, 700, 0, "")]),
    ("popup", [("Size:", 14, 400, .42, ""), (" Choose a size.", 14, 700, .42, ""), ("   Size Guide", 14, 400, 0, "text-decoration:underline;")]),
    ("chips", [("S    M    L    XL    2XL    3XL", 14, 400, 0, "")]),
    ("big4", [("Rag Hamburgefonstiv 3-Pack $33.33", 32, 400, 0, "")]),
    ("big7", [("Rag Hamburgefonstiv 3-Pack $33.33", 32, 700, 0, "")]),
]


def panel_html(family, title, width=470, extra_css=""):
    rows = []
    seg = '<x-s style="all:initial;display:inline;white-space:pre;color:#0c0a09;font-family:\'%s\';font-size:%spx;font-weight:%d;letter-spacing:%spx;%s%s">%s</x-s>'
    for name, segs in ROWS:
        h = 46 if name.startswith("big") else 30
        inner = ""
        for (t, fs, fw, ls, extra) in segs:
            if name.startswith("big"):
                fs = 26
            lead = len(t) - len(t.lstrip(" "))
            if lead:   # gaps never carry the decoration
                inner += seg % (family, fs, fw, ls, "", extra_css, " " * lead)
            inner += seg % (family, fs, fw, ls, extra, extra_css, t.lstrip(" ").replace("&", "&amp;").replace("<", "&lt;"))
        rows.append('<x-r style="all:initial;display:block;height:%dpx;line-height:%dpx;white-space:nowrap;overflow:hidden;padding:0 10px;border-bottom:1px solid #eee">%s</x-r>' % (h, h, inner))
    head = '<x-r style="all:initial;display:block;height:26px;line-height:26px;padding:0 10px;background:#0c0a09;color:#fff;font:600 13px Arial,sans-serif">%s</x-r>' % title
    return ('<x-panel id="clx-type-panel" style="all:initial;display:block;position:fixed;left:0;top:0;z-index:2147483647;width:%dpx;background:#fff;box-shadow:0 0 0 1px #ccc">%s%s</x-panel>'
            % (width, head, "".join(rows)))


PANEL_JS = r"""(html) => { const old = document.getElementById('clx-type-panel'); if (old) old.remove();
  const t = document.createElement('template'); t.innerHTML = html; document.body.appendChild(t.content.firstChild); return true; }"""

# baseline offset of the first line box for a given font-size / line-height / weight
BASELINE_JS = r"""async ([family, combos]) => {
  const out = {};
  const host = document.createElement('x-bh'); host.style.cssText = 'all:initial;position:absolute;left:0;top:0;display:block;';
  document.body.appendChild(host);
  for (const [fs, lh, fw] of combos) {
    const d = document.createElement('x-bd');
    d.style.cssText = 'all:initial;display:block;white-space:pre;font-family:"' + family + '";font-size:' + fs + 'px;line-height:' + lh + 'px;font-weight:' + fw + ';';
    d.innerHTML = 'Hx<x-k style="all:initial;display:inline-block;width:0;height:0;vertical-align:baseline"></x-k>';
    host.appendChild(d);
    const top = d.getBoundingClientRect().top, k = d.querySelector('x-k').getBoundingClientRect().top;
    out[fs + '/' + lh + '/' + fw] = Math.round((k - top) * 1000) / 1000;
    d.remove();
  }
  host.remove();
  return out;
}"""

COMBOS = [[9, 9, 700], [12, 12, 700], [12, 15, 400], [12, 15, 700], [14, 14, 400], [14, 14, 700], [14, 16.8, 700], [14, 19.6, 400], [14, 19.6, 700],
          [14, 21, 400], [14, 21, 700], [15, 15, 400], [15, 15, 700], [16, 24, 700], [17, 23.8, 400], [20, 20, 700], [23, 32.2, 700], [32, 32, 400]]
