"""Check local deliverable links and saved file integrity, without network access."""
from pathlib import Path
import json,re,hashlib,html
from urllib.parse import urlsplit,unquote
D=Path(__file__).resolve().parent
B=D.parent
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
errors=[];checked=[]
for p in [D/'index.html',D/'ad-audit/ad-review-browser.html',B/'review-archive/review-browser.html',B/'evidence-explorer.html']:
    s=p.read_text(encoding='utf-8');links=[]
    # Static hrefs only; runtime-generated links are verified against their manifests.
    for v in re.findall(r'href="([^"]+)"',s.split('<script')[0]):
        v=html.unescape(v);u=urlsplit(v)
        if u.scheme or v.startswith('#') or not u.path:continue
        target=(p.parent/unquote(u.path)).resolve()
        links.append(v)
        if not target.exists(): errors.append({'file':str(p.relative_to(B)),'missingLink':v})
    checked.append({'file':str(p.relative_to(B)),'localLinksChecked':len(links)})

manifest=readj(B/'review-archive/media-download-manifest.json')
unique={}
for a in manifest['assets']:
    if not a.get('fileDownloaded'): continue
    for v in a.get('versions',[]):
        if v.get('file'):unique[v['file']]=v
for name,v in unique.items():
    p=B/'review-archive'/name
    if not p.is_file():errors.append({'missingMedia':name});continue
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    expected=v.get('sha256') or (p.stem if re.fullmatch('[0-9a-f]{64}',p.stem) else None)
    if expected and digest!=expected:errors.append({'hashMismatch':name})
visual=readj(D/'customer-media-review/visual-review.json')
idx=readj(B/'review-archive/review-index.json')
flagged=[r['reviewId'] for r in idx['reviews'] if r.get('bodyCompleteness')!='visible_body_captured_no_truncation_marker']
report={'status':'PASS' if not errors else 'FAIL','localLinks':checked,'mediaFilesChecked':len(unique),'originalGalleryImagesInspected':visual['reviewed'],'reviewBodiesFlaggedUnderReaderRule':flagged,'errors':errors,'browserVisualQA':'Not performed: local file URL was not permitted by browser tool. Filesystem integrity and inline JavaScript syntax checked separately.'}
(D/'final-package-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
if errors: raise SystemExit(1)
