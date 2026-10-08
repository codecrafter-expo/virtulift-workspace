"""Deploy 3 PDP features to the LIVE theme (safe anchored-edit pattern):

A. Main PDP section: comma-format the review count + optional
   custom.pdp_rating_suffix text ("- 3,000+ Satisfied Customers") after it
   (desktop block + mobile header). Products without the metafield render
   exactly as before.
B. Reviews section: same formatting/suffix on the headline count (Liquid +
   the JS overrides), so header and reviews section agree.
C. Reviews section: "Write a Review" button + modal form that POSTs to
   Shopify's native /contact form (form_type=contact) -> lands in the store
   email for moderation; success banner on ?contact_posted=true return.

Backups: _orig/*.PRE_SUFFIXWRITE.liquid. Idempotent (marker-guarded).
"""
import json
import sys
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

RUN_ROOT = hc.OUTPUT.parent
MARKER = "pdp_rating_suffix"

FMT_MAIN = ("{%% assign _rcs = %(var)s | append: '' %%}"
            "{%% if _rcs.size > 3 %%}{%% assign _rccut = _rcs.size | minus: 3 %%}"
            "{%% assign _rch = _rcs | slice: 0, _rccut %%}"
            "{%% assign _rct = _rcs | slice: _rccut, 3 %%}"
            "{{ _rch }},{{ _rct }}{%% else %%}{{ _rcs }}{%% endif %%}")
SUFFIX_MAIN = ("{% if mf_rating_suffix != blank %} <span class=\"pdp-rating-suffix\" "
               "style=\"color:#555;\">&middot; {{ mf_rating_suffix }}</span>{% endif %}")

MODAL = """
        <div class="cr-write-modal" data-cr-write-modal hidden>
          <div class="cr-write-backdrop" data-cr-write-close></div>
          <div class="cr-write-panel" role="dialog" aria-modal="true" aria-label="Write a review">
            <button type="button" class="cr-write-x" data-cr-write-close aria-label="Close">&times;</button>
            <h3 class="cr-write-title">Write a Review</h3>
            <p class="cr-write-sub">Our team checks every review before it appears on the site.</p>
            <form method="post" action="/contact#celeste-reviews" accept-charset="UTF-8">
              <input type="hidden" name="form_type" value="contact">
              <input type="hidden" name="utf8" value="&#10003;">
              <input type="hidden" name="contact[Subject]" value="PRODUCT REVIEW: {{ product.title | escape }}">
              <input type="hidden" name="contact[Product handle]" value="{{ product.handle }}">
              <label class="cr-write-field">Your name<input type="text" name="contact[Name]" required></label>
              <label class="cr-write-field">Email<input type="email" name="contact[email]" required></label>
              <label class="cr-write-field">Rating
                <select name="contact[Rating]" required>
                  <option value="5 / 5">&#9733;&#9733;&#9733;&#9733;&#9733; &mdash; Love it</option>
                  <option value="4 / 5">&#9733;&#9733;&#9733;&#9733; &mdash; Like it</option>
                  <option value="3 / 5">&#9733;&#9733;&#9733; &mdash; It's OK</option>
                  <option value="2 / 5">&#9733;&#9733; &mdash; Not great</option>
                  <option value="1 / 5">&#9733; &mdash; Poor</option>
                </select>
              </label>
              <label class="cr-write-field">Size purchased (optional)<input type="text" name="contact[Size purchased]"></label>
              <label class="cr-write-field">Your review<textarea name="contact[body]" rows="5" required placeholder="How's the fit, fabric, and feel?"></textarea></label>
              <button type="submit" class="cr-btn cr-btn-primary cr-write-submit">Submit review</button>
            </form>
          </div>
        </div>
        <style>
          .cr-write-modal{position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center}
          .cr-write-modal[hidden]{display:none}
          .cr-write-backdrop{position:absolute;inset:0;background:rgba(0,0,0,.5)}
          .cr-write-panel{position:relative;background:var(--cr-bg,#fff);color:var(--cr-text,#222);border-radius:12px;max-width:480px;width:calc(100% - 32px);max-height:88vh;overflow:auto;padding:24px}
          .cr-write-x{position:absolute;top:10px;right:14px;border:0;background:none;font-size:26px;cursor:pointer;color:inherit}
          .cr-write-title{margin:0 0 4px;font-size:20px}
          .cr-write-sub{margin:0 0 14px;font-size:13px;color:var(--cr-muted,#777)}
          .cr-write-field{display:block;margin:0 0 12px;font-size:13px;font-weight:600}
          .cr-write-field input,.cr-write-field select,.cr-write-field textarea{display:block;width:100%;margin-top:4px;padding:9px 10px;border:1px solid #d5d1c6;border-radius:8px;font:inherit;font-weight:400;background:#fff;color:#222}
          .cr-write-submit{width:100%;margin-top:4px}
          .cr-write-thanks{background:#e8f0e2;border:1px solid #b9cfa6;color:#2f4a1e;border-radius:10px;padding:12px 16px;margin:0 0 16px;font-size:14px}
        </style>
        <script>
          (function(){
            var modal=document.querySelector('[data-cr-write-modal]');
            if(!modal)return;
            document.querySelectorAll('[data-cr-write-open]').forEach(function(b){
              b.addEventListener('click',function(){modal.hidden=false;document.body.style.overflow='hidden';});
            });
            modal.querySelectorAll('[data-cr-write-close]').forEach(function(b){
              b.addEventListener('click',function(){modal.hidden=true;document.body.style.overflow='';});
            });
            if(/contact_posted=true/.test(location.search)){
              var n=document.createElement('div');n.className='cr-write-thanks';
              n.textContent='Thanks! Your review was submitted and is pending moderation.';
              var host=document.querySelector('.celeste-reviews');
              if(host){host.insertBefore(n,host.firstChild);n.scrollIntoView({block:'center'});}
              try{history.replaceState(null,'',location.pathname+location.hash);}catch(e){}
            }
          })();
        </script>
"""

