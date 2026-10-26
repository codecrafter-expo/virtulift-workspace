#!/usr/bin/env python
"""Build the UltraSculpt V5.0 "Buy 2, Get 2 Free" PDP from the live V3 files.

The V3 page is a TWO-pick page: one paid pair, one free pair, each rail hard-coded in
sections/clx-square-pdp.liquid. V5 needs FOUR picks (two paid, two free) and it has to
refuse colour mixes the supplier cannot ship in one box.

Rather than fork a 258KB section by hand, this rewrites the one block that is hard-coded
to two rails into a loop over however many picks the template asks for, and swaps the
pair script for the quad script. Everything else in the section - gallery, size chart,
shipping, reviews, offerings - is carried over untouched, so V3 and V5 cannot drift on
anything except the picker.

Inputs under src/live/ are verbatim copies pulled from the MAIN theme (146022301747).
Re-pull them before rebuilding if the live page has moved on.

Run:  python build.py
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(HERE, "src", "live")
SRC = os.path.join(HERE, "src")
DIST = os.path.join(HERE, "dist")

SECTION_IN = os.path.join(LIVE, "clx-square-pdp.liquid")
TEMPLATE_IN = os.path.join(LIVE, "product.square-hero-v3.json")
QUAD_IN = os.path.join(SRC, "clx-pdp-quad-script.liquid")

SECTION_OUT = os.path.join(DIST, "sections", "clx-square-pdp-v5.liquid")
SNIPPET_OUT = os.path.join(DIST, "snippets", "clx-pdp-quad-script.liquid")
TEMPLATE_OUT = os.path.join(DIST, "templates", "product.square-hero-v5.json")

V5_HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v5-0"

# The one block in the live section that assumes exactly two picks. Everything between
# these two markers is replaced; the markers themselves must each appear exactly once.
STEP_START = '  <div class="clx-pair__step">'
# The free rail is the last thing in the block, and its optional hint is the last thing
# in it. `</div></div>{%- endcapture -%}` on its own is not unique in the file.
STEP_END = ('<p class="clx-pair__hint">{{ section.settings.sq_pair_free_hint }}</p>\n'
            '    {%- endif -%}\n  </div>')


def fail(msg):
    sys.stderr.write("build.py: " + msg + "\n")
    raise SystemExit(1)


def expect_one(haystack, needle, what):
    n = haystack.count(needle)
    if n != 1:
        fail("expected exactly one %s, found %d - the live section has moved on, "
             "re-read it before rebuilding" % (what, n))


# --------------------------------------------------------------------- the N-rail block
# `sq_pair_cards` is captured once by the live section and stamped per rail with
# SQROLE replaced, which is why one card markup can serve any number of rails.
STEPS_LOOP = r"""
  {%- assign sq_pick_total = section.settings.sq_pick_count | default: 2 | plus: 0 -%}
  {%- if sq_pick_total < 2 -%}{%- assign sq_pick_total = 2 -%}{%- endif -%}
  {%- assign sq_pick_freeN = section.settings.sq_pick_free_count | default: 1 | plus: 0 -%}
  {%- if sq_pick_freeN < 1 -%}{%- assign sq_pick_freeN = 1 -%}{%- endif -%}
  {%- if sq_pick_freeN >= sq_pick_total -%}{%- assign sq_pick_freeN = sq_pick_total | minus: 1 -%}{%- endif -%}
  {%- assign sq_pick_paidN = sq_pick_total | minus: sq_pick_freeN -%}

  {%- comment -%}
    The packs the supplier actually sells. Read off the product so a supplier change is a
    data edit, not a theme deploy. With it absent the rails are unconstrained, which is
    what the two-pick page wants.
  {%- endcomment -%}
  {%- assign sq_combo_mf = selected_product.metafields.custom.pdp_allowed_colour_sets.value -%}
  {%- if sq_combo_mf -%}
  <script type="application/json" data-clx-combos>{{ sq_combo_mf | json }}</script>
  {%- endif -%}

  {%- for sq_i in (1..sq_pick_total) -%}
    {%- assign sq_role = 'pick' | append: sq_i -%}
    {%- if forloop.first -%}{%- assign sq_role = 'paid' -%}{%- endif -%}
    {%- assign sq_isfree = false -%}
    {%- if sq_i > sq_pick_paidN -%}{%- assign sq_isfree = true -%}{%- endif -%}
    {%- if sq_isfree -%}
      {%- assign sq_steplab = section.settings.sq_pair_free_label | default: 'Pick your free pair' -%}
    {%- else -%}
      {%- assign sq_steplab = section.settings.sq_pair_paid_label | default: 'Pick your colour' -%}
    {%- endif -%}
  <div class="clx-pair__step{% if sq_isfree %} clx-pair__step--free{% endif %}"
       data-clx-step="{{ sq_i }}" data-clx-role="{{ sq_role }}"{% if sq_isfree %} data-clx-isfree="1"{% endif %}>
    <p class="clx-pair__lab">
      <span class="clx-pair__num{% if sq_isfree %} clx-pair__num--free{% endif %}">{{ sq_i }}</span>
      <span class="clx-pair__labtext">{{ sq_steplab }}</span>
      {%- unless sq_pair_style == 'alo' -%}
      <b class="clx-pair__picked" data-clx-picked="{{ sq_role }}">{{ sq_pair_current }}</b>
      {%- if sq_isfree -%}<span class="clx-pair__badge">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>{%- endif -%}
      {%- endunless -%}
    </p>
    {%- if sq_pair_style == 'swatches' -%}
    <div class="clx-pv" data-clx-preview="{{ sq_role }}">
      <img class="clx-pv__img" data-clx-preview-img src="" alt="" loading="lazy" decoding="async">
    </div>
    {%- elsif sq_pair_style == 'alo' -%}
    <div class="clx-alo__stage">
      <div class="clx-alo__strip" data-clx-strip="{{ sq_role }}" tabindex="0"
           aria-label="{{ sq_steplab | escape }}"></div>
      {%- if sq_isfree -%}
      <span class="clx-pair__badge clx-alo__badge">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>
      {%- endif -%}
      <div class="clx-alo__dots" data-clx-stripdots="{{ sq_role }}" aria-hidden="true"></div>
    </div>
    {%- endif -%}
    {%- if sq_pair_style == 'alo' -%}<div class="clx-alo__rail" data-clx-rail data-step="{{ sq_i }}" data-step-label="{{ sq_steplab | escape }}">{%- endif -%}
    <div class="clx-pair__cards clx-pair__cards--{{ sq_pair_style }}" role="radiogroup"
         aria-label="{{ sq_steplab | escape }}">
      {{ sq_pair_cards | replace: 'SQROLE', sq_role }}
    </div>
    {%- if sq_pair_style == 'alo' -%}
      <button type="button" class="clx-alo__back" data-clx-railback
              aria-label="Show the earlier colours">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5 8 12l7 7"/></svg>
      </button>
      <button type="button" class="clx-alo__more" data-clx-railmore
              aria-label="Show the rest of the colours">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg>
      </button>
    </div>
    {%- endif -%}
    {%- if sq_pair_style == 'alo' -%}
    <p class="clx-alo__chosen">
      <b class="clx-pair__picked" data-clx-picked="{{ sq_role }}">{{ sq_pair_current }}</b>
      {%- if sq_isfree -%}<span class="clx-pair__badge clx-pair__badge--inline">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>{%- endif -%}
    </p>
    {%- endif -%}
    {%- if sq_isfree and forloop.last and section.settings.sq_pair_free_hint != blank -%}
    <p class="clx-pair__hint">{{ section.settings.sq_pair_free_hint }}</p>
    {%- endif -%}
  </div>
  {%- endfor -%}

  {%- if sq_combo_mf -%}
  <p class="clx-pair__pack">
    <span class="clx-pair__packkey">{{ section.settings.sq_pack_label | default: 'Your set' }}</span>
    <b data-clx-packname></b>
  </p>
  <p class="clx-pair__packwarn" data-clx-packwarn hidden>
    {{ section.settings.sq_pack_warn | default: 'That mix is not one of our sets. Pick again from the colours still shown.' }}
  </p>
  {%- endif -%}"""

# Rails beyond the second, the blocked state, and the set line. Everything else is
# already styled by snippets/clx-square-pdp-styles.liquid.
EXTRA_CSS = """
{%- comment -%} V5 additions: more than two rails, and a gate that can refuse one {%- endcomment -%}
<style data-clx-quad-css>
.clx-pair__step[data-clx-step]{position:relative}
.clx-alo__sw.is-blocked,.clx-dot.is-blocked,.clx-pair__card.is-blocked{
  opacity:.28;cursor:not-allowed;filter:grayscale(.55)}
