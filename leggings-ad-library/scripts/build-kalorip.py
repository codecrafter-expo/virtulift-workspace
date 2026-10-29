"""Build reviewed video/copy records without changing source media or copy."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT/'.audit/kalorip-review'
LIBRARY=ROOT.parent/'celeste-ad-library/data/library.json'
HEADLINES=['Buy 1, Get 1 Free','Get Your Second Pair Free','2 Pairs for $49.95 + Free Shipping','Buy One Pair. Get One Free.','Buy 1, Get 1 Free · 2 pairs $49.95 · Free shipping']
DESCRIPTIONS=['Rated 4.6/5 from 10,837 reviews','10,837 product reviews','30-day returns','4.6★ rating · 30-day returns','4.6★ · 10,837 reviews · 30-day returns']
LABELS={'hero-03':'Curve-hugging softness','01-03-V12794':'Smoothing & comfort','07-02-V0760':'Your curves called','so27-04-W0472':'A flattering fit','07-01-V2313':'Second-skin support','05-01-W0108':'Value for money','fb-15':'Everyday comfort','so27-13-U0360':'Quality & value','15-02-U0758':'Your second pair','so27-10-C0082':'Comfort & style','05-03-V16570':'Waistband & silhouette','fb-09':'Feature checklist','03-02-V3913':'Offer & opacity','01-02-U0724':'BOGO offer','hero-11':'Support without pressure','06-01-V30313':'Walks, workouts & errands','hero-12':'Waist, stretch & pockets','23-01-V15386':'Problem solved','13-02-V21192':'The little details','26-02-V30360':'Get to know the fabric','10-01-W0060':'A waistband that stays put','06-03-V27066':'Every workout','08-01-V0625':'Move with confidence','fb-06':'Active comfort','20-01-V19542':'Keep or share a pair','so27-02-C0032':'Choose your colors','so27-28-W0768':'Early Black Friday','so27-01-C0017':'Black Friday comfort','18-02-C0116':'Everyday comfort for moms','hero-04':'An outfit to love','fb-01':'All-day support','so27-30-W0480':'Fall wardrobe comfort'}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def build(assets_only=False):
    (ROOT/'kalorip').mkdir(exist_ok=True);shutil.copy2(ROOT/'scripts/retrieve-kalorip-original.py',ROOT/'kalorip/retrieve-original.py')
    inventory=load(AUDIT/'inventory.json');policy=load(ROOT/'scripts/kalorip-selections.json');lib=load(LIBRARY);ads={a['id']:a for a in lib['ads']};videos=[]
    pool=[]
    for a in lib['ads']:
        pool.append((a['adaptedCopy'],{'adId':a['id'],'location':'adaptedCopy','label':a['id']+' current copy'}))
        for i,v in enumerate(a.get('copyVariations',[])):
            pool.append((v['copy'],{'adId':a['id'],'location':f'copyVariations/{i}/copy','label':a['id']+f' variation {i+2}'}))
    def provenance(field,text):
        return next(meta for copy,meta in pool if copy[field]==text)
    for choice in policy['videos']:
        row=next(r for r in inventory if r['id']==choice['id']);source=Path(row['sourceFile']);target=ROOT/'kalorip/video'/row['filename'];poster=ROOT/'kalorip/poster'/f"{row['id']}.jpg"
        assert sha(source)==row['sha256'],'Source changed during review: '+row['id']
        target.parent.mkdir(parents=True,exist_ok=True);poster.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists() or sha(target)!=row['sha256']:shutil.copy2(source,target)
        parts=[]
        if row['bytes']>100_000_000:
            folder=ROOT/'kalorip/original-parts';folder.mkdir(parents=True,exist_ok=True)
            with source.open('rb') as stream:
                index=1
                while chunk:=stream.read(64*1024*1024):
                    part=folder/f"{row['filename']}.part{index:02}.bin";part.write_bytes(chunk)
                    parts.append({'url':'https://leggings-ad-library.vercel.app/kalorip/original-parts/'+part.name,'bytes':len(chunk),'sha256':hashlib.sha256(chunk).hexdigest()});index+=1
        if not poster.exists():subprocess.run(['ffmpeg','-v','error','-y','-ss','2','-i',str(source),'-frames:v','1','-vf','scale=480:-2','-q:v','2',str(poster)],check=True)
        if assets_only:continue
        transcript=AUDIT/(row['id']+'-transcript.json');assert transcript.exists(),'Missing speech review: '+row['id']
        variations=[]
        for i,source_id in enumerate(choice['sourceIds']):
            ad=ads[source_id];primary=ad['adaptedCopy']['primary'];hi=(i+2)%5 if choice['angle']=='Price & value' else i
            headline=HEADLINES[hi];description=DESCRIPTIONS[i]
            variations.append({'sourceAdId':source_id,'sourceTitle':ad['title'],'angle':LABELS[source_id], 'reason':choice['reasons'][i],
                'copy':{'primary':primary,'headline':headline,'description':description},
                'fieldSources':{'primary':{'adId':source_id,'location':'adaptedCopy','label':source_id+' current copy'},'headline':provenance('headline',headline),'description':provenance('description',description)}})
        review={'visual':choice['visual'],'audio':choice['audio']}
        if row['id']=='32':review['offerNote']='The supplied video says $30. Its attached copy uses the library offer: Buy 1, Get 1 Free / 2 pairs $49.95. The spoken price remains in the supplied render.'
        elif row['id'] in ['04','08','22','24','34']:review['offerNote']='The supplied video uses a single-pair sale price. The selected headlines present the library bundle offer: 2 pairs $49.95 / Buy 1, Get 1 Free.'
        elif row['id']=='09':review['offerNote']='The supplied render says over 50% off. The attached copy uses the existing library BOGO offer without adding a percentage claim.'
        videos.append({'id':row['id'],'title':choice['title'],'angle':choice['angle'],'summary':choice['visual'],'review':review,'batch':row['batch'],'batchLabel':'Top 20 renders' if row['batch'].startswith('top20') else 'Batch 2 renders','filename':row['filename'],'duration':row['duration'],'width':row['width'],'height':row['height'],'bytes':row['bytes'],'sha256':row['sha256'],'video':'/kalorip/video/'+row['filename'],'poster':'/kalorip/poster/'+row['id']+'.jpg','originalFile':{'localPath':str(source),'oneDriveRelativePath':str(source).split('\\OneDrive\\',1)[1],'downloadUrl':'https://leggings-ad-library.vercel.app/kalorip/video/'+row['filename'],'quality':'Original supplied render; no re-encoding or compression.','accessNote':'The OneDrive-relative path is a folder location, not a public sharing link. Claude needs access to this computer or the synced OneDrive folder to retrieve it.'},'variations':variations})
        if parts:
            videos[-1]['video']=None;videos[-1]['originalFile']['downloadUrl']=None
            videos[-1]['originalFile']['parts']=parts
            videos[-1]['originalFile']['retrieval']='Download all parts in listed order and concatenate their raw bytes. Verify the complete SHA-256 before uploading. These are byte segments, not separate video clips; no re-encoding is needed.'
    if not assets_only:
        save(ROOT/'data/kalorip.json',{'schemaVersion':1,'title':'KaloRIP','sourceLibrary':'/#/foreplay-static-winners','sourceLibrarySha256':sha(LIBRARY),'copyPolicy':'Exact existing primary text; existing offer headlines and credibility descriptions paired per video. No copy text rewritten.','videos':videos})
    print(json.dumps({'videos':len(inventory),'copiedBytes':sum(r['bytes'] for r in inventory),'variations':sum(len(v['variations']) for v in videos),'assetsOnly':assets_only}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets-only',action='store_true');build(p.parse_args().assets_only)