MAIN_EDITS = [
    # assign the suffix metafield with the other top-of-file assigns
    ("{% assign mf_size_chart_data = selected_product.metafields.custom.pdp_size_chart_data.value %}",
     "{% assign mf_size_chart_data = selected_product.metafields.custom.pdp_size_chart_data.value %}\n"
     "{% assign mf_rating_suffix = selected_product.metafields.custom.pdp_rating_suffix.value %}"),
    # desktop rating block
    ('<a href="{{ reviews_url }}" class="pdp-review-count">({{ review_count_value }})</a>',
     '<a href="{{ reviews_url }}" class="pdp-review-count">(' +
     (FMT_MAIN % {"var": "review_count_value"}) + ')</a>' + SUFFIX_MAIN),
    # mobile header rating row
    ('<a href="{{ mobile_reviews_link }}" class="pdp-review-count">({{ mobile_review_count }})</a>',
     '<a href="{{ mobile_reviews_link }}" class="pdp-review-count">(' +
     (FMT_MAIN % {"var": "mobile_review_count"}) + ')</a>' + SUFFIX_MAIN),
]

REV_EDITS = [
    # extend the override assigns with suffix + comma-formatted count
    ("  if cr_ovr_count != blank\n    assign cr_display_count = cr_ovr_count\n  endif\n%}",
     "  if cr_ovr_count != blank\n    assign cr_display_count = cr_ovr_count\n  endif\n"
     "  assign cr_ovr_suffix = product.metafields.custom.pdp_rating_suffix.value\n"
     "  assign _crs = cr_display_count | append: ''\n"
     "  if _crs.size > 3\n"
     "    assign _crcut = _crs.size | minus: 3\n"
     "    assign _crh = _crs | slice: 0, _crcut\n"
     "    assign _crt = _crs | slice: _crcut, 3\n"
     "    assign cr_display_count_fmt = _crh | append: ',' | append: _crt\n"
     "  else\n"
     "    assign cr_display_count_fmt = _crs\n"
     "  endif\n%}"),
    # headline count -> formatted
    ("({{ cr_display_count }}){% elsif cr_csv_options != blank %}",
     "({{ cr_display_count_fmt }}){% elsif cr_csv_options != blank %}"),
    # suffix span after the count span
    ("{{ section.settings.review_count_text | escape }}{% endif %}</span>",
     "{{ section.settings.review_count_text | escape }}{% endif %}</span>"
     "{% if cr_ovr_suffix != blank %} <span class=\"cr-count\" data-cr-rating-suffix>&middot;&nbsp;{{ cr_ovr_suffix }}</span>{% endif %}"),
    # JS overrides -> formatted
    ("totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count }})'{% else %}`(${summary.count.toLocaleString()})`{% endif %};",
     "totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count_fmt }})'{% else %}`(${summary.count.toLocaleString()})`{% endif %};"),
    ("totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count }})'{% else %}(blockCount ? `(${blockCount.toLocaleString()})` : ''){% endif %};",
     "totalCountEl.textContent = {% if cr_ovr_count != blank %}'({{ cr_display_count_fmt }})'{% else %}(blockCount ? `(${blockCount.toLocaleString()})` : ''){% endif %};"),
    ("`Showing ${showing} of {% if cr_ovr_count != blank %}{{ cr_display_count }}{% else %}${matched.length}{% endif %} reviews`",
     "`Showing ${showing} of {% if cr_ovr_count != blank %}{{ cr_display_count_fmt }}{% else %}${matched.length}{% endif %} reviews`"),
    ("`Based on {% if cr_ovr_count != blank %}{{ cr_display_count }} fit responses{% else %}${fitTotal.toLocaleString()} fit ${fitTotal === 1 ? 'response' : 'responses'}{% endif %}`",
     "`Based on {% if cr_ovr_count != blank %}{{ cr_display_count_fmt }} fit responses{% else %}${fitTotal.toLocaleString()} fit ${fitTotal === 1 ? 'response' : 'responses'}{% endif %}`"),
    # write-review button (always available)
    ('        <div class="cr-actions">\n          {% if section.settings.enable_write_review and section.settings.write_review_url != blank %}',
     '        <div class="cr-actions">\n          <button type="button" class="cr-btn cr-btn-primary" data-cr-write-open aria-haspopup="dialog">Write a Review</button>\n          {% if section.settings.enable_write_review and section.settings.write_review_url != blank %}'),
    # modal + css + js after the actions div
    ('          {% if section.settings.view_all_url != blank %}\n            <a class="cr-btn" href="{{ section.settings.view_all_url }}">\n              {{ section.settings.view_all_text | escape }}\n            </a>\n          {% endif %}\n        </div>',
     '          {% if section.settings.view_all_url != blank %}\n            <a class="cr-btn" href="{{ section.settings.view_all_url }}">\n              {{ section.settings.view_all_text | escape }}\n            </a>\n          {% endif %}\n        </div>\n' + MODAL),
]

