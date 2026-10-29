"""Check every video's assets, five unique options and exact copy provenance."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def check():
    data=load(ROOT/'data/kalorip.json');library=load(ROOT.parent/'celeste-ad-library/data/library.json');ads={a['id']:a for a in library['ads']};videos=data['videos'];assert len(videos)==23
    assert data['sourceLibrarySha256']==hashlib.sha256((ROOT.parent/'celeste-ad-library/data/library.json').read_bytes()).hexdigest(),'Copy source changed since review'
    assert len({v['id'] for v in videos})==23
    assert sum(v['batch']=='top20_quality_v1' for v in videos)==7
    assert sum(v['batch']=='batch2_quality_v1' for v in videos)==16
    for v in videos:
        path=ROOT/'kalorip/video'/v['filename'];assert path.is_file() and path.stat().st_size==v['bytes']
        assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==v['sha256'],v['id']+' video changed'
        assert (ROOT/v['poster'].lstrip('/')).is_file()
        original=Path(v['originalFile']['localPath']);assert original.is_file() and original.name==v['filename']
        assert hashlib.file_digest(original.open('rb'),'sha256').hexdigest()==v['sha256']
        assert v['originalFile']['oneDriveRelativePath']==str(original).split('\\OneDrive\\',1)[1]
        if v['video']:assert v['originalFile']['downloadUrl']=='https://leggings-ad-library.vercel.app'+v['video']
        else:
            combined=hashlib.sha256();total=0
            for part in v['originalFile']['parts']:
                payload=(ROOT/'kalorip/original-parts'/part['url'].split('/')[-1]).read_bytes()
                assert len(payload)==part['bytes'] and len(payload)<100_000_000
                assert hashlib.sha256(payload).hexdigest()==part['sha256']
                combined.update(payload);total+=len(payload)
            assert total==v['bytes'] and combined.hexdigest()==v['sha256']
        assert len(v['variations'])==5
        for field in ['primary','headline','description']:assert len({x['copy'][field] for x in v['variations']})==5,(v['id'],field,'duplicates')
        for x in v['variations']:
            assert x['reason']
            for field in ['primary','headline','description']:
                ref=x['fieldSources'][field];source=ads[ref['adId']]
                for part in ref['location'].split('/'):source=source[int(part)] if isinstance(source,list) else source[part]
                assert x['copy'][field]==source[field],(v['id'],field,'source copy changed')
            assert not re.search(r'\$|shipping|\boff\b|buy.*get',x['copy']['description'],re.I)
            assert not re.search(r'UltraSculpt|Celeste',x['copy']['headline'])
    report={'status':'PASS','videos':len(videos),'copyVariations':sum(len(v['variations']) for v in videos),'sourceAdsReviewed':len(ads),'exactVideoHashes':True,'exactCopyFields':True}
    out=ROOT/'.audit/kalorip-review/qa.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
if __name__=='__main__':check()
