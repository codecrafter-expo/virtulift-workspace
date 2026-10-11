"""One-time local import; optional rerun against the original research directory."""
import collections, hashlib, json, pathlib, shutil, sys
import library
source=pathlib.Path(sys.argv[1]).resolve()
root=library.ROOT
aliases={'halara leggings':'Halara','halara':'Halara','yeoreo-us':'Yeoreo','yeoreo-de':'Yeoreo','p a c t':'PACT',"women's health insider":'Cellumove','cellumove-':'Cellumove'}
library.write(root/'brand-aliases.json',aliases)
files=sorted((source/'features-benefits-test').glob('foreplay-*.json'))+sorted((source/'benefits-notes/raw').glob('*.json'))
manifest=[]
for path in files:
    if path.name.endswith('-media.json'):continue
    data=library.read(path,{})
    if not isinstance(data,dict) or not isinstance(data.get('data'),list):continue
    relative=path.relative_to(source)
    dest=root/'raw/imported'/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
    provenance=dest.relative_to(root).as_posix()
    library.merge(data,provenance)
    manifest.append({'source_relative_path':relative.as_posix(),'packaged_path':provenance,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'records':len(data['data']),'metadata':data.get('metadata'), 'request_parameters_note':'Only parameters present in response metadata are verified; filename is a provenance label, not an exact query reconstruction.'})
rows=library.read(root/'library.json',{})
mediafiles=[]
for folder in [source/'features-benefits-test/reference-images',source/'benefits-notes/reference-images',source/'ad-library/images']:
    if folder.exists():mediafiles.extend(folder.iterdir())
by_id=collections.defaultdict(list)
for path in mediafiles:
    if path.is_file() and path.stem in rows:by_id[path.stem].append(path)
for key,paths in by_id.items():
    candidates=[]
    for path in paths:
        content=path.read_bytes()
        if content.startswith(b'\x89PNG'):ext='.png'
        elif content.startswith(b'\xff\xd8'):ext='.jpg'
        elif content[:4]==b'RIFF' and content[8:12]==b'WEBP':ext='.webp'
        elif content[:3]==b'GIF':ext='.gif'
        else:continue
        digest=hashlib.sha256(content).hexdigest();dest=root/'media'/f'{digest}{ext}'
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():dest.write_bytes(content)
        candidate={'path':dest.relative_to(root).as_posix(),'sha256':digest,'source_relative_path':path.relative_to(source).as_posix()}
        if candidate not in candidates:candidates.append(candidate)
    if candidates:
        rows[key]['local_image']=candidates[0]['path'];rows[key]['media_sha256']=candidates[0]['sha256'];rows[key]['media_provenance']=candidates
library.write(root/'library.json',rows);library.write(root/'import-manifest.json',manifest)
refs=root/'references';refs.mkdir(exist_ok=True)
for name in ['FORMAT_GUIDE.md','FORMAT_GUIDE.html','catalog.json','transcript.txt','transcript.json']:
    shutil.copy2(source/'creative-formats'/name,refs/name)
shutil.copytree(source/'creative-formats/frames',refs/'frames',dirs_exist_ok=True)
checkpoint=source/'product-hero-social-proof'
if checkpoint.exists():shutil.copytree(checkpoint,root/'checkpoint',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
targets=['FIERCEPULSE','Ionix Labs','Fanka','LSKD','BARA Sportswear','Ryderwear','Sweaty Betty','Halara','Yeoreo','Waterlust','Mooslover','Jennah Organics','GearBunch','DHVANI','BLANQI','STRONGER','FIGS','Zasuwa','Fabletics','Contur','Little & Lively','NoMiNoU Designs','We are Pomme','PACT','OYSHO','Berlook','Muscle Nation','Cellumove','Forme','ICANIWILL']
roster=[]
for i,brand in enumerate(targets,1):
    matching=[r for r in rows.values() if r['brand'].casefold()==brand.casefold()]
    roster.append({'number':i,'brand':brand,'assigned_agent':['A','B','C'][(i-1)//10],'cached_records':len(matching),'source_brand_ids':sorted({r['source']['brand_id'] for r in matching if r['source'].get('brand_id')}),'status':'research target; leggings eligibility and winning evidence need visual verification','alias_note':'Check actual product on every affiliate ad' if brand=='Cellumove' else None})
library.write(root/'brand-roster.json',roster)
groups=collections.defaultdict(list)
for r in rows.values():
    if r.get('media_sha256'):groups[r['media_sha256']].append(r['id'])
library.write(root/'duplicate-groups.json',{k:v for k,v in groups.items() if len(v)>1})
library.log({'action':'offline-import','raw_responses':len(manifest),'records':len(rows),'with_images':sum(bool(r.get('local_image')) for r in rows.values()),'api_calls':0,'note':'Historical calls are represented by imported response metadata, not reconstructed credit usage.'})
library.gallery()
report={'packaged_at':library.now(),'unique_ad_ids':len(rows),'raw_response_files':len(manifest),'ads_with_local_image':sum(bool(r.get('local_image')) for r in rows.values()),'unique_media_files':len(list((root/'media').iterdir())),'ads_without_local_primary_image':sum(not r.get('local_image') for r in rows.values()),'exact_duplicate_media_groups':sum(len(v)>1 for v in groups.values()),'roster_target_brands':len(roster),'cached_advertiser_pages':len({r['advertiser'] for r in rows.values()}),'scope_note':'Raw cache includes unrelated and unreviewed results. These counts are not leggings qualification or winning-ad counts. Checkpoint is partial, not a completed 15+15 result.','secrets_included':False}
library.write(root/'PACKAGING_REPORT.json',report)
print(json.dumps(report,indent=2));assert library.validate()
