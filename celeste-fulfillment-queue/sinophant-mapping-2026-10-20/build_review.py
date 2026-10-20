"""Rebuild the historical nominal review. Current decisions use build_connection_plan.py."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import html
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from additional_review import build_additional, PROPOSALS
from carbon_red_review import build_carbon_red, PROPOSALS as CARBON_RED_PROPOSALS

ROOT = Path(__file__).resolve().parent
backup_catalog, backup_lookup, backup_jobs, backup_section = build_additional()
new_catalog, new_lookup, new_jobs, new_section = build_carbon_red()
backup_catalog.extend(new_catalog)
backup_lookup.update(new_lookup)
backup_jobs.extend(new_jobs)
PROPOSALS = {**PROPOSALS, **CARBON_RED_PROPOSALS}
(ROOT / "all-backup-candidates.json").write_text(json.dumps(backup_catalog, indent=2), encoding="utf-8")
read = lambda name: json.loads((ROOT / name).read_text(encoding="utf-8-sig"))
store = read("storefront-before.json")
selectors = read("supplier-selector-evidence.json")
photos = read("supplier-color-evidence.json")
supplier_photos = {p["checked"][0]["color"]: p for p in photos}
supplier_photos["Black"] = {
    "hero": selectors[6]["hero"],
    "url": selectors[6]["url"],
    "alt": "SINOPHANT Black full-length leggings",
}

# Only fresh-page captures are used. Early dynamic Amazon swatches retained stale
# data-asin attributes after switching sizes. Captures 0 and 1 are excluded.
# Non-black choices at 3XL/4XL were hidden/fallback swatches, NOT valid variants.
by_size = {
    "Small-Medium": {c["color"]: c["asin"] for c in selectors[5]["colors"]},
    "Large-X-Large": {c["color"]: c["asin"] for c in selectors[6]["colors"]},
    "XX-Large": {c["color"]: c["asin"] for c in selectors[2]["colors"]},
    "3X-Large": {"Black": "B0F6CNLTXM"},
    "4X-Large": {"Black": "B0F6CMH6WV"},
}
colors = {
    "Black": ("Black", "Same color name; construction is the SINOPHANT product specified by the merchant."),
    "Hot Fudge": ("Brown", "Closest inspected brown family, but not an established exact shade match. Product construction and lighting also differ."),
    "Volcanic Ash": ("Heather Grey", "Unresolved: the supplier has a visible heather texture; the storefront image is solid charcoal. This is not an exact match."),
    "Carbon": ("Grey", "Unresolved: supplier Grey is considerably lighter than the storefront's blue-charcoal. Navy was also checked and is strongly blue; neither is an exact match."),
    "Evening Red": ("Plum Purple", "Unresolved: Plum Purple is closer in darkness but more purple than the storefront wine-red. Supplier Red is bright red and was rejected as a shade match. No exact match established."),
    "Grass Grey Green": ("Army Green", "Closest inspected olive family. Supplier Army Green appears darker; exact shade equivalence is not established."),
}
nominal = {"XS": "Small-Medium", "S": "Small-Medium", "M": "Small-Medium",
           "L": "Large-X-Large", "XL": "Large-X-Large", "2XL": "XX-Large",
           "3XL": "3X-Large", "4XL": "4X-Large"}
fit = {
    "XS": ("Small-Medium", "Store waist 25.5–26.5 / hips 35–36 fall within supplier 24–28 / 32–37."),
    "S": ("Small-Medium", "Store waist 27–28 / hips 36.5–37.5; upper hip is 0.5 inch beyond supplier S–M."),
    "M": ("Large-X-Large", "Store waist 28.5–30.5 / hips 38–40. Supplier S–M is too small by the listed chart; L–XL is closer, with 0.5 inch lower-waist mismatch."),
    "L": ("XX-Large", "Store waist 31–33.5 / hips 40.5–43 straddle supplier L–XL and XXL. XXL is closer at the upper range, not an exact fit match."),
    "XL": ("XX-Large", "Store waist 34–36.5 / hips 43.5–46 exceed supplier L–XL. XXL's upper hip is 45, one inch below the storefront maximum."),
    "2XL": ("3X-Large", "Store waist 37–39.5 / hips 46.5–49 exceed supplier XXL. 3XL has waist 38–42 / hips 46–54; not an exact waist match."),
    "3XL": ("UNRESOLVED", "The current storefront chart provides no 3XL body measurements."),
    "4XL": ("UNRESOLVED", "The current storefront chart provides no 4XL body measurements."),
}
rows = []
for v in store["variants"]:
    color, length, size = v["option1"], v["option2"], v["option3"]
    sc, caveat = colors[color]
    band = nominal[size]
    asin = by_size[band].get(sc, "")
    rows.append({
        "shopify_variant_id": str(v["id"]), "shopify_sku": v["sku"],
        "store_color": color, "store_length": length, "store_size": size,
        "supplier_color_candidate": sc, "supplier_length": "Full Length",
        "nominal_size_candidate_NOT_APPROVED": band,
        "candidate_asin_NOT_SAVED": asin,
        "body_chart_candidate_NOT_APPROVED": fit[size][0],
        "fit_issue": fit[size][1], "color_issue": caveat,
        "supply_status": "No matching full-length color exposed at this size" if not asin else "Candidate child found; final fit/color selection unresolved",
        "autods_status": "NOT SAVED",
        "backup_requested_url": "https://www.amazon.com/dp/B0DKXNNLWR/ref=twister_B0D9PZ5BJB" if not asin else "",
        "backup_candidate_asin_NOT_SAVED": "",
        "backup_review_status": "Bluemaple checked: 3XL/4XL selections resolved to Black / No Pocket. No compatible nonblack full-length pocketed child verified." if not asin else "Primary supplier candidate retained; backup not required for nominal supply.",
    })
    row = rows[-1]
    row["backup_brand"] = ""
    row["backup_color_candidate"] = ""
    row["backup_size_candidate_NOT_APPROVED"] = ""
    row["backup_color_issue"] = ""
    row["backup_source_url"] = ""
    row["backup_fit_issue"] = ""
    if not asin and color in PROPOSALS:
        brand, backup_color, issue = PROPOSALS[color]
        child = backup_lookup[(brand, backup_color, size)]
        row.update({
            "backup_candidate_asin_NOT_SAVED": child["asin"],
            "backup_brand": brand, "backup_color_candidate": backup_color,
            "backup_size_candidate_NOT_APPROVED": child["supplier_size"],
            "backup_color_issue": issue,
            "backup_source_url": child["url"],
            "backup_fit_issue": f"Supplier waist {child['waist_inches']} / hips {child['hip_inches']} / inseam {child['inseam_inches']} inches. Storefront plus-size body chart missing; fit not resolved.",
            "backup_review_status": (
                "Recommended closest color under merchant instruction; verified pocketed source child. Fit unresolved; NOT SAVED."
                if brand == "MEJING" else
                "Verified pocketed source child. Storefront color/fit equivalence NOT APPROVED; NOT SAVED."
            ),
        })
    elif not asin:
        row["backup_review_status"] = (
            "No proposed backup. Walifrey Grey is too different from blue-charcoal Carbon; do not collapse both grey storefront choices."
            if color == "Carbon" else
            "No verified wine-red pocketed plus child. Purple is not an accepted substitute."
        )
assert len(rows) == 96
assert len({r["shopify_variant_id"] for r in rows}) == 96
assert all(r["supplier_length"] == "Full Length" for r in rows)
assert sum(not r["candidate_asin_NOT_SAVED"] for r in rows) == 20
with (ROOT / "variant-matrix-REVIEW-ONLY.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
(ROOT / "variant-matrix-REVIEW-ONLY.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

assets = ROOT / "images"
assets.mkdir(exist_ok=True)
supplier_asset = lambda color: "supplier-plum-purple.jpg" if color == "Evening Red" else f"supplier-{color.lower().replace(' ', '-')}.jpg"
jobs = []
for color, (sc, _) in colors.items():
    v = next(v for v in store["variants"] if v["option1"] == color)
    slug = color.lower().replace(" ", "-")
    jobs.append((v["featured_image"]["src"], assets / f"store-{slug}.png"))
    jobs.append((supplier_photos[sc]["hero"], assets / supplier_asset(color)))
jobs.extend([
    (supplier_photos["Red"]["hero"], assets / "supplier-evening-red.jpg"),
    (supplier_photos["Navy"]["hero"], assets / "supplier-navy.jpg"),
])
jobs.extend(backup_jobs)
(ROOT / "image-source-manifest.json").write_text(json.dumps([
    {"source": url, "localFile": str(path.relative_to(ROOT)).replace("\\", "/")}
    for url, path in jobs
], indent=2), encoding="utf-8")
def download(job):
    url, path = job
    if path.exists():
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"})
    with urllib.request.urlopen(req, timeout=40) as response:
        path.write_bytes(response.read())
with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(download, jobs))

esc = html.escape
cards = []
for color, (sc, caveat) in colors.items():
    slug = color.lower().replace(" ", "-")
    cards.append(f"""<article><h3>{esc(color)} → {esc(sc)}</h3>
    <div class="pair"><figure><img src="images/store-{slug}.png" alt="Current storefront {esc(color)}"><figcaption>Current storefront</figcaption></figure>
    <figure><img src="images/{supplier_asset(color)}" alt="Supplier {esc(sc)}"><figcaption>SINOPHANT candidate, not approved</figcaption></figure></div>
    <p>{esc(caveat)}</p><a href="{esc(supplier_photos[sc]['url'])}" target="_blank" rel="noreferrer">Open inspected supplier child ↗</a></article>""")
fitrows = "".join(f"<tr><td>{s}</td><td>{nominal[s]}</td><td>{fit[s][0]}</td><td>{fit[s][1]}</td></tr>" for s in nominal)
payload = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SINOPHANT · Supplier mapping review</title>
<style>
:root{--bg:#f5f4ef;--ink:#203b37;--muted:#60746d;--line:#d7dfd6;--green:#235e50;--amber:#7d5010}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
header{background:#193d34;color:#fff;padding:44px max(24px,calc((100vw - 1250px)/2))}
header p{max-width:850px;color:#d2e3d9}h1{font:44px/1.1 Georgia,serif;margin:12px 0}
nav{position:sticky;top:0;background:#edf1e9;padding:14px 24px;display:flex;gap:24px;flex-wrap:wrap;border-bottom:1px solid var(--line);z-index:2}
a{color:var(--green)}nav a{font-weight:650;text-decoration:none}main{max-width:1300px;margin:auto;padding:28px 24px}
section{scroll-margin-top:75px;margin:24px 0 54px}h2{font:32px Georgia,serif}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.metric,article,.box{background:#fff;border:1px solid var(--line);padding:22px;border-radius:12px}
.metric strong{display:block;font-size:32px}.metric span,figcaption{color:var(--muted);font-size:14px}
.notice{border-left:5px solid #b48233;background:#fff6e6;padding:18px 22px;margin:20px 0}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:22px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0}img{width:100%;height:280px;object-fit:contain;background:#fafafa}figcaption{text-align:center;padding:8px}
table{border-collapse:collapse;width:100%;background:#fff;font-size:14px}th,td{padding:12px;text-align:left;vertical-align:top;border:1px solid var(--line)}
th{background:#e6eee5}.scroll{overflow:auto}button,select,input{font:inherit;padding:10px;border:1px solid var(--line);border-radius:6px;background:white}
.controls{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}.pill{display:inline-block;padding:3px 10px;border-radius:20px;background:#fae8bf;color:#66480f;font-size:13px}
details{background:white;padding:16px;border:1px solid var(--line);border-radius:8px;margin:12px 0}summary{cursor:pointer;font-weight:650}
@media(max-width:760px){.cards{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}h1{font-size:34px}img{height:210px}nav{gap:12px}}
</style><header><small>CELESTE · FULFILLMENT FOUNDATION · 20 OCTOBER 2026</small>
<h1>Supplier mapping review</h1><p>96 storefront variants → SINOPHANT. Both 7/8 Length and Full Length are assigned the requested supplier Full Length rule. This is a review package, not a completed AutoDS connection.</p></header>
<nav><a href="#status">Status</a><a href="#colors">Six colors</a><a href="#backup">Bluemaple backup</a><a href="#sizes">Size decisions</a><a href="#matrix">96-row matrix</a><a href="#safety">Monitoring & next actions</a><a href="#evidence">Evidence</a></nav><main>
<section id="status"><div class="metrics"><div class="metric"><strong>96</strong><span>Variants found in Shopify and AutoDS</span></div><div class="metric"><strong>0</strong><span>Supplier mappings saved</span></div><div class="metric"><strong>20</strong><span>Missing color/size combinations under nominal sizing</span></div><div class="metric"><strong>OFF</strong><span>Amazon price + stock monitoring defaults</span></div></div>
<div class="notice"><b>Catalog sync succeeded. Supplier connection remains unfinished.</b> The approved resync brought product 8021469331507 into AutoDS as 96 untracked variants. The final Connect action has not been submitted. No Shopify mutation, purchase, deletion, or supplier substitution was made.</div>
<p>The 20 missing rows are 3XL and 4XL across the five non-black storefront colors, in both lengths. Amazon currently exposes only Black at those two supplier sizes. This is a listing observation, not a guarantee of future availability. Matching by the old storefront body measurements instead of the nominal labels creates additional conflicts, shown below.</p></section>
<section id="colors"><h2>Compare the six colors</h2><p>These are current product photographs, not retouched matches. Different lighting, fabric and texture prevent an exact shade guarantee. The five renamed colors remain candidates requiring a decision. Storefront pocket shapes and seams also differ from the selected SINOPHANT product; customer-facing photographs need alignment with the actual supplied garment.</p><div class="cards">__CARDS__</div>
<details><summary>Rejected alternatives: bright Red and blue Navy</summary><div class="pair"><figure><img src="images/supplier-evening-red.jpg" alt="SINOPHANT bright Red, rejected as Evening Red match"><figcaption>Supplier Red: much brighter than Evening Red</figcaption></figure><figure><img src="images/supplier-navy.jpg" alt="SINOPHANT Navy, not a match for Carbon"><figcaption>Supplier Navy: strongly blue, not an exact Carbon match</figcaption></figure></div></details></section>
<section id="backup"><h2>The requested Bluemaple backup was checked</h2>
<p><a href="https://www.amazon.com/dp/B0DKXNNLWR/ref=twister_B0D9PZ5BJB">Merchant-supplied backup listing</a>. It combines No Pocket, Two Pocket and Capri styles. The visible size buttons do not guarantee that the chosen style and color stay selected.</p>
<div class="notice"><b>0 missing rows closed by this backup.</b> Selecting 3XL or 4XL from the two-pocket product resolved to Black / No Pocket. Switching back to Two Pocket reset the inspected 3XL selection to Small–Medium. Fresh-page checks confirmed the resolved children. No pocketless or smaller-size child was put into the mapping.</div>
<div class="scroll"><table><thead><tr><th>Check</th><th>Resolved child</th><th>Verified result</th></tr></thead><tbody>
<tr><td>3XL</td><a href="https://www.amazon.com/dp/B0DX9K1V1R">B0DX9K1V1R</a></td><td>01-one Black / No Pocket / 3X-Large; not suitable for the missing colored pocketed variants.</td></tr>
<tr><td>4XL</td><a href="https://www.amazon.com/dp/B0DX9XCHYY">B0DX9XCHYY</a></td><td>01-one Black / No Pocket / 4X-Large; not suitable for the missing colored pocketed variants.</td></tr>
<tr><td>Return to Two Pocket after 3XL</td><a href="https://www.amazon.com/dp/B0DKXRK8YW">B0DKXRK8YW</a></td><td>01-one Black / Two Pocket / Small–Medium; size reset, not a 3XL match.</td></tr>
</tbody></table></div><p>The chart displayed on the selected No Pocket backup child also differs from SINOPHANT: Bluemaple 3XL waist 34–38 / hips 43–47, and 4XL waist 38–42 / hips 44–48 inches. These labels are not fit-equivalent to SINOPHANT 3XL/4XL. This chart observation is not a verified chart for every style in the family.</p>
<p><a href="backup-assessment.md">Full backup assessment</a> · <a href="backup-4xl-proof.png">4XL style screenshot</a> · <a href="backup-size-chart.txt">Displayed size chart</a></p></section>
<section id="sizes"><h2>The size names do not mean the same fit</h2>
<p>Supplier full-length size chart: S–M waist 24–28 / hips 32–37; L–XL 29–32 / 37–41; XXL 32–38 / 41–45; 3XL 38–42 / 46–54; 4XL 42–46 / 55–60 inches. Supplier inseam is 26.5–27.5 inches (3XL/4XL 27–27.5). The storefront currently claims a 28-inch inseam.</p>
<div class="notice">The nominal candidate column below is a comparison, <b>not an approved size mapping</b>. For example, storefront M is larger than supplier S–M by the published measurements. Simply equating labels would create fulfillment mistakes.</div>
<div class="scroll"><table><thead><tr><th>Store label</th><th>Nominal supplier candidate</th><th>Closer by existing body chart</th><th>Evidence / limitation</th></tr></thead><tbody>__FITROWS__</tbody></table></div>
<p><b>Decision needed:</b> align customer-facing sizing to the actual supplier bands, or explicitly choose body-measurement-based aliases and address the remaining fit differences. No storefront labels or chart have been changed.</p></section>
<section id="matrix"><h2>Every storefront variant accounted for</h2><p>Search and filter all 96 rows. Candidate ASINs are not saved mappings. Blank ASINs are deliberate unresolved supply gaps. <a href="variant-matrix-REVIEW-ONLY.csv">Download review CSV</a> · <a href="variant-matrix-REVIEW-ONLY.json">JSON</a></p>
<div class="controls"><input id="search" placeholder="Search size, color, ID or ASIN" aria-label="Search variants"><select id="filter" aria-label="Filter variants"><option value="all">All 96 variants</option><option value="missing">Missing supplier combination</option></select><span id="count"></span></div>
<div class="scroll"><table><thead><tr><th>Store variant</th><th>Shopify ID</th><th>Candidate supplier</th><th>Candidate ASIN</th><th>Status</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<section id="safety"><h2>Monitoring and the completion gate</h2><div class="box"><ol>
<li>Amazon/US supplier defaults were verified with Stock Monitoring OFF and Price Monitoring OFF before the resync, before entering the connection preview, and again at the end of the audit.</li>
<li>The merchant explicitly approved the store-wide resync after automatic approval review initially rejected its broader scope. AutoDS returned “Integration Initiated”; the exact target subsequently appeared with all 96 variants.</li>
<li>The current connection preview has no product-level monitoring controls before final Connect. The 19 October connection receipt records import enabling monitoring despite off defaults. That behavior must be resolved before finalizing this live product under the merchant's strict requirement.</li>
<li>Resolve the five candidate color equivalences, eight-to-five size translation, and 20 nominal missing supplier combinations. Do not replace unavailable combinations with Black, Capri or a smaller size.</li>
<li>Once all rows and monitoring behavior are resolved: map exact children, verify all 96 rows, connect, reopen the saved product, verify every Buy Variant ID and both monitoring switches, then compare Shopify prices and stock settings to the preserved baseline.</li>
</ol><p><a href="https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation">AutoDS connection documentation</a> says connected listings follow supplier settings, while <a href="https://help.autods.com/en/articles/12699906-product-monitoring-configure-price-and-stock-updates-preferences">monitoring documentation</a> distinguishes supplier defaults from existing-product settings. The prior local receipt conflicts with relying on defaults alone. This does not establish that the issue was reproduced today; final Connect was deliberately not attempted.</p>
<p><b>Merchant instruction: no messages to support until explicitly told to send one.</b> The prepared draft remains unsent. No support action is scheduled.</p><p><a href="support-request-DRAFT.md">Prepared AutoDS support request — sending prohibited until new authorization</a> · <a href="status.md">Completion audit and next decisions</a></p></div></section>
<section id="evidence"><h2>Saved evidence</h2><ul>
<li><a href="shopify-admin-before.json">Full Shopify variant baseline</a> · <a href="storefront-before.json">Public storefront baseline</a></li>
<li><a href="shopify-admin-after.json">Shopify after-resync verification</a> · <a href="verification-receipt.json">96 variant records unchanged</a></li>
<li><a href="autods-target-96.png">AutoDS exact product and 96 variants</a> · <a href="autods-target-96.txt">Text receipt</a></li>
<li><a href="amazon-monitoring-off-before.png">Monitoring defaults screenshot</a> · <a href="monitoring-before-resync.txt">Pre-resync switch states</a></li>
<li><a href="monitoring-final.png">Final monitoring screenshot</a> · <a href="monitoring-final.txt">Both switches remain OFF</a></li>
<li><a href="supplier-4xl-black-only.png">Supplier 4XL screenshot</a> · <a href="supplier-4xl-black-only.txt">4XL selection</a> · <a href="supplier-3xl-black-only.txt">3XL selection</a></li>
<li><a href="supplier-color-evidence.json">Selected color children and photographs</a> · <a href="supplier-selector-evidence.json">Selector inspection history</a></li>
<li><a href="autods-connection-preview-before.txt">AutoDS connection preview, no saved mapping</a></li>
<li><a href="autods-untracked-controls.txt">Untracked product controls inspected</a> · <a href="validation.json">Local review validation</a></li>
<li><a href="backup-3xl-fresh.json">Backup 3XL resolved child</a> · <a href="backup-4xl-fresh.json">Backup 4XL resolved child</a> · <a href="backup-two-pocket-fallback.json">Two-pocket size reset</a></li>
</ul><p>Selector-history caveat: captures 0–1 contain stale dynamic data-asin values and are excluded from the matrix. Hidden fallback swatches at 3XL/4XL are also excluded. Candidate small/medium, large/XL and XXL IDs come from fresh-page captures 5, 6 and 2 respectively; the selected child must be rechecked in AutoDS before use.</p></section></main>
<script>const data=__DATA__;const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render(){const q=document.querySelector('#search').value.toLowerCase();const missing=document.querySelector('#filter').value==='missing';const a=data.filter(r=>(!missing||!r.candidate_asin_NOT_SAVED)&&JSON.stringify(r).toLowerCase().includes(q));document.querySelector('#count').textContent=a.length+' rows';document.querySelector('#rows').innerHTML=a.map(r=>`<tr><td>${esc(r.store_color)} / ${esc(r.store_length)} / ${esc(r.store_size)}</td><td>${esc(r.shopify_variant_id)}</td><td>${esc(r.supplier_color_candidate)} / Full Length / ${esc(r.nominal_size_candidate_NOT_APPROVED)}</td><td>${r.candidate_asin_NOT_SAVED?`<a href="https://www.amazon.com/dp/${esc(r.candidate_asin_NOT_SAVED)}" target="_blank" rel="noreferrer">${esc(r.candidate_asin_NOT_SAVED)}</a>`:'—'}</td><td><span class="pill">NOT SAVED</span><br>${esc(r.supply_status)}</td></tr>`).join('')};document.querySelector('#search').addEventListener('input',render);document.querySelector('#filter').addEventListener('change',render);render();</script></html>"""
page = page.replace('<a href="#backup">Bluemaple backup</a>', '<a href="#carbon-red">Carbon + Evening Red</a><a href="#new-backups">Other backups</a><a href="#backup">Bluemaple history</a>')
page = page.replace('<section id="colors">', new_section + '<section id="colors">')
page = page.replace('<section id="backup">', backup_section + '<section id="backup">')
page = page.replace("Missing color/size combinations under nominal sizing", "Primary supplier gaps; all 20 have provisional backups")
page = page.replace(
    "This is a listing observation, not a guarantee of future availability.",
    "Pocketed backup candidates now cover all 20 rows provisionally, including the new closest-color recommendations for Carbon and Evening Red. Fit remains unresolved and no mapping is saved. This is a listing observation, not a guarantee of future availability."
)
page = page.replace(
    "Blank ASINs are deliberate unresolved supply gaps.",
    "The primary and backup columns are separate. Blank primary ASINs remain the original supplier gaps; a populated backup is only a proposal."
)
page = page.replace("<th>Candidate ASIN</th><th>Status</th>", "<th>Primary ASIN</th><th>Backup candidate</th><th>Status</th>")
page = page.replace(
    "<option value=\"missing\">Missing supplier combination</option>",
    "<option value=\"missing\">20 primary supplier gaps</option><option value=\"backup\">20 provisional backup rows</option><option value=\"unresolved\">0 rows with no backup proposal</option>"
)
page = page.replace(
    "const missing=document.querySelector('#filter').value==='missing';const a=data.filter(r=>(!missing||!r.candidate_asin_NOT_SAVED)",
    "const mode=document.querySelector('#filter').value;const a=data.filter(r=>(mode==='all'||mode==='missing'&&!r.candidate_asin_NOT_SAVED||mode==='backup'&&r.backup_candidate_asin_NOT_SAVED||mode==='unresolved'&&!r.candidate_asin_NOT_SAVED&&!r.backup_candidate_asin_NOT_SAVED)"
)
page = page.replace(
    "</td><td><span class=\"pill\">NOT SAVED</span><br>${esc(r.supply_status)}",
    """</td><td>${r.backup_candidate_asin_NOT_SAVED?`${esc(r.backup_brand)} / ${esc(r.backup_color_candidate)} / ${esc(r.backup_size_candidate_NOT_APPROVED)}<br><a href="https://www.amazon.com/dp/${esc(r.backup_candidate_asin_NOT_SAVED)}">${esc(r.backup_candidate_asin_NOT_SAVED)}</a><br>${esc(r.backup_color_issue)}<br>${esc(r.backup_fit_issue)}`:'—'}</td><td><span class="pill">NOT SAVED</span><br>${esc(r.supply_status)}<br>${esc(r.backup_review_status)}"""
)
page = page.replace(
    "<li>Resolve the five candidate color equivalences, eight-to-five size translation, and 20 nominal missing supplier combinations.",
    "<li>Resolve measurement-based size translation and remaining color differences. Review all 20 provisional backup rows; the latest closest-color recommendations cover Carbon and Evening Red."
)
page = page.replace(
    '<li><a href="monitoring-final.png">',
    '<li><a href="carbon-red-followup/autods-monitoring-final.txt">Latest read-only recheck: both monitoring defaults OFF, 07:04 EDT</a></li><li><a href="carbon-red-followup/monitoring-investigation.md">Connection and CSV investigation</a></li><li><a href="monitoring-final.png">'
)
page = page.replace(
    '<section id="safety"><h2>Monitoring and the completion gate</h2>',
    '<section id="safety"><h2>Monitoring and the completion gate</h2><div class="notice">'
    '<b>No verified pre-save OFF path found.</b> Amazon US defaults were rechecked OFF at 07:04 EDT. '
    'The 96-row Connect form and CSV dialog have no monitoring controls; the official CSV template has only '
    'BuyId, ProductId, Supplier, SupplierRegion and VariantSKU. The supplier-default documentation does not resolve '
    'the prior import receipt that recorded both settings enabled. No file was uploaded and final Connect was not submitted. '
    '<a href="carbon-red-followup/monitoring-investigation.md">Full investigation, documented path and unresolved behavior</a>.</div>'
)
page = page.replace("__CARDS__", "".join(cards)).replace("__FITROWS__", fitrows).replace("__DATA__", payload)
page = page.replace("<main>", '<main><div class="notice"><b>Historical report.</b> Size decisions and approval status below are superseded. <a href="index.html">Open the current connection plan</a>.</div>', 1)
(ROOT / "review-history-0704.html").write_text(page, encoding="utf-8")
(ROOT / "build-receipt.json").write_text(json.dumps({
    "builtAt": datetime.now(timezone.utc).isoformat(), "rows": len(rows),
    "missingNominalCombinations": 20, "savedMappings": 0,
    "verifiedBackupChildren": len(backup_catalog),
    "provisionalBackupRows_NOT_APPROVED": 20,
    "rowsWithoutPrimaryOrBackupProposal": 0,
    "preSaveMonitoringOffPathVerified": False,
    "autoDSProductId": "6ad720133fe260759e51e399",
    "shopifyProductId": "8021469331507", "reviewOnly": True,
    "lengthRule": "7/8 Length and Full Length -> supplier Full Length",
}, indent=2), encoding="utf-8")
print("Built review: 96 rows, 20 primary gaps, 20 provisional backup rows, 0 without proposals, 0 saved mappings.")
