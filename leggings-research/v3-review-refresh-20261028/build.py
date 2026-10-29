import json, re, hashlib
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT.parent / 'schwartz-foundation-20261019'
HANDLE = 'ultrasculpt-high-waisted-tummy-control-leggings-v3-0'
SELECTION = [
    ('R1MVNW9EELNKNM', [1, 2]),
    ('RHNBCBUODU9SQ', [0, 1]),
    ('R2UELWLKAN5CN9', [1, 0, 2]),
    ('R29Z7RTKEX1ADR', [0]),
    ('ROZNCGZYMRVI0', [0]),
    ('R2SBD7XT150FYP', [0, 1]),
    ('R3BDQYII04Z1GJ', [0]),
    ('R34OC2VJ6LZRGS', [0, 1]),
    ('RVITX32KEFTOJ', [0]),
    ('R1BJ7CR7KHQWK2', [0]),
]
REPLACED = ['rvw_b2_01410','rvw_b2_02801','rvw_b2_02672','rvw_b2_00746','rvw_b2_02711','rvw_b2_00991','rvw_b2_01629','rvw_b2_02352','rvw_b2_00357','rvw_b2_00756']
photos = json.loads((ARCHIVE/'decision-dossier/customer-media-review/visual-review.json').read_text(encoding='utf-8-sig'))['photos']
records, evidence = [], []
for rid, indexes in SELECTION:
    src = ARCHIVE/'review-archive/reviews'/f'{rid}.json'
    r = json.loads(src.read_text(encoding='utf-8-sig'))
    assert 'B0CKZ4ZWYG' in r['sourceAsins']
    assert r['bodyCompleteness'] == 'visible_body_captured_no_truncation_marker'
    date = datetime.strptime(r['dateText'].split(' on ')[-1], '%B %d, %Y').date().isoformat()
    assert date.startswith('2026-') and date <= '2026-10-28'
    ps = [p for p in photos if rid in p.get('reviewIds', [])]
    chosen = [ps[i] for i in indexes]
    assert all(Path(p['file']).exists() for p in chosen)
    variant = re.fullmatch(r'Fit Type: (.*?)Size: (.*?)Color: (.*)', r['variantText'])
    assert variant and variant[1] == 'Full Length' and variant[3] == 'Black'
    body = r['bodyText'].removeprefix('Click to play video\n')
    row = dict(review_id=rid, product_handle=HANDLE, product_id='8021469331507', reviewer_name=r['author'], rating=r['rating'], review_title=r['title'], review_body=body, review_date=date, sort_date=date, verified_buyer=False, incentivized=r.get('incentiveLabelObserved', False), size_purchased=variant[2], color_purchased=variant[3], source='supplier_review')
    for i,p in enumerate(chosen,1): row[f'image_{i}_url'] = p['url']
    records.append(row)
    evidence.append(dict(rank=len(records), reviewId=rid, sourceFile=str(src.relative_to(ROOT.parent)), sourceSha256=hashlib.sha256(src.read_bytes()).hexdigest(), originalDate=r['dateText'], sourceAsins=r['sourceAsins'], reviewUrls=r.get('reviewUrls'), originalBody=r['bodyText'], displayBody=body, photos=chosen, note='Original supplier review; not verified as a Celeste purchase. No authored review wording changed.'))

before = (ROOT/'before/sections/celeste-product-reviews.liquid').read_text(encoding='utf-8')
payload = json.dumps(records,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
config = "\n      // V3-only supplier review selection. Original dates and photo associations preserved.\n      const v3ReviewSelection = importConfig.productHandle === " + json.dumps(HANDLE) + " ? " + payload + " : [];\n      const v3ReviewRanks = new Map(v3ReviewSelection.map((review, index) => [review.review_id, index]));\n"
anchor = '      // Dynamic CSV selection:'
assert before.count(anchor)==1
after = before.replace(anchor,config+'\n'+anchor)
old = "          if (mode === 'images') return bi - ai || br - ar;"
new = """          if (mode === 'images') {
            const ap = v3ReviewRanks.get(a.dataset.reviewId) ?? Number.MAX_SAFE_INTEGER;
            const bp = v3ReviewRanks.get(b.dataset.reviewId) ?? Number.MAX_SAFE_INTEGER;
            return ap - bp || bi - ai || br - ar;
          }"""
assert after.count(old)==1
after=after.replace(old,new)
anchor = '          importLog(`Imported ${importedReviews.length} reviews`, importedReviews);'
replacement = """          if (v3ReviewSelection.length) {
            const replacedIds = new Set(REPLACED_IDS);
            const retained = importedReviews.filter(review => !replacedIds.has(review.review_id));
            // Fail closed if the source feed has drifted since this reviewed snapshot.
            if (importedReviews.length - retained.length !== v3ReviewSelection.length) {
              throw new Error('V3 review source changed; refresh the replacement mapping.');
            }
            importedReviews = [...v3ReviewSelection.map(normalizeReview), ...retained];
          }

""".replace('REPLACED_IDS',json.dumps(REPLACED))
assert after.count(anchor)==1
after=after.replace(anchor,replacement+anchor)
out = ROOT/'after/sections/celeste-product-reviews.liquid';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(after,encoding='utf-8')
(ROOT/'selected-reviews.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'patch-fragments.json').write_text(json.dumps(dict(config=config,sortOld=old,sortNew=new,importAnchor=anchor,importPatch=replacement),indent=2),encoding='utf-8')
print(json.dumps({'selected':len(records),'photos':sum(len(e['photos']) for e in evidence),'allOriginal2026Dates':True,'beforeMd5':hashlib.md5(before.encode()).hexdigest(),'afterSha256':hashlib.sha256(after.encode()).hexdigest()}))