.clx-alo__sw.is-blocked::after{content:"";position:absolute;inset:0;border-radius:inherit;
  background:linear-gradient(135deg,transparent 46%,rgba(255,255,255,.95) 46%,rgba(255,255,255,.95) 54%,transparent 54%)}
.clx-pair__pack{display:flex;align-items:center;gap:7px;margin:10px 0 0;font-size:13px;color:#333}
.clx-pair__packkey{color:#6b6b6b}
.clx-pair__pack b{font-weight:600}
.clx-pair__packwarn{margin:8px 0 0;padding:9px 11px;border-radius:6px;
  background:#fdecec;color:#8c1c1c;font-size:13px;line-height:1.35}
.clx-pair__packwarn[hidden]{display:none}
[data-clx-atc].is-blocked{opacity:.55;cursor:not-allowed}
.clx-pair__badge--inline{margin-left:6px}
</style>
"""

NEW_SETTINGS = [
    {"type": "header", "content": "Multi-pick offer (V5)"},
    {"type": "range", "id": "sq_pick_count", "label": "Colour picks",
     "info": "2 is the Buy 1 Get 1 page. 4 is Buy 2 Get 2 Free.",
     "min": 2, "max": 6, "step": 1, "default": 2},
    {"type": "range", "id": "sq_pick_free_count", "label": "Of those, free",
     "min": 1, "max": 5, "step": 1, "default": 1},
    {"type": "text", "id": "sq_pack_label", "label": "Set label", "default": "Your set"},
    {"type": "textarea", "id": "sq_pack_warn", "label": "Blocked-combination message",
     "info": "Shown when the four colours are not a set the supplier ships.",
     "default": "That mix is not one of our sets. Pick again from the colours still shown."},
]


def build_section():
    src = open(SECTION_IN, encoding="utf-8").read()

    expect_one(src, STEP_START, "two-pick step block start")
    expect_one(src, STEP_END, "pair capture end")
    expect_one(src, "data-clx-pair data-section-id", "pair wrapper")
    expect_one(src, "{% render 'clx-pdp-pair-script'", "pair script render")

    a = src.index(STEP_START)
    b = src.index(STEP_END, a) + len(STEP_END)
    doomed = src[a:b]
    if doomed.count("clx-pair__step--free") != 1 or doomed.count('data-clx-picked="free"') != 2:
        fail("the slice being replaced is not the two-rail block "
             "(%d free steps) - re-read the live section"
             % doomed.count("clx-pair__step--free"))
    out = src[:a] + STEPS_LOOP + src[b:]

    # The quad script boots on its own hook, so the wrapper stops answering to the
    # pair script's. Both scripts on one page would double every add to the bag.
    out = out.replace("data-clx-pair data-section-id", "data-clx-quad data-section-id", 1)
    out = out.replace("{% render 'clx-pdp-pair-script'",
                      "{% render 'clx-pdp-quad-script'", 1)

    # The dev themes available for staging are pre-refactor: their own copy of this
    # section still has these two scripts INLINED, so the snippet files do not exist
    # there. V5 carries its own suffixed copies instead of relying on names the host
    # theme may not have - and because no existing file references the suffixed names,
    # adding them cannot change any page that is already on that theme.
    for base in ("clx-pdp-variant-script", "clx-pdp-shoplook-script"):
        expect_one(out, "{% render '" + base + "'", base + " render")
        out = out.replace("{% render '" + base + "'",
                          "{% render '" + base + "-v5'", 1)

    # ---- schema: the two new counts, and a name of its own in the editor
    m = re.search(r"\{%\s*schema\s*%\}(.*?)\{%\s*endschema\s*%\}", out, re.S)
    if not m:
        fail("no schema block found")
    schema = json.loads(m.group(1))
    have = {s.get("id") for s in schema.get("settings", []) if isinstance(s, dict)}
    added = [s for s in NEW_SETTINGS if s.get("id") not in have]
    schema["settings"] = schema.get("settings", []) + added
    schema["name"] = "square hero v5 (4 pick)"
    out = out[:m.start()] + "{% schema %}" + json.dumps(schema, separators=(",", ":")) \
        + "{% endschema %}" + out[m.end():]

    # styles go before the schema, which must stay the last thing in the file
    i = out.index("{% schema %}")
    out = out[:i] + EXTRA_CSS + "\n" + out[i:]

    os.makedirs(os.path.dirname(SECTION_OUT), exist_ok=True)
    open(SECTION_OUT, "w", encoding="utf-8", newline="\n").write(out)
    return out, len(added)


def build_snippet():
    body = open(QUAD_IN, encoding="utf-8").read()
    os.makedirs(os.path.dirname(SNIPPET_OUT), exist_ok=True)
    open(SNIPPET_OUT, "w", encoding="utf-8", newline="\n").write(body)
    return body


def build_template():
    raw = open(TEMPLATE_IN, encoding="utf-8").read()
    head = ""
    m = re.match(r"\s*/\*.*?\*/\s*", raw, re.S)
    if m:
        head = m.group(0)
    data = json.loads(raw[m.end():] if m else raw)

    secs = data["sections"]
    key = None
    for k, s in secs.items():
        if s.get("type") == "clx-square-pdp":
            key = k
            break
    if not key:
        fail("no clx-square-pdp section in the V3 template")

    s = secs[key]
    s["type"] = "clx-square-pdp-v5"
    st = s["settings"]

    st["sq_pick_count"] = 4
    st["sq_pick_free_count"] = 2
    st["sq_pack_label"] = "Your set"
    st["sq_pack_warn"] = ("That mix is not one of our sets. "
                          "Pick again from the colours still shown.")

    # the offer, said the same way everywhere on the page
    st["sq_promo_offer"] = "Buy 2, Get 2 Free"
    st["sq_promo_offer_code"] = "b2g2f"
    st["promo_text"] = "Buy 2, Get 2 Free"
    st["offer_text"] = "Buy 2, Get 2 Free"
    st["sq_pair_offer"] = "Buy 2, Get 2 Free"
    st["sq_pair_prompt"] = ("Choose a colour for each of your four pairs "
                            "- two of them are free.")
    st["sq_pair_paid_label"] = "Colour"
    st["sq_pair_free_label"] = "Free pair"
    st["sq_pair_free_badge"] = "FREE"
    st["sq_browse_label"] = "Colour"
    st["product_selector"] = V5_HANDLE
    st["selected_color"] = "Black"

    # 4 pairs at $49.95 with two free is $99.90, so Shop Pay quarters that and not the
    # two-pair figure the V3 template carried.
    st["sq_installments"] = ("or 4 interest-free payments of <b>$24.98</b> "
                             "with Shop Pay")

    out = head + json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    os.makedirs(os.path.dirname(TEMPLATE_OUT), exist_ok=True)
    open(TEMPLATE_OUT, "w", encoding="utf-8", newline="\n").write(out)
    return data, key


def main():
    sec, added = build_section()
    snip = build_snippet()
    tpl, key = build_template()

    # ---- the checks that would have caught every way this can go quietly wrong
    problems = []
    if "data-clx-pair data-section-id" in sec:
        problems.append("section still carries the pair hook")
    if "clx-pdp-pair-script" in sec:
        problems.append("section still renders the pair script")
    if sec.count("data-clx-step=") != 1:
        problems.append("expected one data-clx-step in the loop")
    if "{%- endfor -%}" not in STEPS_LOOP:
        problems.append("rail loop is not closed")
    for tag in ("{% schema %}", "{% endschema %}"):
        if sec.count(tag) != 1:
            problems.append("schema tag %s appears %d times" % (tag, sec.count(tag)))
    if not sec.rstrip().endswith("{% endschema %}"):
        problems.append("schema is not the last thing in the section")
    if "data-clx-quad-js" not in snip:
        problems.append("quad script lost its marker")
    if "addAllPairs" not in snip:
        problems.append("quad script lost its bag builder")
    sset = tpl["sections"][key]["settings"]
    if sset.get("sq_pick_count") != 4 or sset.get("sq_pick_free_count") != 2:
        problems.append("template is not a 4-pick, 2-free page")
    if tpl["sections"][key]["type"] != "clx-square-pdp-v5":
        problems.append("template still points at the V3 section")

    # Liquid balance on the block we wrote, which is the only part that is new
    opens = len(re.findall(r"{%-?\s*(if|for|unless|case|capture|comment)\b", STEPS_LOOP))
    closes = len(re.findall(r"{%-?\s*end(if|for|unless|case|capture|comment)\b", STEPS_LOOP))
    if opens != closes:
        problems.append("rail loop opens %d blocks and closes %d" % (opens, closes))

    print("section  -> %s  (%d bytes, +%d settings)" % (SECTION_OUT, len(sec), added))
    print("snippet  -> %s  (%d bytes)" % (SNIPPET_OUT, len(snip)))
    print("template -> %s" % TEMPLATE_OUT)
    if problems:
        for p in problems:
            sys.stderr.write("FAIL: " + p + "\n")
        raise SystemExit(1)
    print("checks: ok")


if __name__ == "__main__":
    main()
