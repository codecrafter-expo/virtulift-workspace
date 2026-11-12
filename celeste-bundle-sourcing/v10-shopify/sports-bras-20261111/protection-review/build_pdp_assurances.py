"""Patch only the fresh V10 PDP Add to Cart reassurance block.

Input is the Shopify draft readback. Does not write to Shopify or shared snippets.
"""
from pathlib import Path
import hashlib, json, re

ROOT = Path(__file__).resolve().parent.parent
BEFORE = ROOT / "protection-review/before/sections__clx-square-pdp-v10.liquid"
OUTPUT = ROOT / "after/sections/clx-square-pdp-v10.liquid"
REVIEW = ROOT / "protection-review"
source = BEFORE.read_text(encoding="utf-8")
pattern = r'  <ul class="clx-ship__trust v10-atc-trust">[\s\S]*?  </ul>'
matches = list(re.finditer(pattern, source))
assert len(matches) == 1, "Expected exactly one under-ATC reassurance block"
old = matches[0].group(0)
assert "sq_ship_trust_1" in old and "sq_ship_trust_2" in old

items = [
    ("Secure", "Payments",
     '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><path d="M12 14v3"/>'),
    ("Customer", "Support",
     '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><rect x="2" y="11" width="4" height="8" rx="2"/><rect x="18" y="11" width="4" height="8" rx="2"/><path d="M20 19a3 3 0 0 1-3 3h-3"/><path d="M10 22h4"/>'),
    ("30-Day", "Guarantee",
     '<circle cx="12" cy="12" r="9"/><path d="M15 8.5h-4.5a2 2 0 0 0 0 4H13a2 2 0 0 1 0 4H8.5"/><path d="M12 6.5v12"/>'),
    ("Free", "Shipping",
     '<path d="M14 18V5H3v13h2m4 0h6"/><path d="M14 9h4l3 4v5h-2"/><path d="M14 13h7"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
]
new = '  <ul class="v10-atc-assurances" aria-label="Shopping benefits">\n'
for first, second, icon in items:
    new += ('    <li>\n'
            '      <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + icon + '</svg>\n'
            '      <span>' + first + '<br>' + second + '</span>\n'
            '    </li>\n')
new += '  </ul>'

css = """<!-- V10 scoped under-ATC assurances: four equally spaced columns. -->
<style data-v10-atc-assurances>
.clx-v10 .v10-atc-assurances {
  display:grid;
  grid-template-columns:repeat(4,minmax(0,1fr));
  align-items:start;
  gap:8px;
  list-style:none;
  margin:14px 0 0;
  padding:0;
  width:100%;
  color:#07594b;
}
.clx-v10 .v10-atc-assurances > li {
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:flex-start;
  gap:6px;
  min-width:0;
  margin:0;
  padding:0;
  text-align:center;
}
.clx-v10 .v10-atc-assurances > li::before,
.clx-v10 .v10-atc-assurances > li::after { content:none; }
.clx-v10 .v10-atc-assurances svg {
  display:block;
  flex:none;
  width:24px;
  height:24px;
  color:#07594b !important;
  stroke:#07594b !important;
}
.clx-v10 .v10-atc-assurances span {
  display:block;
  margin:0;
  padding:0;
  font-family:inherit;
  font-size:12px;
  font-weight:500;
  line-height:1.35;
  letter-spacing:0;
  white-space:nowrap;
}
@media (max-width:359px) {
  .clx-v10 .v10-atc-assurances { gap:5px; }
  .clx-v10 .v10-atc-assurances span { font-size:11px; }
}
</style>
"""
assert '<style data-v10-atc-assurances>' not in source
assert source.count('{% schema %}') == 1
result = source.replace(old, new, 1).replace('{% schema %}', css + '\n{% schema %}', 1)
# Prove the patch changed only the reassurance markup and appended scoped CSS.
restored = result.replace(new, old, 1).replace(css + '\n', '', 1)
assert restored == source
assert result.split('{% schema %}',1)[1] == source.split('{% schema %}',1)[1]
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(result, encoding="utf-8", newline="")
(REVIEW / "pdp-assurances-markup.html").write_text(new, encoding="utf-8", newline="")
(REVIEW / "pdp-assurances.css").write_text(css, encoding="utf-8", newline="")
audit = {
  "theme_key":"sections/clx-square-pdp-v10.liquid",
  "scope":"V10 PDP under-ATC assurances only; no template/settings/shared snippet change",
  "source":str(BEFORE), "output":str(OUTPUT),
  "source_md5":hashlib.md5(BEFORE.read_bytes()).hexdigest(),
  "output_md5":hashlib.md5(OUTPUT.read_bytes()).hexdigest(),
  "only_expected_regions_changed":restored==source,
  "schema_unchanged":True,
  "claims":[first+" "+second for first,second,_ in items],
  "columns":4, "icon_pixels":24, "max_lines_per_claim":2,
  "icon_colour":"#07594b", "new_24_7_claim":False,
  "deployment":"not performed by this script"
}
(REVIEW / "pdp-assurances-build.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
print(json.dumps(audit))