FILES = [
    ("sections/shopdev-halara-legging-product-page-new.liquid",
     "sections__shopdev-halara-legging-product-page-new.liquid", MAIN_EDITS),
    ("sections/celeste-product-reviews.liquid",
     "sections__celeste-product-reviews.liquid", REV_EDITS),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    mt = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", mt["name"], mt["id"])

    for asset_key, mirror, edits in FILES:
        live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (mt["id"], asset_key),
                    token)["asset"]["value"]
        print("\n== %s (%d bytes)" % (asset_key, len(live)))
        if MARKER in live:
            print("   already patched -- skipping")
            continue
        backup = RUN_ROOT / "theme_live" / "_orig" / mirror.replace(".liquid", ".PRE_SUFFIXWRITE.liquid")
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_text(live, encoding="utf-8")
        patched = live
        for i, (old, new) in enumerate(edits):
            n = patched.count(old)
            if n != 1:
                raise SystemExit("EDIT %d FAILED in %s: %d matches for %.70r"
                                 % (i, asset_key, n, old))
            patched = patched.replace(old, new)
        assert patched.count("{% if") + patched.count("{%- if") == \
            patched.count("{% endif") + patched.count("{%- endif"), "if/endif unbalanced " + asset_key
        print("   %d edits applied (%+d bytes)" % (len(edits), len(patched) - len(live)))
        if dry:
            continue
        _req(base + "/themes/%s/assets.json" % mt["id"], token, "PUT",
             {"asset": {"key": asset_key, "value": patched}})
        (RUN_ROOT / "theme_live" / mirror).write_text(patched, encoding="utf-8")
        print("   PUT live OK + mirror synced")
    print("\nDONE%s" % (" (dry-run)" if dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
