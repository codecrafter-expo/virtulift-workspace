"""Build the current mapping decision and audit. No network calls or live writes."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import html
import json
import re

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "connection-work"
read = lambda name: json.loads((ROOT / name).read_text(encoding="utf-8-sig"))
write = lambda name, data: (ROOT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
stamp = datetime.now(timezone.utc).isoformat()

# Keep personal delivery-location text out of the report and its backup.
for path in WORK.glob("mejing-*.json"):
    source = json.loads(path.read_text(encoding="utf-8"))
    if source.get("delivery"):
        source["delivery"] = "\n".join(s for s in source["delivery"].splitlines()
                                     if not s.startswith("Deliver to"))
    path.write_text(json.dumps(source, indent=2, ensure_ascii=False), encoding="utf-8")

baseline = read("connection-work/shopify-current-baseline.json")
product = read("connection-work/shopify-after-sku-write.json")["data"]["product"]
sku_verification = read("connection-work/sku-verification.json")
assert sku_verification["all96SkusPresent"] and sku_verification["changedSkus"] == 24
baseline_variants = {v["id"]: v for v in baseline["data"]["product"]["variants"]["nodes"]}
chart = read("connection-work/store-size-chart-current.json")
body = {r["size"]: r["measurements"]["full_length"] for r in chart["body_measurements"]}
selectors = read("supplier-selector-evidence.json")
by_size = {band: {c["color"]: c["asin"] for c in selectors[i]["colors"]}
           for band, i in [("Small-Medium", 5), ("Large-X-Large", 6), ("XX-Large", 2)]}
size_plan = {"XS": "Small-Medium", "S": "Small-Medium", "M": "Large-X-Large",
             "L": "XX-Large", "XL": "XX-Large", "2XL": "X-Large Plus",
             "3XL": "XX-Large Plus", "4XL": "4X-Large Plus"}
ranges = {
    "Small-Medium": {"waist": [24, 28], "hip": [32, 37]},
    "Large-X-Large": {"waist": [29, 32], "hip": [37, 41]},
    "XX-Large": {"waist": [32, 38], "hip": [41, 45]},
    "X-Large Plus": {"waist": [35.5, 40.5], "hip": [44, 50]},
    "XX-Large Plus": {"waist": [38, 43.5], "hip": [47, 53]},
    "4X-Large Plus": {"waist": [43.5, 49], "hip": [52, 59]},
    "Large Plus": {"waist": [33, 37.5], "hip": [41.5, 47]},
}
color_plan = {
    "Black": ("Black", "Black", "black"),
    "Hot Fudge": ("Brown", "Brown", "brown"),
    "Volcanic Ash": ("Heather Grey", "Deep Grey", "deep-grey"),
    "Carbon": ("Navy", "Navy Blue", "navy"),
    "Evening Red": ("Plum Purple", "Deep Burgundy", "burgundy"),
    "Grass Grey Green": ("Army Green", "Olive Green", "olive-green"),
}
color_notes = {
    "Black": "Same color family; garment construction differs between brands.",
    "Hot Fudge": "Brown is a reasonable dark-brown family match by photos; no physical shade test.",
    "Volcanic Ash": "MEJING Deep Grey is close to solid charcoal. SINOPHANT Heather Grey has visible texture and is not an exact match.",
    "Carbon": "Approved navy replacement. SINOPHANT calls its smaller-size color Navy; MEJING calls the plus-size color Navy Blue.",
    "Evening Red": "SUNCLOVE Burgundy for XS–L is a close wine-family match by photos; MEJING Deep Burgundy for XL–4XL is darker. SINOPHANT Plum Purple is excluded.",
    "Grass Grey Green": "Both supplier greens are darker than the storefront olive in the inspected photos.",
}
children = {}
for store_color, (_, color, slug) in color_plan.items():
    for store_size, suffix in [("2XL", "xl"), ("3XL", "2xl"), ("4XL", "4xl")]:
        filename = f"connection-work/mejing-{slug}-{suffix}.json"
        source = read(filename)
        labels = {r["label"] for r in source["headers"]}
        assert f"Selected Color is {color}. Tap to collapse." in labels, filename
        assert f"Selected Size is {size_plan[store_size]}. Tap to collapse." in labels, filename
        assert 'with Pockets 27"' in source["title"], filename
        assert source.get("availability") or source.get("addToCartVisible") or source.get("buyingEvidence", {}).get("addToCartVisible"), filename
        asin = re.search(r"/dp/([A-Z0-9]{10})", source["url"]).group(1)
        children[(store_color, store_size)] = {
            "asin": asin, "color": color, "source": filename,
            "availability": source.get("availability") or "Orderable; no explicit stock label",
            "delivery": source.get("delivery") or source.get("buyingEvidence", {}).get("delivery", "Not captured for this child"),
            "checked_at": source["checkedAt"], "hero": source["hero"],
        }

red_large = read("connection-work/mejing-burgundy-l.json")
assert {h["label"] for h in red_large["headers"]} == {
    "Selected Color is Deep Burgundy. Tap to collapse.", "Selected Size is Large Plus. Tap to collapse."}
children[("Evening Red", "XL")] = {
    "asin": re.search(r"/dp/([A-Z0-9]{10})", red_large["url"]).group(1),
    "color": "Deep Burgundy", "source": "connection-work/mejing-burgundy-l.json",
    "availability": red_large["availability"], "delivery": red_large["delivery"],
    "checked_at": red_large["checkedAt"], "hero": red_large["hero"],
}
sun_ranges = {
    "Small-Medium": {"waist": [24, 28], "hip": [32, 36]},
    "Large-X-Large": {"waist": [28, 32], "hip": [36, 40]},
    "XX-Large": {"waist": [32, 36], "hip": [40, 44]},
}
sun_bands = {r["size"]: r["asin"] for r in read("connection-work/sunclove-size-band-ids.json")}
sun_children = {}
for band, suffix in [("Small-Medium", "sm"), ("Large-X-Large", "lxl"), ("XX-Large", "xxl")]:
    source_file = f"connection-work/sunclove-burgundy-{suffix}.json"
    source = read(source_file)
    labels = {h["label"] for h in source["headers"]}
    assert f"Selected Size is {band}. Tap to collapse." in labels
    assert "Selected Team Name is Full Length Two Pocket. Tap to collapse." in labels
    assert "Selected Color is Burgundy. Tap to collapse." in labels
    asin = re.search(r"/dp/([A-Z0-9]{10})", source["url"]).group(1)
    assert asin == sun_bands[band]
    sun_children[band] = {
        "asin": asin, "color": "Burgundy", "source": source_file,
        "availability": source["availability"], "delivery": "Not captured",
        "checked_at": source["checkedAt"], "hero": source["hero"],
    }

def parse_range(value):
    return [float(x.strip()) for x in re.split("[–-]", value)]

def fit_notes(size, band, supplier_ranges=None):
    notes = []
    for part in ("waist", "hip"):
        current = parse_range(body[size][part]["in"])
        supplier = (supplier_ranges or ranges[band])[part]
        if current[0] < supplier[0]:
            notes.append(f"Store {part} minimum is {supplier[0]-current[0]:g} in below supplier minimum")
        if current[1] > supplier[1]:
            notes.append(f"Store {part} maximum is {current[1]-supplier[1]:g} in above supplier maximum")
    return "; ".join(notes) or "Store waist and hip ranges fall within supplier chart"

rows, sku_plan = [], []
variants = product["variants"]["nodes"]
assert len(variants) == 96 and not product["variants"]["pageInfo"]["hasNextPage"]
for v in variants:
    color, length, size = [o["value"] for o in v["selectedOptions"]]
    band = size_plan[size]
    primary_color, plus_color, slug = color_plan[color]
    plus = size in ("2XL", "3XL", "4XL")
    child = children.get((color, size))
    brand = "MEJING" if plus else "SINOPHANT"
    supplier_color = plus_color if plus else primary_color
    supplier_ranges = ranges[band]
    if color == "Evening Red" and size == "XL":
        band, brand, supplier_color = "Large Plus", "MEJING", "Deep Burgundy"
        supplier_ranges = ranges[band]
    elif color == "Evening Red" and size in ("XS", "S", "M", "L"):
        band = {"XS": "Small-Medium", "S": "Large-X-Large", "M": "Large-X-Large", "L": "XX-Large"}[size]
        child, brand, supplier_color = sun_children[band], "SUNCLOVE", "Burgundy"
        supplier_ranges = sun_ranges[band]
    candidate = child["asin"] if child else by_size[band][primary_color]
    sku = v["sku"]
    proposed_sku = sku or ("hl-everyday-leggings-high-rise-full-length-side-pocket-" +
                          color.lower().replace(" ", "-") + "-" +
                          ("7-8-length" if length == "7/8 Length" else "full-length") + "-" + size.lower())
    if not baseline_variants[v["id"]]["sku"]:
        sku_plan.append({"variant_id": v["id"], "title": v["title"], "before": None,
                         "saved_sku": sku, "status": "SAVED AND VERIFIED IN SHOPIFY"})
    rows.append({
        "shopify_variant_id": v["id"].split("/")[-1], "store_color": color,
        "store_length": length, "store_size": size, "shopify_sku": sku,
        "connection_sku": proposed_sku, "supplier_brand": brand,
        "supplier_size": band, "supplier_color": supplier_color,
        "supplier_length": "Full Length", "candidate_asin": candidate,
        "selected_asin": candidate, "decision": "ASSIGNMENT PREPARED",
        "fit_comparison": fit_notes(size, band, supplier_ranges), "color_comparison": color_notes[color],
        "store_waist_inches": body[size]["waist"]["in"], "store_hip_inches": body[size]["hip"]["in"],
        "supplier_waist_inches": supplier_ranges["waist"], "supplier_hip_inches": supplier_ranges["hip"],
        "source_evidence": child["source"] if child else "supplier-selector-evidence.json",
        "source_url": f"https://www.amazon.com/dp/{candidate}",
        "availability_at_check": child["availability"] if child else "Fresh selector evidence; stock must be checked before final connection",
        "delivery_at_check": child["delivery"] if child else "Not captured",
        "autods_status": "NOT SAVED",
    })
assert len({r["shopify_variant_id"] for r in rows}) == 96
assert len({r["connection_sku"] for r in rows}) == 96
assert all(r["shopify_sku"] == r["connection_sku"] for r in rows)
assert len(sku_plan) == 24
assert len(children) == 19
assert sum(bool(r["selected_asin"]) for r in rows) == 96
assert all("within supplier chart" in r["fit_comparison"] for r in rows if r["supplier_brand"] == "MEJING")
write("connection-work/mapping-plan.json", rows)
write("connection-work/sku-completion-COMPLETED.json", sku_plan)
write("connection-work/verified-mejing-children.json", list(children.values()))
write("connection-work/verified-sunclove-children.json", sun_children)
with (WORK / "mapping-plan-REVIEW-NOT-IMPORT.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
with (WORK / "autods-connect-DRAFT-DO-NOT-UPLOAD.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["BuyId", "ProductId", "Supplier", "SupplierRegion", "VariantSKU"])
    writer.writeheader()
    writer.writerows({"BuyId": r["selected_asin"], "ProductId": "8021469331507", "Supplier": "Amazon",
                      "SupplierRegion": "US", "VariantSKU": r["connection_sku"]} for r in rows)

off = read("connection-work/monitoring-defaults-current.json")
assert all(s["checked"] == "false" for s in off["switches"] if s["label"] in ("Stock Monitoring", "Price Monitoring"))
staged = read("connection-work/autods-staged-preview.json")
assert len(staged["selected"]) == 3 and staged["saved"] is False
old = read("shopify-admin-after.json")["data"]["product"]
by_id = {v["id"]: v for v in old["variants"]["nodes"]}
changes = []
for v in variants:
    for field in ("title", "sku", "price", "compareAtPrice", "inventoryPolicy", "inventoryQuantity", "inventoryItem"):
        if field in by_id[v["id"]] and v[field] != by_id[v["id"]][field]:
            changes.append({"id": v["id"], "field": field})
assert len(changes) == 24 and all(c["field"] == "sku" for c in changes), changes
audit = {
    "built_at": stamp, "target_product_id": "8021469331507", "autods_product_id": "6ad720133fe260759e51e399",
    "storefront_variants": 96, "assignment_records": 96, "selected_assignments": 96,
    "unresolved_smaller_evening_red_color_rows": 0, "verified_mejing_children": 19,
    "verified_sunclove_children": 3, "import_csv": "PREPARED; DO NOT UPLOAD UNTIL AUTODS SKU READBACK AND MONITORING GATES CLEAR",
    "plus_size_rows_with_contained_body_ranges": 36, "missing_skus_completed": 24,
    "all96_shopify_skus_verified": True, "autods_sku_sync_verified": False,
    "autods_rows_staged_unsaved": 3, "autods_connections_saved": 0,
    "price_monitoring_default": False, "stock_monitoring_default": False,
    "monitoring_check_at": off["checkedAt"], "pre_save_OFF_path_verified": False,
    "isolated_test_approval": "PENDING; TEST NOT EXECUTED", "shopify_variant_changes_found": changes,
    "shopify_writes_this_turn": 1, "shopify_write_scope": "24 previously blank SKUs only", "support_messages_sent": 0,
    "length_rule": "Both storefront lengths -> supplier Full Length, per merchant instruction",
    "metafields_scope": "First 50 inspected; pageInfo hasNextPage true. Not an all-metafield audit.",
}
write("connection-work/completion-audit.json", audit)

esc = html.escape
size_rows = "".join(
    f"<tr><td>{size}</td><td>{'MEJING' if size in ('2XL','3XL','4XL') else 'SINOPHANT'}</td>"
    f"<td>{band}</td><td>{esc(body[size]['waist']['in'])} / {esc(body[size]['hip']['in'])}</td>"
    f"<td>{ranges[band]['waist'][0]:g}–{ranges[band]['waist'][1]:g} / {ranges[band]['hip'][0]:g}–{ranges[band]['hip'][1]:g}</td>"
    f"<td>{esc(fit_notes(size, band))}</td></tr>" for size, band in size_plan.items())
photos = {"Hot Fudge": "mejing-brown-xl.jpg", "Volcanic Ash": "mejing-deep-grey-xl.jpg",
          "Carbon": "mejing-navy-blue.jpg", "Evening Red": "mejing-deep-burgundy.jpg",
          "Grass Grey Green": "mejing-olive-green-xl.jpg"}
cards = "".join(
    f'<article><h3>{esc(color)} → {esc(color_plan[color][1])}</h3><div class="pair">'
    f'<figure><img src="images/store-{color.lower().replace(" ", "-")}.png" alt="Storefront {esc(color)}"><figcaption>Current storefront</figcaption></figure>'
    f'<figure><img src="images/{image}" alt="MEJING {esc(color_plan[color][1])}"><figcaption>2XL–4XL proposed supplier</figcaption></figure></div>'
    f'<p>{esc(color_notes[color])}</p></article>' for color, image in photos.items())
source_rows = "".join(
    f'<tr><td>{esc(color)} / {size}</td><td>{"Large Plus" if size == "XL" else size_plan[size]}</td><td><a href="https://www.amazon.com/dp/{c["asin"]}">{c["asin"]}</a></td>'
    f'<td>{esc(c["availability"])}<br>{esc(c["delivery"])}</td><td><a href="{c["source"]}">Selected variant receipt</a></td></tr>'
    for (color, size), c in children.items())
red_size_rows = "".join(
    f"<tr><td>Evening Red {size}</td><td>{'MEJING' if size == 'XL' else 'SUNCLOVE'}</td><td>{band}</td>"
    f"<td>{esc(body[size]['waist']['in'])} / {esc(body[size]['hip']['in'])}</td>"
    f"<td>{bounds['waist'][0]:g}–{bounds['waist'][1]:g} / {bounds['hip'][0]:g}–{bounds['hip'][1]:g}</td>"
    f"<td>{esc(fit_notes(size, band, bounds))}</td></tr>"
    for size, band, bounds in [
        ("XS", "Small-Medium", sun_ranges["Small-Medium"]),
        ("S", "Large-X-Large", sun_ranges["Large-X-Large"]),
        ("M", "Large-X-Large", sun_ranges["Large-X-Large"]),
        ("L", "XX-Large", sun_ranges["XX-Large"]),
        ("XL", "Large Plus", ranges["Large Plus"])])
sun_source_rows = "".join(
    f'<tr><td>SUNCLOVE Burgundy</td><td>{band}</td><td><a href="https://www.amazon.com/dp/{c["asin"]}">{c["asin"]}</a></td>'
    f'<td>{esc(c["availability"])}; Full Length Two Pocket</td><td><a href="{c["source"]}">Selected child receipt</a></td></tr>'
    for band, c in sun_children.items())

page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Celeste · Current supplier connection plan</title>
<style>
:root{--bg:#f5f4ef;--ink:#203b37;--muted:#60746d;--line:#d7dfd6;--green:#235e50}*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}
header{background:#193d34;color:#fff;padding:42px max(24px,calc((100vw - 1250px)/2))}header p{max-width:1000px;color:#d2e3d9}
h1{font:42px/1.12 Georgia,serif;margin:12px 0}h2{font:30px Georgia,serif}
nav{position:sticky;top:0;background:#edf1e9;padding:14px 24px;display:flex;gap:22px;flex-wrap:wrap;border-bottom:1px solid var(--line);z-index:2}
a{color:var(--green)}nav a{font-weight:650;text-decoration:none}main{max-width:1320px;margin:auto;padding:28px 24px}
section{scroll-margin-top:90px;margin:24px 0 52px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.metric,article,.box{background:white;border:1px solid var(--line);padding:22px;border-radius:12px}.metric strong{display:block;font-size:32px}
.metric span,figcaption{color:var(--muted);font-size:14px}.notice{border-left:5px solid #b48233;background:#fff6e6;padding:18px 22px;margin:18px 0}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:20px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{margin:0}
img{width:100%;height:270px;object-fit:contain;background:#fafafa}figcaption{text-align:center;padding:8px}
table{border-collapse:collapse;width:100%;background:white;font-size:14px}th,td{padding:12px;border:1px solid var(--line);text-align:left;vertical-align:top}th{background:#e6eee5}
.scroll{overflow:auto}input,select{font:inherit;padding:10px;border:1px solid var(--line);border-radius:6px;background:white}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}
details{background:white;border:1px solid var(--line);padding:18px;margin:14px 0;border-radius:8px}summary{font-weight:650;cursor:pointer}
.proof{height:auto;max-height:650px}small{color:inherit}.tag{font-size:12px;background:#fae8bf;border-radius:14px;padding:3px 8px;display:inline-block}
@media(max-width:760px){.cards{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}h1{font-size:32px}nav{gap:12px}img{height:210px}}
</style>
<header><small>CELESTE · 20 OCTOBER 2026 · CURRENT WORKING DECISION</small><h1>Supplier connection plan</h1>
<p>UltraSculpt v3.0 · Shopify 8021469331507 · 96 variants. Corrected sizes, approved navy/burgundy replacements and the exact remaining connection gates. No live AutoDS connection has been saved.</p></header>
<nav><a href="#status">Status</a><a href="#sizes">Size decisions</a><a href="#colors">Colors</a><a href="#sources">Exact suppliers</a><a href="#matrix">96-row plan</a><a href="#monitoring">AutoDS</a><a href="#next">Next steps</a><a href="#evidence">Evidence</a></nav>
<main><section id="status"><div class="metrics">
<div class="metric"><strong>96</strong><span>Size and sourcing records</span></div><div class="metric"><strong>96</strong><span>Selected supplier assignments</span></div>
<div class="metric"><strong>3</strong><span>AutoDS rows staged, unsaved</span></div><div class="metric"><strong>0</strong><span>Saved AutoDS connections</span></div></div>
<div class="notice"><b>The earlier nominal matrix is superseded.</b> The current Shopify chart does contain 3XL and 4XL measurements. This fixes the previous report's missing-chart statement. Sizes are translated using body measurements, not identical label names.</div>
<p>Complete: all 96 storefront IDs reconciled and assigned; all eight sizes compared; 19 exact MEJING and three SUNCLOVE children verified; both monitoring defaults checked OFF; 24 missing SKUs saved and verified in Shopify. No support messages, purchases or connection submission.</p>
<p>Remaining: a verified connection path that keeps monitoring OFF; confirmation that AutoDS receives the newly saved SKUs; final 96-row connection and readback. Fit, shade, delivery and length differences are visible below.</p></section>
<section id="sizes"><h2>Size decisions from the current charts</h2><p>Waist / hip ranges below are in inches. MEJING XL → storefront 2XL, MEJING 2XL → storefront 3XL, and MEJING 4XL → storefront 4XL. MEJING 3XL stops at 56-inch hips; the storefront 4XL range reaches 57, so supplier 4XL covers the full published range.</p>
<div class="scroll"><table><thead><tr><th>Store size</th><th>Brand</th><th>Supplier size</th><th>Store waist / hip</th><th>Supplier waist / hip</th><th>Residual difference</th></tr></thead><tbody>__SIZES__</tbody></table></div>
<h3>Evening Red overrides for XS–XL</h3><p>The smaller Burgundy source has its own size bands. These rows override the general table above; 2XL–4XL continue to use the MEJING assignments.</p>
<div class="scroll"><table><thead><tr><th>Store variant</th><th>Brand</th><th>Supplier size</th><th>Store waist / hip</th><th>Supplier waist / hip</th><th>Residual difference</th></tr></thead><tbody>__RED_SIZES__</tbody></table></div>
<p>XS and all three plus-size bands fit within the selected supplier's published ranges. The general S, M, L and XL assignments have 0.5–1-inch boundary differences. Evening Red S/L have a one-inch lower-waist difference; its XS/M/XL ranges are contained. These are chart-based choices, not proof of identical fit; stretch, rise and compression still require sample validation.</p>
<p><b>Length rule retained:</b> both storefront lengths map to supplier Full Length as instructed. The existing page chart still describes 7/8 as 25 inches and Full Length as 27 inches. Supplier lengths are approximately 26.5–27.5 inches for SINOPHANT, 27 inches for MEJING, and 25.5–26.5 inches for SUNCLOVE's full-length product. Customer-facing length guidance has not been changed.</p></section>
<section id="colors"><h2>Color assignments and visible differences</h2><div class="notice">Navy Blue for Carbon and Deep Burgundy for Evening Red are approved. The plus-size replacements cover 2XL–4XL after the size correction. Smaller Carbon uses SINOPHANT Navy. Evening Red XS–L now uses the inspected SUNCLOVE Burgundy, while XL–4XL uses MEJING Deep Burgundy. Plum Purple is excluded from every selected assignment.</div>
<div class="cards">__CARDS__</div><p>The expanded MEJING proposal also supplies Black, Brown, Deep Grey and Olive Green in 2XL–4XL because its body ranges cover those sizes. These replace the earlier nominal Walifrey/Leafigure proposals in this working plan. Photo comparisons are visual judgments; the physical garments and fabrics are different.</p></section>
<section id="sources"><h2>22 verified backup supplier children</h2>
<p>Nineteen are MEJING full-length 27-inch leggings with side pockets, and three are SUNCLOVE Burgundy Full Length Two Pocket children. Availability and delivery are observations for the browsing session, not a promise for every customer address. Navy Blue 4XL showed only two left; Deep Burgundy Large showed three left. Brown XL and 2XL, and Deep Grey 2XL, showed later delivery dates.</p>
<div class="scroll"><table><thead><tr><th>Store variant / brand</th><th>Supplier size</th><th>Exact Amazon child</th><th>Availability / delivery observed</th><th>Evidence</th></tr></thead><tbody>__SOURCES____SUN_SOURCES__</tbody></table></div>
<details><summary>Smaller Burgundy photo and rejected alternatives</summary><div class="pair"><figure><img src="images/store-evening-red.png" alt="Storefront Evening Red"><figcaption>Storefront Evening Red</figcaption></figure><figure><img src="images/sunclove-burgundy.jpg" alt="SUNCLOVE Burgundy"><figcaption>Selected smaller-size Burgundy source</figcaption></figure></div>
<p>SUNCLOVE is darker and somewhat redder, but in the same wine family. USAUPUP B0F2DJMP21 was inspected and not selected because its waist/hip ranges diverge further from the storefront. CHRLEISURE B0FDG3QDDB was not selected: its displayed “JEANS SIZE CHART” has much smaller hip ranges, with no reliable clarification that these are compatible body measurements. Their charts are retained as evidence.</p></details></section>
<section id="matrix"><h2>Every storefront variant</h2><p><a href="connection-work/mapping-plan-REVIEW-NOT-IMPORT.csv">Download review CSV</a> · <a href="connection-work/mapping-plan.json">Structured plan</a>. All 96 rows have selected child IDs and verified Shopify SKUs. A separate <a href="connection-work/autods-connect-DRAFT-DO-NOT-UPLOAD.csv">AutoDS-format draft</a> is prepared but must not be uploaded until AutoDS's SKU readback and monitoring behavior are resolved.</p>
<div class="controls"><input id="search" aria-label="Search variants" placeholder="Color, size, ASIN or variant ID"><select id="filter" aria-label="Filter plan"><option value="all">All 96</option><option value="selected">96 selected assignments</option><option value="unresolved">0 unresolved colors</option><option value="plus">36 plus-size rows</option><option value="sku">0 missing Shopify SKUs</option></select><span id="count"></span></div>
<div class="scroll"><table><thead><tr><th>Store variant / ID</th><th>Supplier assignment</th><th>Selected ASIN</th><th>Fit</th><th>Decision / SKU</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<section id="monitoring"><h2>AutoDS connection status</h2><div class="box"><p><b>Price monitoring OFF. Stock monitoring OFF.</b> Current Amazon US defaults rechecked at __CHECKED__. Three Black rows are staged in the 96-row preview: 7/8 XS → Small-Medium, 7/8 M → Large-X-Large, Full Length M → Large-X-Large. Final Connect has not been submitted.</p>
<p>The Connect preview and the documented CSV template expose no per-import monitoring flags. The prior connection receipt recorded both flags becoming enabled despite OFF defaults. No verified way to preserve OFF throughout connection has been demonstrated.</p>
<p>A narrowly scoped test on a new unpublished two-variant draft is prepared and awaiting permission because it could briefly enable monitoring on that test draft. No test product has been created. <a href="connection-work/isolated-monitoring-test-plan.md">Exact test plan</a>.</p>
<p><a href="https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation">AutoDS's current instructions</a> require VariantSKU when connecting products with variants. The 24 storefront 3XL/4XL rows previously had no SKU; <a href="connection-work/sku-completion-COMPLETED.json">their unique SKUs are now saved</a>. The <a href="connection-work/sku-verification.json">fresh Shopify audit</a> confirms all 96 SKUs and exactly 24 SKU changes, with prices, quantities, tracking/policy and the other compared product fields preserved. AutoDS receipt of those SKUs is not yet verified. No CSV was uploaded.</p>
<img class="proof" src="connection-work/autods-staged-preview.png" alt="AutoDS unsaved mapping preview with three selected rows">
</div></section>
<section id="next"><h2>Execution order and remaining work</h2><ol>
<li>Resolve the monitoring behavior with the bounded unpublished test, only if its requested exception is approved. If monitoring turns on, the live target stays unconnected.</li>
<li>Recheck the low-stock and delayed-delivery supplier children. Validate fit samples for the chart-boundary differences and reconcile the storefront length description.</li>
<li>Confirm AutoDS receives the 24 newly saved SKUs. Their Shopify save and preservation audit are complete; a store-wide resync is not being used as an automatic workaround.</li>
<li>Populate all exact supplier children. With both monitoring flags demonstrably OFF, submit the scoped connection, reopen it, verify all 96 Buy Variant IDs and both switches, then compare Shopify with the baseline.</li></ol>
<p>No support contact is part of this sequence. No support message has been sent.</p></section>
<section id="evidence"><h2>Audit trail</h2><ul>
<li><a href="connection-work/completion-audit.json">Current completion audit</a> · <a href="connection-work/shopify-current-baseline.json">Current Shopify baseline</a> · <a href="connection-work/store-size-chart-current.json">Complete current size chart</a></li>
<li><a href="connection-work/monitoring-defaults-current.json">Current OFF switch receipt</a> · <a href="connection-work/autods-staged-preview.json">Three staged rows receipt</a></li>
<li><a href="connection-work/sinophant-size-chart-current.txt">Fresh SINOPHANT chart</a> · <a href="carbon-red-followup/mejing-size-chart.txt">MEJING chart</a></li>
<li><a href="connection-work/verified-mejing-children.json">19 MEJING child records</a> · <a href="connection-work/verified-sunclove-children.json">Three SUNCLOVE child records</a> · <a href="connection-work/sku-completion-COMPLETED.json">24 completed SKU assignments</a></li>
<li><a href="connection-work/shopify-before-sku-write.json">Before SKU save</a> · <a href="connection-work/shopify-after-sku-write.json">After SKU save</a> · <a href="connection-work/sku-mutation-request.json">Exact SKU request and rollback values</a> · <a href="connection-work/sku-verification.json">Preservation verification</a></li>
<li><a href="connection-work/sunclove-size-chart.txt">SUNCLOVE chart</a> · <a href="connection-work/usaupu-size-chart.txt">USAUPUP chart, rejected</a> · <a href="connection-work/chrleisure-size-chart.txt">CHRLEISURE chart, rejected</a></li>
<li><a href="review-history-0704.html">Earlier report — historical, superseded size decisions</a> · <a href="carbon-red-followup/monitoring-investigation.md">Prior monitoring investigation</a></li>
</ul><p>The initial baseline comparison found no changes; the subsequent authorized SKU save changed exactly 24 blank SKUs. The API read inspected the first 50 product metafields, including the full size chart; additional metafields exist, so this is not an all-metafield audit.</p></section></main>
<script>const data=__DATA__;const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render(){const q=document.querySelector('#search').value.toLowerCase(),m=document.querySelector('#filter').value;
const a=data.filter(r=>(m==='all'||m==='selected'&&r.selected_asin||m==='unresolved'&&!r.selected_asin||m==='plus'&&['2XL','3XL','4XL'].includes(r.store_size)||m==='sku'&&!r.shopify_sku)&&JSON.stringify(r).toLowerCase().includes(q));
document.querySelector('#count').textContent=a.length+' rows';
document.querySelector('#rows').innerHTML=a.map(r=>`<tr><td>${esc(r.store_color)} / ${esc(r.store_length)} / ${esc(r.store_size)}<br><small>${esc(r.shopify_variant_id)}</small></td><td>${esc(r.supplier_brand)} / ${esc(r.supplier_color)} / ${esc(r.supplier_size)}<br>Full Length</td><td>${r.selected_asin?`<a href="${esc(r.source_url)}">${esc(r.selected_asin)}</a>`:'Unresolved; purple candidate excluded'}</td><td>${esc(r.fit_comparison)}</td><td><span class="tag">${esc(r.decision)}</span><br>NOT SAVED<br>${r.shopify_sku?'SKU present':'SKU missing; replacement prepared'}</td></tr>`).join('');}
document.querySelector('#search').addEventListener('input',render);document.querySelector('#filter').addEventListener('change',render);render();</script></html>"""
page = page.replace("__SIZES__", size_rows).replace("__CARDS__", cards).replace("__SOURCES__", source_rows)
page = page.replace("__RED_SIZES__", red_size_rows).replace("__SUN_SOURCES__", sun_source_rows)
page = page.replace("__CHECKED__", esc(off["checkedAt"])).replace("__DATA__", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"))
history = ROOT / "review-history-0704.html"
if not history.exists():
    history.write_text((ROOT / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
history_page = history.read_text(encoding="utf-8")
if "<b>Historical report.</b>" not in history_page:
    history_page = history_page.replace("<main>", '<main><div class="notice"><b>Historical report.</b> This nominal map is superseded. <a href="index.html">Open the current size and connection plan</a>.</div>', 1)
    history.write_text(history_page, encoding="utf-8")
write("connection-work/additional-image-manifest.json", [
    {"source": children[("Hot Fudge", "2XL")]["hero"], "localFile": "images/mejing-brown-xl.jpg"},
    {"source": children[("Volcanic Ash", "2XL")]["hero"], "localFile": "images/mejing-deep-grey-xl.jpg"},
    {"source": children[("Grass Grey Green", "2XL")]["hero"], "localFile": "images/mejing-olive-green-xl.jpg"},
    {"source": sun_children["Small-Medium"]["hero"], "localFile": "images/sunclove-burgundy.jpg"},
])
(ROOT / "index.html").write_text(page, encoding="utf-8")
(ROOT / "status.md").write_text(
    "# Current connection audit — 20 October 2026\n\n"
    "This supersedes the earlier nominal sizing report. See index.html and connection-work/completion-audit.json.\n\n"
    "- 96 current storefront variants reconciled; 96 supplier assignments selected. No unresolved color rows in the plan; nothing saved in AutoDS.\n"
    "- 19 exact MEJING children cover 38 rows. Store 2XL -> supplier XL; 3XL -> 2XL; 4XL -> 4XL; Evening Red XL -> supplier Large.\n"
    "- Other colors XS/S -> SINOPHANT Small-Medium; M -> Large-X-Large; L/XL -> XX-Large. S/M/L/XL retain documented 0.5–1-inch chart boundary differences.\n"
    "- Evening Red XS -> SUNCLOVE Small-Medium; S/M -> Large-X-Large; L -> XX-Large. XS/M ranges contained; S/L have one-inch lower-waist differences. Three verified Burgundy Full Length Two Pocket children; no purple substitute.\n"
    "- Both storefront lengths -> supplier Full Length, as authorized. Storefront 7/8 chart still says 25 inches and needs reconciliation before selling that promise.\n"
    "- 24 missing SKUs saved and read back in Shopify. All 96 SKUs are present and unique. AutoDS receipt of the new SKUs remains unverified.\n"
    "- 3 AutoDS rows staged; 0 connections saved. Price and stock monitoring defaults both OFF on latest inspection.\n"
    "- Final connection remains gated by unresolved OFF-throughout behavior. Unpublished test plan prepared; exception approval pending; no test created.\n"
    "- One Shopify mutation saved only 24 previously blank SKUs. Fresh audit verified prices, inventory quantities/settings, variant IDs and other compared product fields unchanged. No purchases, support messages or CSV upload.\n"
    "- Navy Blue 4XL: only two left at inspection. Some Brown/Deep Grey children have delayed delivery. Recheck before mapping/order use.\n"
    "- Next: approved isolated monitoring test, AutoDS SKU readback, exact 96-row connection and post-save audit. AutoDS-format CSV prepared and labeled DO NOT UPLOAD until gates clear.\n",
    encoding="utf-8")
print(json.dumps({k: v for k, v in audit.items() if k != "shopify_variant_changes_found"}, indent=2))
