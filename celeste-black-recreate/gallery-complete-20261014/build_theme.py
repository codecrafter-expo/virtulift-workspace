"""Build the gallery, default pickers and text repairs from the verified draft snapshot."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BEFORE = ROOT / 'before'
AFTER = ROOT / 'after'
jobs = json.loads((ROOT / 'generation-jobs.json').read_text())
benefits = json.loads((ROOT.parent / 'callouts-2026-10-13/background-uniform-20261013/responsive-shopify-images.json').read_text())
uploads = {}
for f in (ROOT / 'uploads').glob('*.json'):
    r = json.loads(f.read_text())
    uploads[(r['layout'], r['key'])] = r['url']

galleries = {}
for color in dict.fromkeys(j['color'] for j in jobs):
    rows = sorted([j for j in jobs if j['color'] == color], key=lambda j:j['originalIndex'])
    layouts = {}
    for layout in ['mobile', 'desktop']:
        urls = []
        for j in rows:
            key = j['key'] + ('-desktop' if layout == 'desktop' else '')
            if layout == 'mobile' or (ROOT / 'records-desktop' / (key + '.json')).exists():
                url = uploads[(layout, key)]
            else:
                # Only untouched, already unbranded original portraits are reused.
                assert key not in {x['key'] for x in json.loads((ROOT/'desktop-retouch-jobs.json').read_text())}, key
                url = j['sourceUrl']
            urls.append(url)
            if j['hero']:
                urls.extend(benefits[color][layout][1:4])
        layouts[layout] = urls
    labels = ['The legging', 'A Slimming Look', 'Flat tummy and support', 'No roll, no slip']
    labels += ['Product photo ' + str(j['originalIndex'] + 1) for j in rows if not j['hero']]
    assert len(layouts['mobile']) == len(layouts['desktop']) == len(labels)
    galleries[color] = {**layouts, 'labels':labels, 'sourceMediaIds':[j['mediaId'] for j in rows]}
(ROOT/'gallery-manifest.json').write_text(json.dumps(galleries, indent=2))

snippet = ["{%- liquid", "  case color"]
for color, g in galleries.items():
    snippet += [f"    when '{color}'", "      if mobile", "        assign images = '" + '|'.join(g['mobile']) + "' | split: '|'", "      else", "        assign images = '" + '|'.join(g['desktop']) + "' | split: '|'", "      endif", "      assign labels = '" + '|'.join(g['labels']) + "' | split: '|'"]
snippet += ["  endcase", "-%}", "{%- if as_count -%}{{- images.size -}}{%- elsif as_labels -%}{{- labels | json -}}{%- elsif label -%}{{- labels[index] -}}{%- elsif as_json -%}{{- images | json -}}{%- else -%}{{- images[index] -}}{%- endif -%}"]

js = (BEFORE/'assets/sb-pdp.js').read_text(encoding='utf-8')
start = js.index('  function paintGallery(c)')
end = js.index('  /* --------------------------------------------------------------- paint */',start)
client = (ROOT/'gallery-client.js').read_text()
js = js[:start] + client + '\n' + js[end:]
js = js.replace("  function mark(i) {", "  function mark(i) {\n    galleryIndex = i;")
js = js.replace("d.classList.toggle('is-on', n === i);", "d.classList.toggle('is-on', n === i); d.setAttribute('aria-pressed', n === i ? 'true' : 'false');")
js = js.replace("t.setAttribute('aria-selected'", "t.setAttribute('aria-pressed'")
needle = "  /* --------------------------------------------------------------- picker */"
resize = """  // Retain the active photo across orientation and mobile/desktop changes.
  if (el.track && window.ResizeObserver) {
    var galleryWidth = el.track.clientWidth;
    new ResizeObserver(function () {
      var width = el.track.clientWidth;
      if (width === galleryWidth) return;
      galleryWidth = width;
      clearTimeout(tick);
      el.track.scrollTo({ left: Math.min(slideW() * galleryIndex, maxScroll()), behavior: 'instant' });
    }).observe(el.track);
  }

