"""Review-only Carbon/Evening Red follow-up; no live mapping or settings writes."""
from pathlib import Path
from urllib.parse import urlparse
import html
import json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "carbon-red-followup"
SPECS = [
    ("Navy Blue", "3XL", "B0H9V88S54", "mejing-navy-blue-3xl-comparison.json"),
    ("Navy Blue", "4XL", "B0H9TZW89N", "mejing-navy-blue-4xl-confirmed.json"),
    ("Deep Burgundy", "3XL", "B0H9RSW4NR", "mejing-deep-burgundy-3xl-confirmed.json"),
    ("Deep Burgundy", "4XL", "B0H9SDDZLC", "mejing-deep-burgundy-4xl-confirmed.json"),
]
PROPOSALS = {
    "Carbon": ("MEJING", "Navy Blue",
               "Recommended closest inspected plus-size color under the merchant's closest-color instruction. "
               "Dark blue-charcoal family; supplier appears darker/bluer. Not an exact shade or garment match; fit unresolved."),
    "Evening Red": ("MEJING", "Deep Burgundy",
                    "Recommended closest inspected plus-size color under the merchant's closest-color instruction. "
                    "Similar dark wine family; supplier appears darker/plummier. Not an exact shade or garment match; fit unresolved."),
}


def build_carbon_red():
    catalog = []
    for color, size, asin, filename in SPECS:
        source = json.loads((DATA / filename).read_text(encoding="utf-8"))
        supplier_size = f"{size[0]}X-Large Plus"
        labels = {h["label"] for h in source["headers"]}
        texts = {" ".join(h["text"].split()) for h in source["headers"]}
        assert f"Selected Color is {color}. Tap to collapse." in labels, filename
        assert f"Selected Size is {supplier_size}. Tap to collapse." in labels, filename
        assert f"Color: {color}" in texts and f"Size: {supplier_size}" in texts, filename
        assert urlparse(source["url"]).path == f"/dp/{asin}", filename
        assert {r["asin"] for r in source["radios"]} == {asin}, filename
        assert 'with Pockets 27"' in source["title"], filename
        assert source["availability"] == "In Stock" or source["availability"].startswith("Only "), filename
        catalog.append({
            "brand": "MEJING", "color": color, "store_size_candidate_NOT_APPROVED": size,
            "supplier_size": supplier_size, "asin": asin,
            "url": f"https://www.amazon.com/dp/{asin}",
            "availability_at_inspection": source["availability"],
            "checked_at": source["checkedAt"], "length": "Full Length",
            "pockets": "Two deep side pockets, explicit listing feature",
            "waist_inches": "40.5–46.5" if size == "3XL" else "43.5–49",
            "hip_inches": "49.5–56" if size == "3XL" else "52–59",
            "inseam_inches": "27", "fabric": "75% Polyamide / 25% Spandex",
            "hero": source["hero"], "evidence_file": f"carbon-red-followup/{filename}",
            "status": "RECOMMENDED CLOSEST COLOR; FIT UNRESOLVED; NOT SAVED",
        })
    (DATA / "recommended-children.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    lookup = {(c["brand"], c["color"], c["store_size_candidate_NOT_APPROVED"]): c for c in catalog}
    jobs = [(lookup[("MEJING", color, "4XL")]["hero"],
             ROOT / "images" / f"mejing-{color.lower().replace(' ', '-')}.jpg")
            for color in ("Navy Blue", "Deep Burgundy")]
    grey = json.loads((DATA / "mejing-deep-grey-4xl-confirmed.json").read_text(encoding="utf-8"))
    jobs.append((grey["hero"], ROOT / "images" / "mejing-deep-grey.jpg"))
    table = "".join(
        f'<tr><td>{html.escape(c["color"])}</td><td>{c["supplier_size"]}</td>'
        f'<td><a href="{c["url"]}">{c["asin"]}</a></td>'
        f'<td>{html.escape(c["availability_at_inspection"])}</td>'
        f'<td><a href="{c["evidence_file"]}">Selected child + timestamp</a></td></tr>'
        for c in catalog
    )
    cards = "".join(
        f'<article><h3>{store_color} → MEJING {color}</h3><div class="pair">'
        f'<figure><img src="images/store-{store_color.lower().replace(" ", "-")}.png" alt="Existing {store_color} storefront photograph">'
        f'<figcaption>Existing storefront photograph</figcaption></figure>'
        f'<figure><img src="images/mejing-{color.lower().replace(" ", "-")}.jpg" alt="MEJING {color} source photograph">'
        f'<figcaption>Recommended closest color, different garment</figcaption></figure></div>'
        f'<p>{html.escape(issue)}</p></article>'
        for store_color, (_, color, issue) in PROPOSALS.items()
    )
    section = f"""<section id="carbon-red"><h2>Carbon and Evening Red: four verified plus-size candidates</h2>
<div class="notice"><b>All 20 primary-supplier gaps now have provisional backup candidates.</b>
This follow-up adds eight storefront rows: Carbon and Evening Red in 3XL/4XL, across both length labels.
There are now 76 primary candidates plus 20 backup candidates in the nominal 96-row matrix.
<b>0 mappings saved.</b> Fit translation and a verified pre-save monitoring path remain unresolved.</div>
<p>The merchant authorized the closest reasonable colors. My photo-based recommendation is
<b>MEJING Navy Blue for Carbon</b> and <b>MEJING Deep Burgundy for Evening Red</b>.
These are the 27-inch full-length, two-side-pocket children. The 25-inch listing and transient Amazon selector states are excluded.</p>
<div class="cards">{cards}</div>
<p>Photo comparison is a visual judgment, not a measured shade test. Camera lighting, fabric sheen, seams and pocket placement differ.
The Navy option preserves Carbon's blue undertone better than the neutral greys inspected.
Deep Burgundy stays in Evening Red's wine family rather than the earlier bright-red or purple alternatives.</p>
<div class="scroll"><table><thead><tr><th>Supplier color</th><th>Selected size</th><th>Exact child</th><th>Stock when inspected</th><th>Evidence</th></tr></thead><tbody>{table}</tbody></table></div>
<p>Checked 20 October 2026, approximately 06:53–07:00 EDT. Navy Blue 4XL showed only two left.
Displayed price was $16.99 per pair for the inspected colored options. Recheck stock, seller, price and selected child before use.</p>
<details><summary>Alternative inspected: MEJING Deep Grey</summary>
<div class="pair"><figure><img src="images/store-carbon.png" alt="Store Carbon"><figcaption>Carbon</figcaption></figure>
<figure><img src="images/mejing-deep-grey.jpg" alt="MEJING Deep Grey"><figcaption>Deep Grey: more neutral, not selected for Carbon</figcaption></figure></div>
<p>Verified 3XL <a href="https://www.amazon.com/dp/B0H9VC6FKS">B0H9VC6FKS</a> and 4XL
<a href="https://www.amazon.com/dp/B0H9VPP7L9">B0H9VPP7L9</a>. These are comparison candidates only.
Deep Grey may merit a separate Volcanic Ash comparison; it does not replace the earlier candidate in this matrix.</p></details>
<h3>Fit: the main customer-satisfaction uncertainty</h3>
<div class="scroll"><table><thead><tr><th>Brand / label</th><th>Waist, inches</th><th>Hips, inches</th><th>Inseam</th></tr></thead><tbody>
<tr><td>MEJING 3XL (US 24–26)</td><td>40.5–46.5</td><td>49.5–56</td><td>27</td></tr>
<tr><td>MEJING 4XL (US 28–30)</td><td>43.5–49</td><td>52–59</td><td>27</td></tr>
<tr><td>SINOPHANT 3XL</td><td>38–42</td><td>46–54</td><td>27–27.5</td></tr>
<tr><td>SINOPHANT 4XL</td><td>42–46</td><td>55–60</td><td>27–27.5</td></tr></tbody></table></div>
<p>MEJING's waist range is larger at the same label; its 4XL hip range starts and ends lower.
The existing storefront has no 3XL/4XL body chart. The two pairs should therefore be chosen by body measurements,
not assumed interchangeable by label. MEJING uses 75% polyamide / 25% spandex; it is a different construction from SINOPHANT.</p>
<h3>What the customers actually support</h3>
<p>The inspected listing showed 4.5/5 from 24 global ratings across variants, with eight visible US reviews.
That is a small, mixed sample. A verified purchaser of Navy Blue / 27-inch / 3XL gave four stars and described fair quality for the price.
A Deep Burgundy / 27-inch / L Vine reviewer liked its rich color and softness, but warned about tight sizing and sheerness when overstretched.
The Burgundy comment is neither a paid-purchase review nor evidence of 3XL/4XL fit.</p>
<p>Fit comments conflict: a verified XL buyer found the usual size a little tight; a verified buyer who normally wears 2XL
ordered 3XL and found bagginess. Other reviewers liked softness and pockets.
No inspected review establishes happiness with our Carbon/Evening Red substitution or validates 4XL fit.
The color recommendation is reasonable; a satisfaction guarantee is not supported by this evidence.</p>
<p><a href="carbon-red-followup/assessment.md">Full findings and next steps</a> ·
<a href="carbon-red-followup/mejing-size-chart.txt">Supplier chart</a> ·
<a href="carbon-red-followup/mejing-product-details.txt">Material and pocket details</a> ·
<a href="carbon-red-followup/mejing-reviews-visible.txt">Visible customer reviews</a> ·
<a href="carbon-red-followup/recommended-children.json">Four recommended child records</a></p></section>"""
    return catalog, lookup, jobs, section
