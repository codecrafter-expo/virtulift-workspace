"""Build a provenance-first shortlist from preserved, observed Amazon reviews.

No network calls, Shopify writes, invented reviewers, rating changes, or media
reassignment. The full captured source bodies remain in the research archive.
"""
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVE = Path(
    "C:/Users/keita/.codex/visualizations/2026/10/19/"
    "01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2/review-archive"
)
SELECTED = json.loads((ROOT / "candidate-selected-media.json").read_text(encoding="utf-8"))

# Each quote is an unaltered, contiguous excerpt from the captured body.
# Headlines are editorial topic labels, not fabricated review titles.
COPY = {
    "R29Z7RTKEX1ADR": (
        "Shape and softness",
        "They suck me in, they are soft and they are great quality!",
        "Personal shaping experience; the original also mentions a discounted purchase.",
    ),
    "R3IMR475ZH0SMY": (
        "A flattering fit",
        "These leggings are so soft like silk, they fit perfectly and hide your tummy pretty good.",
        "The reviewer describes her own size and body; do not imply universal fit.",
    ),
    "R2T1YK976EYTFF": (
        "Held in, still comfortable",
        "It made me feel good holding everything together but also wasn’t too tight where I couldn’t breath!",
        "Original postpartum context is personal apparel comfort, not recovery or medical evidence.",
    ),
    "RCTGPCKBMABZP": (
        "A waistband that works",
        "These are so soft and comfy! The best part…they don’t roll down at the waist!",
        "The original says true to size for this reviewer; do not universalize no-roll performance.",
    ),
    "R21AIRMYZYMW0X": (
        "Easy movement",
        "I have such freedom of motion in these for yoga and dance",
        "Source initially limits opacity observation to black, with later blue and brown update.",
    ),
    "R2O0DMBCAPUPY5": (
        "Worn on a real hike",
        "Held up well during my gruesome hike. They were not constricting or made me feel any hotter.",
        "Original mentions extra leg material and ordering a smaller size afterward.",
    ),
    "R14PU0ZQF36R3Q": (
        "That soft fabric feeling",
        "When people say these are buttery soft that's no joke.",
        "Phone brand and model occur elsewhere in the source; neither appears in this excerpt.",
    ),
    "R3PXHPJOJNKHWK": (
        "Comfort at the waist",
        "Don't roll at the waist at all for me. This is a big positive im my book.",
        "Original calls fabric thin/summer weight and reports only one wear before washing.",
    ),
    "R3S8U4DO368TBR": (
        "Comfort for a full day",
        "these are buttery soft and I walked thru the park all day comfortable in these leggings!!",
        "Original names a theme park and calls pockets somewhat low on the leg; neither is rewritten.",
    ),
    "R1MVNW9EELNKNM": (
        "A pair she keeps wearing",
        "I have washed these multiple times no alterations to fabric or structure.",
        "Original reports slight tummy control, not strong compression; a retailer comparison is omitted.",
    ),
    "RHNBCBUODU9SQ": (
        "Softness and deep pockets",
        "The pockets are amazingly deep, and did I mention how soft these leggings are?",
        "Original says L/XL was slightly loose and fabric not thick; lighter-color opacity untested.",
    ),
    "R3579J5HVBBSTM": (
        "Comfort from morning onward",
        "I wore these all day and didn't want to take them off.",
        "Reviewer is 5 feet 11 inches; her length experience is not universal sizing evidence.",
    ),
    "R34OC2VJ6LZRGS": (
        "Easy outfit options",
        "I can wear these with flip flops or boots. Love them!",
        "A favorable 2XL fit observation; no promise of identical fit in every variant.",
    ),
    "R2VDIOB634RQGO": (
        "From workouts to outfits",
        "You can wear them to work out or dress them up with a nice blouse for a business casual look.",
        "An initial impression; the reviewer says she cannot wait to wear them.",
    ),
    "R2YANRHR3WURNB": (
        "An everyday favorite",
        "They are soft and do not show anything underneath. So stretchy and great for any outfit!",
        "Personal black-variant coverage experience; not an opacity test across colors and sizes.",
    ),
    "R3FCPI7C60YV1Y": (
        "More colors, more outfits",
        "With all the different color choices they are so versatile. The fit is just right.",
        "Source listing variant is Plum Purple, with a stated purchase of several colors.",
    ),
    "R3K4C80DLG32M4": (
        "Pockets plus soft fabric",
        "I love the 2 pockets, the soft and breathable material.",
        "Photo depicts the Color Line patterned variant, not the black variant.",
    ),
    "R39POR2SHG80TQ": (
        "Back for another pair",
        "I love these leggings, they stay up while you’re working out and are light.",
        "The original also reports purchasing a second pair; no generalized durability claim.",
    ),
    "R2DQ8YINFNY4MM": (
        "Softness and fit",
        "Very cute and a nice material… very soft!",
        "Source includes S/M, 5 feet 7 inches, and 145 pounds; retained in original archive.",
    ),
    "RRWNC23U3847B": (
        "Ready for the everyday",
        "I’m a preschool teacher so I live in leggings! They are soft, light weight, not see thru!",
        "Personal black-variant review; the photo is an outfit scene with limited garment detail.",
    ),
    "RVITX32KEFTOJ": (
        "Her morning-walk pair",
        "This is the third pair I have purchased, I wear them EVERY DAY for my morning walk.",
        "A repeated-purchase anecdote, not a population-level repeat purchase statistic.",
    ),
    "R38ASVLWA4NH2G": (
        "The pocket makes a difference",
        "Love the fit. Love the material, so soft. Very comfortable. Love the side phone pocket.",
        "Product-only customer attachment; no wearer fit is inferred from the picture.",
    ),
    "R1UQ9VN5886LUQ": (
        "Fitted without feeling too tight",
        "I got them in large - x large and they fit me perfectly, form fitting, but not overly tight.",
        "Reviewer speculates a smaller size might fit; do not turn that speculation into size guidance.",
    ),
    "R12N29KWVOC0MI": (
        "Comfort while working out",
        "Comfortable workout legging. Perfect for working out as they don’t slide down and they last awhile.",
        "The source does not provide a duration or controlled durability test.",
    ),
    "ROZNCGZYMRVI0": (
        "Coverage she appreciates",
        "I also really love the coverage and height of the waistband at the top.",
        "Original reviewer chose L/XL from size chart despite normally wearing medium.",
    ),
    "RPHMKKZUMCRT1": (
        "Good coverage, good feeling",
        "Love them!! Comfortable, high waisted, side pockets, opacity is good you can’t see through them. Look great, feel great",
        "The source variant is Grey; image shows a product laid out, not a squat test.",
    ),
    "R34858ZTLP1KUU": (
        "Room to move",
        "They fit well and allow easy movement, which makes them great for workouts or casual days.",
        "Light Blue is the captured variant; photo color appearance is not a calibrated color reference.",
    ),
    "R3IS967TFO1NUE": (
        "Comfort and confidence",
        "By far the softest leggings! They stretch nicely and fit comfortably.",
        "Original has postpartum context; selected image includes a baby with face already covered by source.",
    ),
    "RKNBS2CNNL27L": (
        "High waist, useful pockets",
        "Love the high waist but the pockets are a major plus. Very comfortable and soft.",
        "The source mentions vacuum packaging; it is not represented as premium gift packaging.",
    ),
    "R1OWG4XUXQ0398": (
        "Easy to move in",
        "Theses fit well and I love the high waist. The fit is spot on!",
        "Leopard variant is labeled; source mentions a dance fitness class, omitted from the short excerpt.",
    ),
}