"""
js = js.replace(needle,resize+needle)
js = js.replace("  var el = {", "  // Both color choices are exposed on first entry; they remain independent.\n  state.freeColor = state.color;\n\n  var el = {")
js = js.replace("      el.freeBlock.hidden = !open;", "      el.freeBlock.hidden = !open;\n      el.freeToggle.setAttribute('aria-expanded', open ? 'true' : 'false');")
# Remove obsolete comments describing the previous multi-tile gallery.
js = re.sub(r'  /\* A SLIDE IS NO LONGER THE WIDTH OF THE TRACK\..*?\*/', '  /* Every slide fills the visible gallery frame. */', js, flags=re.S)
js = re.sub(r'  /\* With two and a bit tiles.*?\*/', '  /* Clamp the final frame to account for fractional browser widths. */', js, flags=re.S)
js = re.sub(r'  /\*[^/]*Only the hero used to change.*?\*/', '', js, flags=re.S)

section = (BEFORE/'sections/sb-main-product.liquid').read_text(encoding='utf-8')
section = section.replace('"image": {{ vimg | image_url: width: 1200 | json }}', '"image": {% capture corrected_hero %}{% render \'sb-responsive-gallery\', color: cname, index: 0 %}{% endcapture %}{{ corrected_hero | json }}')
section = section.replace('"mobileImages": {% render \'sb-responsive-gallery\', color: cname, mobile: true, as_json: true %}}', '"mobileImages": {% render \'sb-responsive-gallery\', color: cname, mobile: true, as_json: true %},\n     "labels": {% render \'sb-responsive-gallery\', color: cname, as_labels: true %}}')
start = section.index('      <div class="sb-gal">')
end = section.index('      {%- comment -%} ---------------------------------------- the buy box',start)
markup = '''      <div class="sb-gal" role="region" aria-label="Product photo gallery">
        {%- capture gallery_count -%}{%- render 'sb-responsive-gallery', color: default_colour, as_count: true -%}{%- endcapture -%}
        {%- assign gallery_last = gallery_count | plus: 0 | minus: 1 -%}
        <div class="sb-gal__stage">
          <div class="sb-gal__track" data-sb-track>
            {%- for gallery_i in (0..gallery_last) -%}
              {%- capture desktop_src -%}{%- render 'sb-responsive-gallery', color: default_colour, index: gallery_i -%}{%- endcapture -%}
              {%- capture mobile_src -%}{%- render 'sb-responsive-gallery', color: default_colour, mobile: true, index: gallery_i -%}{%- endcapture -%}
              {%- capture photo_label -%}{%- render 'sb-responsive-gallery', color: default_colour, label: true, index: gallery_i -%}{%- endcapture -%}
              <div class="sb-gal__slide" role="group" aria-label="{{ forloop.index }} of {{ gallery_count }}">
                <picture>
                  <source media="(max-width: 989px)" data-sb-mobile-source srcset="{{ mobile_src | escape }}">
                  <img {% if forloop.first %}data-sb-hero-img{% endif %} data-sb-gallery-index="{{ gallery_i }}"
                    src="{{ desktop_src | escape }}" alt="{{ title_text | escape }} - {{ default_colour | escape }} - {{ photo_label | escape }}"
                    width="1164" height="1351" {% if forloop.first %}fetchpriority="high"{% else %}loading="lazy"{% endif %}>
                </picture>
              </div>
            {%- endfor -%}
          </div>
          <div class="sb-gal__dots" role="group" aria-label="Choose product photo">
            {%- for gallery_i in (0..gallery_last) -%}
              <button type="button" class="sb-gal__dot{% if forloop.first %} is-on{% endif %}" data-sb-dot="{{ gallery_i }}"
                aria-pressed="{% if forloop.first %}true{% else %}false{% endif %}" aria-label="Photo {{ forloop.index }} of {{ gallery_count }}"></button>
            {%- endfor -%}
          </div>
          <button type="button" class="sb-gal__next" data-sb-next aria-label="Next photo">
            <svg viewBox="0 0 10 16" fill="none" aria-hidden="true"><path d="m1.5 1 7 7-7 7" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </button>
        </div>
        <div class="sb-gal__tabs" role="group" aria-label="Choose product photo">
          {%- for gallery_i in (0..gallery_last) -%}
            {%- capture thumb_src -%}{%- render 'sb-responsive-gallery', color: default_colour, index: gallery_i -%}{%- endcapture -%}
            <button type="button" class="sb-gal__tab{% if forloop.first %} is-on{% endif %}" data-sb-tab="{{ gallery_i }}"
              aria-pressed="{% if forloop.first %}true{% else %}false{% endif %}" aria-label="Photo {{ forloop.index }} of {{ gallery_count }}">
              <img src="{{ thumb_src | escape }}" alt="" width="64" height="74" loading="lazy">
            </button>
          {%- endfor -%}
        </div>
      </div>

'''
section = section[:start] + markup + section[end:]
section = section.replace('<div class="sb-main" data-sb-pdp>', '<div class="sb-main is-free-open" data-sb-pdp>')
section = section.replace('<div class="sb-free" data-sb-free-block hidden>', '<div class="sb-free is-open" id="sb-free-{{ section.id }}" data-sb-free-block>')
section = section.replace('data-sb-free-toggle>{{ section.settings.link_different | escape }}', 'data-sb-free-toggle aria-expanded="true" aria-controls="sb-free-{{ section.id }}">{{ section.settings.link_same | escape }}')
# Repair legacy UTF-8 text that was previously interpreted as Windows-1252.
repairs={chr(0xc2)+chr(0xb7):chr(0xb7), chr(0xe2)+chr(0x201e)+chr(0xa2):chr(0x2122), chr(0xe2)+chr(0x20ac)+chr(0x2122):chr(0x2019), chr(0xe2)+chr(0x20ac)+chr(0x201d):chr(0x2014)}
for broken,correct in repairs.items():section=section.replace(broken,correct)
# HTML entities keep separator dots stable through shell/file encodings.
section=section.replace(' '+chr(0xb7)+' <',' &middot; <')
template=(BEFORE/'templates/product.simple-bogo.json').read_text(encoding='utf-8')
for broken,correct in repairs.items():template=template.replace(broken,correct)
json_start=template.index('{')
template=template[:json_start]+json.dumps(json.loads(template[json_start:]),indent=2,ensure_ascii=True)+'\n'
css = (BEFORE/'assets/sb-pdp.css').read_text() + '\n' + (ROOT/'gallery.css').read_text()
files = {'assets/sb-pdp.js':js, 'assets/sb-pdp.css':css, 'sections/sb-main-product.liquid':section, 'snippets/sb-responsive-gallery.liquid':'\n'.join(snippet)+'\n','templates/product.simple-bogo.json':template}
for name,content in files.items():
    target=AFTER/name
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(content,encoding='utf-8')
print('Built',len(files),'theme files;',sum(len(g['labels']) for g in galleries.values()),'slides across',len(galleries),'colors')
