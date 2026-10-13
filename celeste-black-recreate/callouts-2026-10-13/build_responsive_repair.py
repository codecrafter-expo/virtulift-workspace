"""Merge responsive callout sources into the current gallery, preserving its newer UI."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
before = ROOT/'repair-before'
after = ROOT/'repair-after'
mapping = json.loads((ROOT/'responsive-shopify-images.json').read_text(encoding='utf-8'))

def save(name, text):
    path = after/name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip()+'\n', encoding='utf-8', newline='\n')

# Explicit mapping cannot accidentally switch back to plain positional product photos.
snippet = ["{%- liquid", "  assign images = '' | split: '|'", "  case color"]
for color, views in mapping.items():
    snippet += [f"    when '{color}'", "      if mobile"]
    snippet += ["        assign images = '"+'|'.join(views['mobile'])+"' | split: '|'"]
    snippet += ["      else", "        assign images = '"+'|'.join(views['desktop'])+"' | split: '|'", "      endif"]
snippet += ['  endcase', '-%}', '{%- if as_json -%}{{- images | json -}}{%- else -%}{{- images[index] -}}{%- endif -%}']
save('snippets/sb-responsive-gallery.liquid', '\n'.join(snippet))

section = (before/'sections/sb-main-product.liquid').read_text(encoding='utf-8')
start = section.index('  {%- comment -%}\n    EVERY COLOUR CARRIES')
end = section.index('  {%- assign shown = 0 -%}', start)
section = section[:start]+section[end:]
start = section.index('    {"name": {{ cname | json }}')
end = section.index('  {%- endfor -%}', start)
# The old nested image loop ends before the color loop; use its complete tail.
end = section.index('    ]}', start)+len('    ]}')
section = section[:start]+'''    {"name": {{ cname | json }}, "hex": {{ hex | default: '' | json }}, "image": {{ vimg | image_url: width: 1200 | json }},
     "images": {% render 'sb-responsive-gallery', color: cname, as_json: true %},
     "mobileImages": {% render 'sb-responsive-gallery', color: cname, mobile: true, as_json: true %}}'''+section[end:]

stamp_start = section.index('          <div class="sb-gal__stamp"')
stamp_end = section.index('          </div>', stamp_start)+len('          </div>')
stamp = section[stamp_start:stamp_end]
section = section[:stamp_start]+section[stamp_end:]
start = section.index('              <div class="sb-gal__slide"')
end = section.index('              </div>', start)+len('              </div>')
section = section[:start]+'''              {%- capture desktop_src -%}{%- render 'sb-responsive-gallery', color: default_colour, index: forloop.index0 -%}{%- endcapture -%}
              {%- capture mobile_src -%}{%- render 'sb-responsive-gallery', color: default_colour, mobile: true, index: forloop.index0 -%}{%- endcapture -%}
              {%- if desktop_src == blank -%}{%- assign desktop_src = shot | image_url: width: 1200 -%}{%- endif -%}
              <div class="sb-gal__slide" {{ block.shopify_attributes }}>
                {%- if forloop.first -%}
'''+stamp+'''
                {%- endif -%}
                <picture>
                  <source media="(max-width: 989px)" data-sb-mobile-source srcset="{{ mobile_src | default: desktop_src | escape }}">
                  <img {% if forloop.first %}data-sb-hero-img{% endif %}
                    data-sb-gallery-index="{{ forloop.index0 }}"
                    src="{{ desktop_src | escape }}"
                    alt="{{ title_text | escape }} — {{ default_colour | escape }} — {{ block.settings.label | escape }}"
                    width="1164" height="1351"
                    {% if forloop.first %}fetchpriority="high"{% else %}loading="lazy"{% endif %}>
                </picture>
              </div>'''+section[end:]
save('sections/sb-main-product.liquid', section)

js = (before/'assets/sb-pdp.js').read_text(encoding='utf-8')
js = js.replace('      var want = px(src, 1200);', '''      var mobile = img.parentElement.querySelector('[data-sb-mobile-source]');
      var mobileSrc = c.mobileImages && c.mobileImages[i];
      if (mobile && mobile.getAttribute('srcset') !== (mobileSrc || src)) {
        mobile.setAttribute('srcset', mobileSrc || src);
      }
      var want = src;''')
js = js.replace("      img.alt = CFG.productTitle + ' - ' + c.name;", "      img.alt = CFG.productTitle + ' - ' + c.name + ' - ' + ['The legging', 'Flat tummy and support', 'A slimming look', 'No roll, no slip'][i];")
save('assets/sb-pdp.js', js)

css = (before/'assets/sb-pdp.css').read_text(encoding='utf-8')
css += '''
/* Responsive artwork: square mobile files, complete portrait desktop files.
   The offer belongs to the hero slide and scrolls away with it. */
.sb-gal__slide { position: relative; }
.sb-gal__slide picture { display: block; width: 100%; height: 100%; }
.sb-gal__slide picture img { width: 100%; height: 100%; object-fit: contain; object-position: center; }
@media (min-width: 990px) {
  .sb-gal__slide:first-child picture img { object-position: right center; }
}
@media (max-width: 989px) {
  .sb-gal__stage { padding-bottom: 36px; }
  .sb-gal__stage::after { display: none; }
  .sb-gal__stamp { width: 34%; height: auto; aspect-ratio: 1; max-width: 74px; top: 7px; left: 7px; box-shadow: none; }
  .sb-gal__dots { bottom: 14px; }
  .sb-gal__dot { background: #bbb; }
  .sb-gal__dot.is-on { background: var(--sb-ink); }
  .sb-gal__next { top: auto; bottom: 2px; transform: none; width: 32px; height: 32px; box-shadow: none; }
}
'''
save('assets/sb-pdp.css', css)
print('Prepared 4 files in', after)
