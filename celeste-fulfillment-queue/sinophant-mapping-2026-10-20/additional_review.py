"""Verified backup candidates only; never writes to a live store or AutoDS."""
from pathlib import Path
from urllib.parse import urlparse
import html
import json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "additional-suppliers"
SPECS = [
    ("Walifrey", "Brown", "3XL", "3X-Large", "B0D9NJW9BW", "Walifrey-pocketed-Brown-3xl-confirmed.json"),
    ("Walifrey", "Brown", "4XL", "4X-Large", "B0D9NJDCVB", "Walifrey-pocketed-Brown-4xl-confirmed.json"),
    ("Walifrey", "Grey", "3XL", "3X-Large", "B0D9NGJG5P", "Walifrey-pocketed-Grey-3xl-confirmed.json"),
    ("Walifrey", "Grey", "4XL", "4X-Large", "B0D9NJ214K", "Walifrey-pocketed-Grey-4xl-confirmed.json"),
    ("Leafigure", "Armygreen", "3XL", "3X-Large Plus", "B0F5H4JTH7", "Leafigure-Armygreen-3xl-confirmed.json"),
    ("Leafigure", "Armygreen", "4XL", "4X-Large Plus", "B0F5H6CVWZ", "Leafigure-Armygreen-4xl-confirmed.json"),
]
PROPOSALS = {
    "Hot Fudge": ("Walifrey", "Brown", "Similar dark-brown family; supplier photo is darker. Exact shade and fit not established."),
    "Volcanic Ash": ("Walifrey", "Grey", "Neutral grey family, but visibly lighter than the storefront charcoal. Color exception requires a decision."),
    "Grass Grey Green": ("Leafigure", "Armygreen", "Similar olive family; supplier photo appears darker and more saturated. Exact shade and fit not established."),
}


