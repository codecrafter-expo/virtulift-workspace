"""Attach completed photo-inspection scope to archive records; preserve capture facts."""
from pathlib import Path
import json,collections
D=Path(__file__).resolve().parent;A=D.parent.parent/'review-archive'
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
v=readj(D/'visual-review.json');by_review=collections.defaultdict(set)
for photo in v['photos']:
    for rid in photo.get('reviewIds',[]):by_review[rid].add(photo['sha256'])
idx=readj(A/'review-index.json')
for item in idx['reviews']:
    rid=item['reviewId']
    if rid not in by_review:continue
    p=A/'reviews'/f'{rid}.json';r=readj(p)
    r['media']['visualContentInspected']=True
    r['media']['visualInspectionScope']={
        'originalGalleryFilesInspected':len(by_review[rid]),
        'sha256':sorted(by_review[rid]),
        'method':'Contact-sheet inspection with selected original-resolution label close-up; see visual audit for per-image scope.',
        'videoContentInspected':False,
        'audit':'../../decision-dossier/customer-media-review/visual-review.json'}
    writej(p,r)
    item['originalGalleryFilesVisuallyInspected']=len(by_review[rid])
idx['originalGalleryInspection']={'files':v['reviewed'],'reviews':len(by_review),'audit':'../decision-dossier/customer-media-review/visual-review.json','videosWatched':False}
writej(A/'review-index.json',idx)
print(json.dumps({'originalGalleryFiles':v['reviewed'],'reviewRecordsUpdated':len(by_review),'videoContentInspected':False}))
