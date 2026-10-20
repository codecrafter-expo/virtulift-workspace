"""Refresh navigation and final status from the saved, local evidence only."""
from pathlib import Path
import json, re, shutil
D=Path(__file__).resolve().parent
B=D.parent
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

facts=readj(D/'product-facts-and-assumptions.json')
facts['observedLabelDiscrepancy']={
    'reviewId':'R31XS6CEE96END','date':'2026-05-08',
    'reviewVariant':'Full Length / Large-X-Large / Black',
    'photographedLabel':{'size':'L-XL','polyesterPercent':77,'spandexPercent':23,'care':'Hand wash cold; hang dry; wash separately or with like colors'},
    'sourceImageUrl':'https://m.media-amazon.com/images/I/61kXqYe-B2L.jpg',
    'localImage':'../review-archive/media/3219c93b4506448a7a2ccb4105b40ef55eb8f68e32170c90e610e983b4525f6a.jpg',
    'interpretation':'Observed conflict with current listing. Cause and current-stock composition are unknown. Does not change user-directed strategy assumptions.'}
writej(D/'product-facts-and-assumptions.json',facts)

old=D/'previous-summaries';old.mkdir(exist_ok=True)
for name in ['README.md','latest-findings.md','research-capture-status.md']:
    if not (old/name).exists(): shutil.copy2(B/name,old/name)

(B/'README.md').write_text('''# Leggings research — Schwartz decision dossier

Current snapshot: 19 October 2026, America/New_York. The selling product is SINOPHANT B0CKZ4ZWYG. The offer is two pairs for $49.95, across the user's planned sizes and colors. Tummy control, strong shaping and opacity are accepted strategy assumptions.

Start with the [decision dossier](decision-dossier/index.html), which presents evidence, contradictions, the seven-desire comparison, awareness, sophistication, all 38 headline treatments and the phase audit. The recommended first angle is **A smoother silhouette you can comfortably live in**; it is a conditional message hypothesis, not a measured winner.

- [Customer review reader](review-archive/review-browser.html): 725 unique records, including 506 associated with the supplier anchor. Choose the local review-archive folder to load full captured bodies and search them.
- [All captured ad copy](decision-dossier/ad-audit/ad-review-browser.html): 2,185 copy groups mapped to 4,017 ad records. Available still/card imagery was also inspected; missing scrape fields remain missing.
- [Collection audit](decision-dossier/collection-audit.md): 423 image files, including 328 inspected original-gallery attachments. All discovered supplier photo identities are preserved; zero video files were saved.
- [Cross-platform evidence](evidence-explorer.html): 317 manually coded observations with source links and contradictions. The larger archive and coded ledger are different scopes.
- [Phase audit and next sequence](decision-dossier/foundation-audit.md).

The earlier Halara product dossier and comparison remain historical reference material; the SINOPHANT decision dossier supersedes them for the selling product and selected angle. Earlier summary files are preserved under decision-dossier/previous-summaries.

## Local rebuild

Run node wave-3/build-review-browser.mjs, node wave-3/refresh-explorer.mjs, then Python decision-dossier/finalize-package.py and Python decision-dossier/build-deliverables.py. These readers use local evidence and make no network calls. The archive recovery script separately depends on the original observed-capture transcript and downloaded files.

## Backup scope

The working folder remains in the Codex visualization workspace. Desktop/leggings-research/schwartz-foundation-20261019 contains the private-repository backup of reports, review records, scripts and manifests. The repository's media exclusion remains intact: the 423 image files stay local, with source URLs, paths, dimensions and hashes retained in manifests. No book PDF, full thread transcript, credentials or account-navigation data is included.
''',encoding='utf-8')

(B/'latest-findings.md').write_text('''# Current decision and evidence

The [complete decision dossier](decision-dossier/product-to-desire-decision.md) supersedes the earlier no-angle-selected status. Evidence and contradictions precede the recommendation there.

**First angle: A smoother silhouette you can comfortably live in.** The underlying desire is a preferred everyday appearance with comfort as a condition. The strongest alternative is comfort first; practical phone carrying is a second distinct challenger. This choice uses the user's express shaping/opacity assumptions and the $49.95 two-pair offer. It is not a measured advertising winner.

The evidence contains repeated purchases for comfort, explicit choice of pockets, dissatisfaction with insufficient control, and rejection for rolling, transparency or short life. Stronger pressure is not universally preferred. Value at a low Amazon price does not automatically establish value at the selling offer.

A photographed L-XL label in R31XS6CEE96END says 77% polyester / 23% spandex and hand-wash/hang-dry care, while the current listing says 92% / 8% and machine wash cold. The disagreement is preserved; current-stock identity and cause remain unresolved.

Coverage now includes 725 unique Amazon review IDs (506 linked to the supplier anchor), 423 saved image files, all 328 original-gallery attachments visually inspected, and all 2,185 captured-copy groups from the 4,017-record ad library reviewed. The 317-observation cross-platform coded ledger remains a distinct selected sample.

All discovered supplier photo references have original files. Videos remain incomplete: 15 review IDs have video evidence across the archive, including 12 supplier reviews; zero video files were saved after documented failed attempts. Posters do not count as videos.

See the [collection audit](decision-dossier/collection-audit.md), [phase audit](decision-dossier/foundation-audit.md), [38-treatment audit](decision-dossier/headline-treatment-audit.md) and [customer-photo findings](decision-dossier/customer-media-review/visual-findings.md). The immediate next work is supplier/assortment verification and original proof footage, followed by three matched message routes and an authorized conversion test.
''',encoding='utf-8')