def build_additional():
    catalog = []
    for brand, color, store_size, supplier_size, asin, filename in SPECS:
        source = json.loads((DATA / filename).read_text(encoding="utf-8"))
        labels = {h["label"] for h in source["headers"]}
        texts = {h["text"] for h in source["headers"]}
        assert f"Selected Color is {color}. Tap to collapse." in labels, filename
        assert f"Selected Size is {supplier_size}. Tap to collapse." in labels, filename
        assert f"Color: {color}" in texts and f"Size: {supplier_size}" in texts, filename
        assert f"/dp/{asin}" in urlparse(source["url"]).path, filename
        assert "with Pockets" in source["title"], filename
        assert source["availability"].strip() == "In Stock", filename
        selected = [c for c in source["colors"] if c["selected"] == "true"]
        assert len(selected) == 1 and selected[0]["asin"] == asin and selected[0]["color"] == color, filename
        catalog.append({
            "brand": brand, "color": color, "store_size_candidate_NOT_APPROVED": store_size,
            "supplier_size": supplier_size, "asin": asin,
            "url": f"https://www.amazon.com/dp/{asin}",
            "availability_at_inspection": "In Stock", "checked_date": "2026-10-20",
            "length": "Full Length", "pockets": "Two side pockets, explicit listing feature",
            "waist_inches": "37–42" if store_size == "3XL" else "41–46",
            "hip_inches": "49–54" if store_size == "3XL" else "54–59",
            "inseam_inches": "27–28" if brand == "Walifrey" else "26–26.5",
            "hero": source["hero"], "evidence_file": f"additional-suppliers/{filename}",
            "status": "VERIFIED SOURCE CHILD; STOREFRONT MAPPING NOT APPROVED OR SAVED",
        })
    (DATA / "verified-children.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    lookup = {(c["brand"], c["color"], c["store_size_candidate_NOT_APPROVED"]): c for c in catalog}
    jobs = [(lookup[(brand, color, "4XL")]["hero"], ROOT / "images" / f"backup-{color.lower()}.jpg")
            for brand, color in [("Walifrey", "Brown"), ("Walifrey", "Grey"), ("Leafigure", "Armygreen")]]
    esc = html.escape
    table = "".join(
        f'<tr><td>{c["brand"]}</td><td>{c["color"]}</td><td>{c["supplier_size"]}</td>'
        f'<td><a href="{c["url"]}">{c["asin"]}</a></td><td>In Stock at inspection</td>'
        f'<td>{c["inseam_inches"]} in</td><td><a href="{c["evidence_file"]}">Selected-child evidence</a></td></tr>'
        for c in catalog
    )
    cards = "".join(
        f'<article><h3>{esc(store_color)} → {esc(color)} <small>(candidate)</small></h3>'
        f'<div class="pair"><figure><img src="images/store-{store_color.lower().replace(" ", "-")}.png" alt="Storefront {esc(store_color)}">'
        f'<figcaption>Existing storefront photograph</figcaption></figure>'
        f'<figure><img src="images/backup-{color.lower()}.jpg" alt="{brand} {esc(color)}">'
        f'<figcaption>{brand}: verified pocketed child</figcaption></figure></div>'
        f'<p>{esc(issue)} Pocket construction and seams also differ.</p></article>'
        for store_color, (brand, color, issue) in PROPOSALS.items()
    )
    section = f"""<section id="new-backups"><h2>Three new links, six verified backup children</h2>
<p>Inspected 20 October 2026. Exact selected color, size, child URL, pockets and availability were checked. These are source candidates, not approved storefront equivalents.</p>
<div class="notice"><b>These six children provide 12 of the 20 provisional backup rows.</b>
Hot Fudge, Volcanic Ash and Grass Grey Green each have 3XL/4XL candidates for both storefront lengths.
The <a href="#carbon-red">new MEJING follow-up</a> supplies candidates for the other eight rows.
These earlier color and fit decisions remain provisional. All 96 AutoDS mappings remain unsaved.</div>
<ul><li><a href="https://www.amazon.com/dp/B0DYMNMWCS">New SINOPHANT link</a>: only Black exposed in verified 3XL/4XL selections; no nonblack gaps resolved.</li>
<li><a href="https://www.amazon.com/dp/B0C6Q2LBR9">Walifrey link</a>: plus colors are present, but pockets were not established for this listing.
Its visible related product led to a separate <a href="https://www.amazon.com/dp/B0CR3NFB2W">explicitly pocketed Walifrey listing</a>. The Brown/Grey children below come from that sibling, not the original URL.</li>
<li><a href="https://www.amazon.com/dp/B0F5H281D9">Leafigure link</a>: pockets explicit; Armygreen verified in both plus sizes.</li></ul>
<div class="scroll"><table><thead><tr><th>Brand</th><th>Color</th><th>Supplier size</th><th>Exact child ASIN</th><th>Availability</th><th>Chart inseam</th><th>Receipt</th></tr></thead><tbody>{table}</tbody></table></div>
<h3>Photo comparison and the unresolved shade decisions</h3><div class="cards">{cards}</div>
<p><b>Carbon:</b> its blue-charcoal appearance is different from Walifrey's neutral, lighter Grey. The same Grey has not been proposed for both storefront grey names.
<b>Evening Red:</b> the initial three-link search did not establish a wine-red match. The newer MEJING Deep Burgundy recommendation appears above.</p>
<h3>Fit still needs a decision</h3>
<p>Both new pocketed suppliers list 3XL waist 37–42 / hips 49–54 and 4XL waist 41–46 / hips 54–59 inches.
Walifrey lists a 27–28-inch inseam; Leafigure lists 26–26.5 inches. The storefront chart lists 28 inches and gives no 3XL/4XL body measurements.
The approved full-length rule covers the two storefront length labels; it does not establish that these suppliers fit identically.</p>
<p><a href="additional-suppliers/assessment.md">Full assessment and exclusions</a> · <a href="additional-suppliers/verified-children.json">Verified child catalog</a> ·
<a href="additional-suppliers/Walifrey-pocketed-size-chart.txt">Walifrey chart</a> · <a href="additional-suppliers/Leafigure-size-chart.txt">Leafigure chart</a></p>
</section>"""
    return catalog, lookup, jobs, section