all_reviews = [
    json.loads(file.read_text(encoding="utf-8"))
    for file in (ARCHIVE / "reviews").glob("*.json")
]
exact_listing = [r for r in all_reviews if "B0CKZ4ZWYG" in r.get("sourceAsins", [])]
reviews = []
photos_seen = set()
for selection in SELECTED:
    review_id = selection["reviewId"]
    source_file = ARCHIVE / "reviews" / f"{review_id}.json"
    source = json.loads(source_file.read_text(encoding="utf-8"))
    headline, quote, context = COPY[review_id]
    assert quote in source["bodyText"], review_id
    assert len(quote.split()) <= 25, (review_id, len(quote.split()))
    assert source["rating"] == 5 and not source["incentiveLabelObserved"], review_id
    assert source["sourceAsins"] == ["B0CKZ4ZWYG"], review_id
    photo = selection["photo"]
    assert photo["reviewIds"] == [review_id], review_id
    photo_id = re.search(r"/images/I/([^./]+)", photo["url"]).group(1)
    source_image_ids = {
        match.group(1)
        for url in source["media"]["imageUrls"]
        if (match := re.search(r"/images/I/([^./]+)", url))
    }
    assert photo_id in source_image_ids, (review_id, photo_id)
    assert photo["sha256"] not in photos_seen, review_id
    photos_seen.add(photo["sha256"])
    media_file = Path(photo["file"])
    assert hashlib.sha256(media_file.read_bytes()).hexdigest() == photo["sha256"]
    observed_asset = next(
        asset
        for asset in source["media"]["downloadAssets"]
        if asset["url"] == photo["url"]
        and any(v["sha256"] == photo["sha256"] for v in asset.get("versions", []))
    )
    assert observed_asset["kind"] == "image"
    assert observed_asset["status"] == "downloaded_and_preserved"
    assert source["bodyCompleteness"] == "visible_body_captured_no_truncation_marker"
    reviews.append(
        {
            "rank": selection["rank"],
            "reviewId": review_id,
            "headline": headline,
            "quote": quote,
            "quoteWordCount": len(quote.split()),
            "quoteHandling": "Exact contiguous excerpt; no words changed.",
            "brandEdits": [],
            "author": source["author"],
            "rating": source["rating"],
            "dateText": source["dateText"],
            "countryText": source["countryText"],
            "variantText": source["variantText"],
            "verifiedPurchaseLabelObservedOnSource": source["verifiedPurchaseLabelObserved"],
            "incentiveLabelObservedOnSource": source["incentiveLabelObserved"],
            "sourceUrl": source["reviewUrls"][0],
            "sourceAsins": source["sourceAsins"],
            "sourceIdentityStatus": source["sourceIdentityStatus"],
            "sourcePageProvenance": source["sourceMetadataObservations"],
            "originalBodyFile": str(source_file).replace("\\", "/"),
            "originalBodySha256": hashlib.sha256(source["bodyText"].encode()).hexdigest(),
            "bodyCompleteness": source["bodyCompleteness"],
            "contextAndLimitations": context,
            "photo": {
                "url": photo["url"],
                "localFile": str(media_file).replace("\\", "/"),
                "sha256": photo["sha256"],
                "width": photo["width"],
                "height": photo["height"],
                "reviewIds": photo["reviewIds"],
                "preservationBasis": photo["preservationBasis"],
                "originalMediaId": photo_id,
                "originalThumbnailAttachmentMatch": True,
                "versionReceipts": observed_asset["versions"],
                "visualInspection": "Reviewed in this task at contact-sheet resolution.",
                "contactSheet": f"candidate-contact-{(selection['rank'] - 1) // 10 + 1}.jpg",
                "mediaType": "photo",
            },
        }
    )

