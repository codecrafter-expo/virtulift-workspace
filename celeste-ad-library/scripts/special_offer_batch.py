"""Import completed, explicitly reviewed Special Offer production batches."""
from pathlib import Path
import json

def append_batches(ads, app, media, copy_data):
    sources=[]
    for manifest in sorted((app/'batches').glob('*/published.json')):
        batch=json.loads(manifest.read_text(encoding='utf-8'))
        if batch.get('status') != 'ready':
            continue
        root=manifest.parent
        rows=json.loads((root/'selection.json').read_text(encoding='utf-8'))
        prompts={j['code']:j for j in json.loads((root/'prompts.json').read_text(encoding='utf-8'))}
        assert len(rows)==batch['expectedCount']
        for rank,row in enumerate(rows,1):
            s=row['source']
            assert s['fmt']=='19', 'Special Offer source required'
            record=json.loads((root/'records'/f"{s['code']}.json").read_text(encoding='utf-8'))
            assert record.get('qaStatus')=='passed', f"Visual QA required: {s['code']}"
            image=media(root/row['output'])
            original=media(root/row['original'])
            assert image and original, f"Missing batch media: {s['code']}"
            ads.append({
                'id':row['id'],'brand':s['brand'],'format':'Special offer',
                'title':prompts[s['code']]['title'],'batch':batch['label'],'adSet':batch['adSet'],
                'sourceId':s['code'],'sourceUrl':s['foreplay'],'days':s['days'],
                'started':s.get('started'),'sourceLive':s.get('live'),
                'original':original,
                'originalCopy':copy_data(s.get('primary_text'),s.get('headline'),s.get('link_description')),
                'versions':[{'id':'oct27-bogo','label':'Oct 27 · V3 BOGO','image':image,
                    'copy':{},'prompt':record['prompt'],
                    'promptNote':'Source-faithful recreation using the current landing-page garment references.',
                    'note':'Review draft. Seasonal and urgency messaging retained from the selected source.',
                    'archived':False}],
                'cards':[],'rank':rank,'status':'review',
                'note':'Generated and visually reviewed. Ready for owner review.',
                'session':'30 distinct Special Offer recreations','sessionId':batch['sessionId'],
                'landingPage':batch['landingPage']
            })
        sources.append(str(manifest.relative_to(app)).replace('\\','/'))
    return sources
