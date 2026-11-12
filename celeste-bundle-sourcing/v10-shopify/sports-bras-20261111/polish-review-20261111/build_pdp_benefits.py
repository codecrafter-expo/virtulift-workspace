"""V10-only four benefit labels/icons. Preserves all unrelated section bytes."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'before' / 'draft' / 'sections__clx-square-pdp-v10.liquid'
TARGET = ROOT.parent / 'after' / 'sections' / 'clx-square-pdp-v10.liquid'
original = SOURCE.read_bytes().decode('utf-8')
assert hashlib.md5(original.encode()).hexdigest() == '8bdb346c647402c28e348f4abde16c2d'

labels = [
    ('Tummy Control Waistband', '<path d="M8 3c2 3 2 5 1 8s-1 7 0 10M16 3c-2 3-2 5-1 8s1 7 0 10"/><path d="M2 11h5m-2-2 2 2-2 2m17-2h-5m2-2-2 2 2 2"/>'),
    ('Anti-Slip Waistband', '<path d="M4 10v9c5 2 11 2 16 0v-9M4 15c5 2 11 2 16 0"/><rect x="8" y="6" width="8" height="7" rx="1.5"/><path d="M10 6V4a2 2 0 0 1 4 0v2m-2 3v1"/>'),
    ('Ultra-Stretch Comfort', '<path d="M2 12h7m-4-3-3 3 3 3m17-3h-7m4-3 3 3-3 3M9 5c2 2 4 2 6 0M9 19c2-2 4-2 6 0M10 8v8m4-8v8"/>'),
    ('Perfect Fit For All', '<circle cx="12" cy="4" r="2"/><path d="m6 9 4-1h4l4 1 2 5-3 1-1-3v8h-3v-5h-2v5H8v-8l-1 3-3-1 2-5Z"/>'),
]
items=[]
for label, icon in labels:
    items.append('<li class="clx-sq-benefit"><span class="clx-sq-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'+icon+'</svg></span><span class="clx-sq-benefit-text">'+label+'</span></li>')
markup = '<ul class="clx-sq-benefits v10-product-benefits" aria-label="Product benefits">\n    '+'\n    '.join(items)+'\n  </ul>'
pattern=r'  \{%- if sq_benefit_total > 0 -%\}\n  <ul class="clx-sq-benefits[\s\S]*?</ul>\n  \{%- endif -%\}'
matches=list(re.finditer(pattern, original))
assert len(matches)==1, 'Expected one exact V10 benefit block'
old=matches[0].group()
updated=original.replace(old,'  '+markup,1)
prefix='body #MainContent #shopify-section-{{ section.id }}.clx-v10.clx-sqp .v10-product-benefits'
css='''<style>
/* V10 product benefits: two rows, exact concise labels; no other PDP layout changes. */
PREFIX{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;column-gap:10px!important;row-gap:9px!important;list-style:none!important;margin:0!important;padding:0!important}
PREFIX .clx-sq-benefit{display:flex!important;align-items:center!important;gap:5px!important;min-width:0!important;margin:0!important;padding:0!important;min-height:20px!important}
PREFIX .clx-sq-benefit-text{font-family:"DM Sans",Arial,sans-serif!important;font-size:12.5px!important;font-weight:500!important;line-height:1.35!important;letter-spacing:0!important;white-space:nowrap!important;color:#111!important}
PREFIX .clx-sq-ico{display:flex!important;align-items:center!important;justify-content:center!important;flex:0 0 16px!important;width:16px!important;height:16px!important;color:#009370!important}
PREFIX .clx-sq-ico svg{display:block!important;width:16px!important;height:16px!important;max-width:16px!important;color:#009370!important;stroke:#009370!important;fill:none!important}
@media(max-width:1023px){PREFIX .clx-sq-benefit-text{font-size:12px!important}}
@media(max-width:379px){PREFIX{grid-template-columns:1.06fr .94fr!important;column-gap:6px!important}PREFIX .clx-sq-benefit{gap:3px!important}PREFIX .clx-sq-benefit-text{font-size:11.5px!important;letter-spacing:-.22px!important}PREFIX .clx-sq-ico{flex-basis:14px!important;width:14px!important;height:14px!important}PREFIX .clx-sq-ico svg{width:14px!important;height:14px!important;max-width:14px!important}}
</style>
'''.replace('PREFIX',prefix)
assert updated.count('{% schema %}')==1
updated=updated.replace('{% schema %}',css+'\n{% schema %}',1)
assert updated.replace(css+'\n','',1).replace('  '+markup,old,1)==original
assert original.split('{% schema %}')[1]==updated.split('{% schema %}')[1]
TARGET.write_bytes(updated.encode('utf-8'))
(ROOT/'pdp-benefits-markup.html').write_text(markup,encoding='utf-8')
(ROOT/'pdp-benefits.css').write_text(css,encoding='utf-8')
audit={'source':str(SOURCE),'target':str(TARGET),'labels':[x[0] for x in labels],
       'sourceMd5':hashlib.md5(original.encode()).hexdigest(),'outputMd5':hashlib.md5(updated.encode()).hexdigest(),
       'scope':'Only main V10 benefit markup plus scoped CSS; under-ATC assurances unchanged',
       'schemaUnchanged':True,'allOtherBytesReversible':True,'columns':2,'rows':2,'labelsNeverWrap':True,'iconColour':'#009370'}
(ROOT/'pdp-benefits-build.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit))
