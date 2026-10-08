"""Push a 5th "Specifications" accordion tab to the LIVE main theme's
blocks/ai_gen_block_cab90a9.liquid asset.

Safe-by-design (mirrors push_block_highlights_live.py): GET the CURRENT live
asset, assert the anchor fragments are present exactly once (proves the live
bytes match our base -- aborts on drift), back up the pristine live content,
apply two surgical inserts to THAT live content, balance-check, PUT, sync mirror.

Edits (idempotent -- aborts if already applied):
  A. Add two metafield assigns (pdp_key_attributes, pdp_size_us_chart) to the
     top liquid sourcing block.
  B. Insert a new accordion item ("Specifications") before the accordion close.
     It renders a label/value spec table (Feature -> pills) + a US size
     conversion table, and ONLY appears when at least one metafield is present,
     so other products render identically to today.

Usage:
    PYTHONUTF8=1 python push_block_specs_live.py --dry-run
    PYTHONUTF8=1 python push_block_specs_live.py
"""
import json
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "blocks/ai_gen_block_cab90a9.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "blocks__ai_gen_block_cab90a9.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"
BACKUP_FILE = BACKUP_DIR / "blocks__ai_gen_block_cab90a9.PRE_SPECS.liquid"

MARKER = "pdp_key_attributes"   # presence => already patched

# ---- Edit A: add assigns to the top sourcing block -------------------------
OLD_A = (
    "  assign mf_care = _pdp.metafields.custom.pdp_care_text.value\n"
    "-%}"
)
NEW_A = (
    "  assign mf_care = _pdp.metafields.custom.pdp_care_text.value\n"
    "  assign mf_key_attrs = _pdp.metafields.custom.pdp_key_attributes.value\n"
    "  assign mf_size_us = _pdp.metafields.custom.pdp_size_us_chart.value\n"
    "-%}"
)

# ---- Edit B: insert new accordion item before the accordion close ----------
# Anchor = tab4 item close + accordion close + container close + element close.
OLD_B = (
    "      </div>\n"
    "    </div>\n"
    "  </div>\n"
    "</product-details-accordion-{{ ai_gen_id }}>"
)

NEW_TAB = """      {%- if mf_key_attrs != blank or mf_size_us != blank -%}
      <div class="ai-accordion-item-{{ ai_gen_id }}" data-accordion-item>
        <button class="ai-accordion-header-{{ ai_gen_id }}" aria-expanded="false">
          <h3 class="ai-accordion-title-{{ ai_gen_id }}">{{ block.settings.tab5_title | default: 'Specifications' }}</h3>
          <svg class="ai-accordion-icon-{{ ai_gen_id }}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
        </button>
        <div class="ai-accordion-content-{{ ai_gen_id }}">
          <div class="ai-accordion-content-inner-{{ ai_gen_id }}">
            {%- if mf_key_attrs != blank -%}
            <dl class="ai-spec-list-{{ ai_gen_id }}" style="margin:0 0 8px 0;padding:0;">
              {%- for row in mf_key_attrs -%}
                {%- assign _lbl = row.label | downcase -%}
                <div class="ai-spec-row-{{ ai_gen_id }}" style="display:flex;gap:16px;padding:10px 0;border-bottom:1px solid #e7e3d8;">
                  <dt style="flex:0 0 38%;max-width:38%;font-weight:600;color:#3a3a2e;">{{ row.label }}</dt>
                  <dd style="flex:1;margin:0;color:#555;">
                    {%- if _lbl == 'feature' -%}
                      <div class="ai-feature-grid-{{ ai_gen_id }}">
                        {%- assign _feats = row.value | split: ',' -%}
                        {%- for f in _feats -%}
                          <div class="ai-feature-pill-{{ ai_gen_id }}"><p class="ai-feature-text-{{ ai_gen_id }}">{{ f | strip }}</p></div>
                        {%- endfor -%}
                      </div>
                    {%- else -%}
                      {{ row.value }}
                    {%- endif -%}
                  </dd>
                </div>
              {%- endfor -%}
            </dl>
            {%- endif -%}
            {%- if mf_size_us != blank -%}
            <h4 class="ai-subsection-heading-{{ ai_gen_id }}">Size Conversion (US)</h4>
            <table class="ai-size-us-{{ ai_gen_id }}" style="width:100%;border-collapse:collapse;font-size:14px;">
              <thead>
                <tr>
                  <th style="text-align:left;padding:8px 10px;border-bottom:2px solid #6b6b4d;color:#3a3a2e;">Size</th>
                  <th style="text-align:left;padding:8px 10px;border-bottom:2px solid #6b6b4d;color:#3a3a2e;">US</th>
                </tr>
              </thead>
              <tbody>
                {%- for r in mf_size_us -%}
                <tr>
                  <td style="padding:8px 10px;border-bottom:1px solid #e7e3d8;">{{ r.size }}</td>
                  <td style="padding:8px 10px;border-bottom:1px solid #e7e3d8;">{{ r.us }}</td>
                </tr>
                {%- endfor -%}
              </tbody>
            </table>
            {%- endif -%}
          </div>
        </div>
      </div>
      {%- endif -%}
"""

NEW_B = (
    "      </div>\n"
    + NEW_TAB
    + "    </div>\n"
    "  </div>\n"
    "</product-details-accordion-{{ ai_gen_id }}>"
)


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def _replace_once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit("EDIT FAILED (%s): expected 1 match in LIVE asset, got %d "
                         "(live bytes drifted; aborting)" % (label, n))
    return src.replace(old, new)


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)

    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live = _req(asset_url, token)["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit("Asset not found: %s" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if MARKER in live:
        raise SystemExit("ABORT: live asset already contains '%s' (already patched)." % MARKER)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    patched = _replace_once(live, OLD_A, NEW_A, "A: assigns")
    patched = _replace_once(patched, OLD_B, NEW_B, "B: specifications tab")

    # liquid control-flow stays balanced
    assert patched.count("{%- if") + patched.count("{% if") == \
        patched.count("{%- endif") + patched.count("{% endif"), "if/endif unbalanced"
    assert patched.count("{%- for") + patched.count("{% for") == \
        patched.count("{%- endfor") + patched.count("{% endfor"), "for/endfor unbalanced"
    assert patched.count('data-accordion-item>') == 5, "expected 5 accordion items"
    assert "pdp_key_attributes" in patched and "pdp_size_us_chart" in patched
    print("applied 2 edits; new size %d bytes (%+d), accordion items now 5"
          % (len(patched), len(patched) - len(live)))

    if dry:
        i = patched.index("mf_key_attrs != blank or mf_size_us")
        print("\n--- inserted Specifications tab ---\n" + patched[i-40:i + 2400])
        print("\n[dry-run] not pushed.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK -> %s" % ASSET_KEY)
    REPO_FILE.write_text(patched, encoding="utf-8")
    print("synced repo mirror -> %s" % REPO_FILE)
    print("\nDONE. Revert by PUTting %s" % BACKUP_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])