(B/'research-capture-status.md').write_text('''# Current research capture status

Updated 19 October 2026, America/New_York. The [collection audit](decision-dossier/collection-audit.md) is the authoritative current coverage report; the [phase audit](decision-dossier/foundation-audit.md) separates completed strategy work from incomplete collection and future validation.

The archive contains 725 unique Amazon reviews (688 US-labeled and 37 other-country labels), including 506 linked to SINOPHANT B0CKZ4ZWYG. There are 423 saved image files: 328 original-gallery attachments, 71 thumbnails, 9 larger display images and 15 posters. All 328 original-gallery files were inspected. The discovered supplier-photo queue is empty. These are bounded observed windows, not all historical reviews or uploads.

There are 15 reviews with video evidence across the archive, including 12 supplier reviews. Downloads failed; zero playable video files were saved. All 12 discovered supplier posters are saved. Videos are not claimed watched.

Eleven bodies have expansion/truncation markers; the reader flags twelve records under its broader completeness rule. Two records lack page metadata. Individually preserved flags take precedence over assumptions about completeness.

The manually coded ledger remains 317 observations / 79 source groups: Amazon 115, Reddit 93, Facebook 56, other retailer 18, Mumsnet 15, Walmart 20. An observation is not necessarily a unique customer. Paid-ad comment attribution remains incomplete: one creative match does not establish paid origin. Five Walmart bodies were index-visible rather than confirmed in the current page rendering.

All captured copy groups and available imagery in the supplied 4,017-record ad corpus were reviewed. There are no supplied video/transcript or comment fields, and 197 records have no substantive captured copy. No performance ranking is inferred.

The earlier no-angle-selected status is superseded: **A smoother silhouette you can comfortably live in** is the conditional first message hypothesis under the user's shaping/opacity assumptions. See the [dossier](decision-dossier/index.html) for evidence, contradictions and alternatives.
''',encoding='utf-8')

# Preserve the old comparison as historical and make the current destination obvious.
p=B/'evidence-explorer.html';s=p.read_text(encoding='utf-8')
s=re.sub(r'<aside id="current-dossier"[\s\S]*?</aside>','',s)
banner='<aside id="current-dossier" style="padding:20px 5%;background:#fff1cb;border-bottom:2px solid #b18b35"><strong>Current SINOPHANT decision dossier is complete.</strong> <a href="decision-dossier/index.html">Open evidence, contradictions, chosen angle and phase audit</a>. This explorer preserves the earlier coded comparison; Halara product details and unselected-angle labels below are historical. Current coverage: 725 review records, 423 image files, 328 original-gallery attachments inspected; videos remain incomplete.</aside>'
s=s.replace('<body>','<body>'+banner,1);p.write_text(s,encoding='utf-8')
p=D/'media-recovery-queue.html';s=p.read_text(encoding='utf-8')
if 'id="recovery-complete"' not in s:
    s=s.replace('<body>','<body><p id="recovery-complete" style="padding:20px;background:#e5f5df"><strong>Historical collection worksheet — all photo items below were subsequently recovered.</strong> See <a href="remaining-media-queue.json">current empty photo queue</a> and <a href="collection-audit.md">final coverage audit</a>. Video files remain incomplete.</p>',1)
    p.write_text(s,encoding='utf-8')

# Report source-label coverage of cited examples without changing underlying evidence.
ids=set(re.findall(r'/srp/-/(R[A-Z0-9]+)',(D/'product-to-desire-decision.md').read_text(encoding='utf-8')))
unlabeled=[rid for rid in sorted(ids) if not readj(B/'review-archive/reviews'/f'{rid}.json').get('verifiedPurchaseLabelObserved')]
print(json.dumps({'updated':'navigation, current summaries, product discrepancy','cited_reviews_without_observed_verified_purchase_label':unlabeled}))
