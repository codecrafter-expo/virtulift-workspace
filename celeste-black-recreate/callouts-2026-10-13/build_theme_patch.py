"""Build a scoped unpublished-theme patch from the backed-up Shopify files."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
mapping = json.loads((ROOT / 'shopify-callouts.json').read_text(encoding='utf-8'))
snip = ['{%- comment -%} Color-specific callouts; generated October 13, 2026. {%- endcomment -%}', '{%- liquid', "  assign callouts = '' | split: '|'", '  case color']
for color, images in mapping.items():
    urls = '|'.join(item['url'] for item in images)
    assert "'" not in urls
    snip.extend([f"    when '{color}'", f"      assign callouts = '{urls}' | split: '|'"])
snip.extend(['  endcase', '-%}', '{%- if as_json -%}', '  {{- callouts | json -}}', '{%- else -%}', '  {{- callouts[index] -}}', '{%- endif -%}', ''])

def replace_once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)

section = (ROOT / 'theme-before/sections/sb-main-product.liquid').read_text(encoding='utf-8')
section = replace_once(section,
    '"image": {{ vimg | image_url: width: 1200 | json }}}',
    '"image": {{ vimg | image_url: width: 1200 | json }}, "callouts": {% render \'sb-color-callouts\', color: cname, as_json: true %}}')
section = replace_once(section,
    '              <div class="sb-gal__slide" {{ block.shopify_attributes }}>',
    '''              {%- assign callout_src = blank -%}
              {%- assign callout_index = forloop.index0 | minus: 1 -%}
              {%- if block.settings.use_variant_image == false and block.settings.image == blank and callout_index >= 0 -%}
                {%- capture callout_src -%}{%- render 'sb-color-callouts', color: default_colour, index: callout_index -%}{%- endcapture -%}
              {%- endif -%}
              <div class="sb-gal__slide" {{ block.shopify_attributes }}>''')
section = replace_once(section,
    '                    src="{{ shot | image_url: width: 1200 }}"',
    '''                    {% if callout_src != blank %}data-sb-callout-index="{{ callout_index }}" data-sb-callout-label="{{ block.settings.label | escape }}"{% endif %}
                    src="{% if callout_src != blank %}{{ callout_src | escape }}{% else %}{{ shot | image_url: width: 1200 }}{% endif %}"''')

js = (ROOT / 'theme-before/assets/sb-pdp.js').read_text(encoding='utf-8')
js = replace_once(js,
    "    heroImg: root.querySelector('[data-sb-hero-img]'),",
    "    heroImg: root.querySelector('[data-sb-hero-img]'),\n    calloutImgs: root.querySelectorAll('[data-sb-callout-index]'),")
js = replace_once(js,
    '    if (el.p1img && c1.image) el.p1img.src = px(c1.image, 120);',
    '''    // All callouts follow the primary selected color; free-pair selection
    // updates its deal thumbnail without replacing the main product gallery.
    el.calloutImgs.forEach(function (img) {
      var index = Number(img.getAttribute('data-sb-callout-index'));
      var src = c1.callouts && c1.callouts[index];
      if (!src) return;
      if (img.getAttribute('src') !== src) img.setAttribute('src', src);
      img.alt = CFG.productTitle + ' - ' + c1.name + ' - ' +
        (img.getAttribute('data-sb-callout-label') || 'Product features');
    });
    if (el.p1img && c1.image) el.p1img.src = px(c1.image, 120);''')

files = {'assets/sb-pdp.js': js, 'sections/sb-main-product.liquid': section, 'snippets/sb-color-callouts.liquid': '\n'.join(snip)}
for filename, content in files.items():
    path = ROOT / 'theme-after' / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8', newline='\n')
print('Built', ', '.join(files))