positive = [r for r in exact_listing if r.get("rating", 0) >= 4]
positive_media = [
    r for r in positive if r["media"].get("imageUrls") or r["media"].get("videoUrls")
]
positive_original = [
    r
    for r in positive
    if any(
        m["kind"] == "image"
        and m.get("mediaType") == "high_resolution_as_labeled_in_capture"
        and m.get("versions")
        for m in r["media"].get("downloadAssets", [])
    )
]

report = {
    "purpose": "30 featured supplier-product photo reviews for V3; editorial selection, not Amazon's ranking.",
    "sourceProduct": "SINOPHANT B0CKZ4ZWYG listing and displayed full-length pocket-leggings variants",
    "status": "30 source-linked photo excerpts ready for implementation; no Shopify writes performed by this audit",
    "counts": {
        "allArchivedReviews": len(all_reviews),
        "exactListingArchivedReviews": len(exact_listing),
        "positiveExactListingReviews": len(positive),
        "positiveExactListingReviewsWithObservedMedia": len(positive_media),
        "positiveExactListingReviewsWithSavedOriginalPhotos": len(positive_original),
        "fiveStarWithinSavedOriginalPhotoPool": sum(r["rating"] == 5 for r in positive_original),
        "selectedUniqueReviewIds": len(reviews),
        "selectedDistinctOriginalPhotos": len(photos_seen),
        "selectedPlayableVideos": 0,
    },
    "selectionMethod": [
        "The review was captured on the exact B0CKZ4ZWYG supplier listing, including its pooled size/color variants.",
        "Five-star rating and original reviewer metadata retained; no observed incentive badge.",
        "An original photo download is bound to the same review ID by observed thumbnail mapping and preserved receipt.",
        "Current local file SHA-256 matches the preserved hash; a distinct photo is selected for each review.",
        "Selected original photos were visually inspected in this task.",
        "Excerpts retain customer spelling, grammar, tone, and scoped first-person claims.",
        "Priority order: fit/shaping and comfort, movement, everyday use, pockets, colors, repeat purchase.",
        "The selection is explicitly featured positive evidence and is not a representative sentiment sample.",
    ],
    "displayRequirements": [
        "Use the neutral heading Customer photos & reviews per user direction; retain source links and do not imply Celeste purchases.",
        "Keep original authors, dates, ratings, variants, and direct source links.",
        "Use editorial topic labels as labels, not attributed original review titles.",
        "Preserve the individual experience framing; do not convert quotes into universal product claims.",
        "No visible product-brand names occur in the selected quote text; no name substitution is required.",
        "Phone model and product brand mentions elsewhere in original bodies remain intact in the private source archive.",
        "Do not add these to a Celeste aggregate rating, verified-buyer count, or original native-review total.",
        "Do not call a saved video poster a playable video.",
    ],
    "knownExclusions": [
        {"reviewId": "R1LVGUIRDR4PK2", "reason": "Catalog-style product image; not useful original customer-use media."},
        {"reviewId": "R1WL203BFT9JV1", "reason": "Tiny product-style attachment and instruction-like review text."},
        {"reviewId": "R354YU2RUW5178", "reason": "Extracted body is only a helpful-vote string; title must not be substituted for missing body."},
        {"reviewId": "RR0ESCQ7B39QF", "reason": "Five-star source explicitly contradicts strong tummy control/squat opacity; not cherry-picked for a shaping testimonial."},
        {"reviewId": "R1N6LMN4OVG6U8", "reason": "Five-star rating accompanies a care-label complaint."},
        {"reviewId": "R3VFB6XMMNQJWW", "reason": "Four-star source reports roll-down and underwear visibility; not excerpted as unqualified shaping proof."},
    ],
    "gaps": [
        "No downloaded playable customer videos exist in this archive.",
        "This is preserved observed evidence from prior browser captures, not a fresh complete Amazon crawl.",
        "Original photo attachment is confirmed; independent identity authentication and actual Celeste purchase are not.",
        "Public availability and user instruction do not establish a creator usage-license record; no such record was supplied in the archive.",
        "Variant-level product mapping and consistency with the V3 product remain an integration check for the main task.",
    ],
    "reviews": reviews,
}
(ROOT / "featured-review-shortlist.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
(ROOT / "audit-summary.json").write_text(
    json.dumps({key: value for key, value in report.items() if key != "reviews"}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(json.dumps(report["counts"]))
