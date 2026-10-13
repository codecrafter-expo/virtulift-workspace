"""Build only the unpublished simple-BOGO gallery from fresh theme snapshots."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BEFORE, AFTER = ROOT / 'fresh-before', ROOT / 'theme-after'
def save(name, value):
    path = AFTER / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.rstrip() + '\n', encoding='utf-8', newline='\n')

section = (BEFORE / 'sections/sb-main-product.liquid').read_text(encoding='utf-8')
start = section.index('                {%- if forloop.first -%}\n          <div class="sb-gal__stamp"')
end = section.index('                {%- endif -%}', start) + len('                {%- endif -%}\n')
stamp = section[start:end].split('\n', 1)[1].rsplit('                {%- endif -%}', 1)[0]
section = section[:start] + section[end:]
section = section.replace('          <div class="sb-gal__track" data-sb-track>', stamp + '\n          <div class="sb-gal__track" data-sb-track>', 1)
section = section.replace('{ "type": "shot", "settings": { "label": "Flat tummy" } },\n        { "type": "shot", "settings": { "label": "Pockets" } }', '{ "type": "shot", "settings": { "label": "Pockets" } },\n        { "type": "shot", "settings": { "label": "Flat tummy" } }')
save('sections/sb-main-product.liquid', section)

js = (BEFORE / 'assets/sb-pdp.js').read_text(encoding='utf-8')
old = "['The legging', 'Flat tummy and support', 'A slimming look', 'No roll, no slip']"
assert old in js
save('assets/sb-pdp.js', js.replace(old, "['The legging', 'A slimming look', 'Flat tummy and support', 'No roll, no slip']"))

template = (BEFORE / 'templates/product.simple-bogo.json').read_text(encoding='utf-8')
old = '"shot_1",\n        "shot_2",\n        "shot_3",\n        "shot_4"'
assert old in template
save('templates/product.simple-bogo.json', template.replace(old, '"shot_1",\n        "shot_3",\n        "shot_2",\n        "shot_4"', 1))

css = (BEFORE / 'assets/sb-pdp.css').read_text(encoding='utf-8')
css = css[:css.index('/* Responsive artwork: square mobile files')]
css += '''/* Opaque photographs preserve natural shadows and match the reference backdrop.
   The stamp belongs to the frame. Its reserved top rail never covers a photo. */
.sb-gal__stage { --sb-gallery-bg: #d8dfe3; padding-top: 62px; background: var(--sb-gallery-bg); }
.sb-gal__stage::after { display: none; }
.sb-gal__track, .sb-gal__slide, .sb-gal__slide picture { background: var(--sb-gallery-bg); }
.sb-gal__slide { position: relative; }
.sb-gal__slide picture { display: block; width: 100%; height: 100%; }
.sb-gal__slide picture img { width: 100%; height: 100%; object-fit: contain; object-position: center; }
@media (min-width: 990px) { .sb-gal__track { aspect-ratio: 1164 / 1351; } }
.sb-gal__stage > .sb-gal__stamp {
  top: 12px; left: 14px; width: auto; height: 38px; max-width: none; aspect-ratio: auto;
  padding: 0 14px; flex-direction: row; gap: 4px; border-radius: 5px;
  transform: rotate(-2deg); box-shadow: none;
}
.sb-gal__stage > .sb-gal__stamp i,
.sb-gal__stage > .sb-gal__stamp b,
.sb-gal__stage > .sb-gal__stamp b + b { font-size: 16px; line-height: 1; letter-spacing: 0; margin: 0; }
.sb-gal__stamp i::after { content: ','; }
@media (max-width: 989px) {
  .sb-gal__stage { padding-top: 46px; padding-bottom: 36px; }
  .sb-gal__stage > .sb-gal__stamp { top: 8px; left: 10px; height: 28px; padding: 0 10px; gap: 3px; }
  .sb-gal__stage > .sb-gal__stamp i,
  .sb-gal__stage > .sb-gal__stamp b,
  .sb-gal__stage > .sb-gal__stamp b + b { font-size: 12px; }
  .sb-gal__dots { bottom: 14px; }
  .sb-gal__dot { background: #92999d; }
  .sb-gal__dot.is-on { background: var(--sb-ink); }
  .sb-gal__next { top: auto; bottom: 2px; transform: none; width: 32px; height: 32px; box-shadow: none; }
}
'''
save('assets/sb-pdp.css', css)

mapping_path = ROOT / 'responsive-shopify-images.json'
if mapping_path.exists():
    mapping = json.loads(mapping_path.read_text(encoding='utf-8'))
    lines = ["{%- liquid", "  assign images = '' | split: '|'", '  case color']
    for color, views in mapping.items():
        lines += [f"    when '{color}'", '      if mobile', "        assign images = '" + '|'.join(views['mobile']) + "' | split: '|'", '      else', "        assign images = '" + '|'.join(views['desktop']) + "' | split: '|'", '      endif']
    lines += ['  endcase', '-%}', '{%- if as_json -%}{{- images | json -}}{%- else -%}{{- images[index] -}}{%- endif -%}']
    save('snippets/sb-responsive-gallery.liquid', '\n'.join(lines))
print('Theme prepared; CDN snippet requires complete upload mapping.')
