"""Portable, standard-library-only cache-first research library. Python 3.10+."""
import argparse, contextlib, datetime, hashlib, html, json, os, pathlib, re, shutil, time, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[1]
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(path, default):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else default
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8'); temp.replace(path)
def log(value):
    with (ROOT/'search-log.jsonl').open('a', encoding='utf-8') as f: f.write(json.dumps({'at':now(), **value},ensure_ascii=False)+'\n')
@contextlib.contextmanager
def lock():
    p=ROOT/'.coordinator.lock'
    try: fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError: raise SystemExit('Another coordinator is writing. Retry later; remove lock only after confirming no writer remains.')
    os.close(fd)
    try: yield
    finally: p.unlink(missing_ok=True)
def alias(name):
    aliases=read(ROOT/'brand-aliases.json',{})
    return aliases.get(name.casefold().strip(), name.strip())
def merge(response, provenance):
    ads=read(ROOT/'library.json',{})
    meta=response.get('metadata',{})
    observed=meta.get('processed_at')
    for source in response.get('data',[]):
        if not isinstance(source,dict) or not source.get('id'): continue
        key=str(source['id']); previous=ads.get(key,{})
        refs=previous.get('source_files',[])
        if provenance not in refs: refs.append(provenance)
        # Raw snapshots remain authoritative; preserve disagreements instead of silently losing history.
        snapshots=previous.get('observations',[])
        snapshot={'processed_at':observed,'running_duration':source.get('running_duration'),'live':source.get('live'),'started_running':source.get('started_running'),'source_file':provenance}
        if snapshot not in snapshots: snapshots.append(snapshot)
        ads[key]={**previous,'id':key,'advertiser':source.get('name'),'brand':alias(source.get('name') or 'Unknown'),
          'source':source,'primary_text_raw':source.get('description'),'primary_text_display':html.unescape(source.get('description') or ''),
          'headline_raw':source.get('headline'),'link_description':None,'link_description_status':'not available in observed API schema',
          'source_files':refs,'observations':snapshots,'classification':previous.get('classification',{'status':'unreviewed','primary_format':None,'secondary_tags':[]}),
          'leggings_relevance':previous.get('leggings_relevance','unreviewed'),'profitability':'unknown; no conversion or spend data'}
    write(ROOT/'library.json',ads)
    return len(ads)
def query(args):
    rows=list(read(ROOT/'library.json',{}).values())
    if args.text: rows=[r for r in rows if args.text.casefold() in json.dumps([r['id'],r['advertiser'],r['brand'],r.get('primary_text_raw'),r.get('headline_raw')],ensure_ascii=False).casefold()]
    if args.min_days: rows=[r for r in rows if (r['source'].get('running_duration',{}).get('days',0) or 0)>=args.min_days]
    if args.saved_only: rows=[r for r in rows if r.get('local_image') and (ROOT/r['local_image']).exists()]
    if args.brand: rows=[r for r in rows if r['brand'].casefold()==args.brand.casefold()]
    if args.format: rows=[r for r in rows if r.get('classification',{}).get('primary_format')==args.format]
    rows.sort(key=lambda r:r['source'].get('running_duration',{}).get('days',0) or 0,reverse=True)
    print(json.dumps({'count':len(rows),'ads':[{'id':r['id'],'brand':r['brand'],'days':r['source'].get('running_duration'),'image':r.get('local_image'),'headline':r.get('headline_raw'),'classification':r['classification']} for r in rows[:args.limit]]},ensure_ascii=False,indent=2))
    log({'action':'local-search','text':args.text,'brand':args.brand,'format':args.format,'matches':len(rows),'api_calls':0})
def fetch(args):
    params=json.loads(args.params)
    if not isinstance(params,dict): raise SystemExit('params must be an object')
    endpoint={'discovery':'/api/discovery/ads','brand':'/api/brand/getAdsByBrandId'}[args.endpoint]
    signature=hashlib.sha256(json.dumps([endpoint,params],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    cached=ROOT/'raw/api'/f'{signature}.json'
    with lock():
        if cached.exists() and not args.refresh:
            total=merge(read(cached,{}),cached.relative_to(ROOT).as_posix()); print('Cache hit; no API call. Library:',total); return
        if not args.gap: raise SystemExit('Supply --gap describing the local coverage gap before any API call.')
        key=os.environ.get('FOREPLAY_API_KEY')
        if not key: raise SystemExit('Set FOREPLAY_API_KEY in the environment; never paste it into files or commands.')
        if cached.exists():
            archive=cached.with_name(cached.stem+'-'+str(time.time_ns())+'.json'); shutil.copy2(cached,archive)
        request=urllib.request.Request('https://public.api.foreplay.co'+endpoint+'?'+urllib.parse.urlencode(params,doseq=True),headers={'Authorization':key})
        log({'action':'api-request','endpoint':endpoint,'params':params,'signature':signature,'gap':args.gap})
        # Do not automatically retry billable discovery calls after an unknown outcome.
        try:
            with urllib.request.urlopen(request,timeout=90) as response:
                data=json.load(response); remaining=response.headers.get('X-Credits-Remaining')
            write(cached,data); total=merge(data,cached.relative_to(ROOT).as_posix())
            log({'action':'api-result','signature':signature,'cached_file':cached.relative_to(ROOT).as_posix(),'credits_remaining':remaining,'library_count':total})
            print(json.dumps({'cached':str(cached),'library_count':total,'credits_remaining':remaining,'metadata':data.get('metadata')},ensure_ascii=False))
        except Exception as e:
            log({'action':'api-failed','signature':signature,'error_type':type(e).__name__}); raise
def download(args):
    with lock():
        rows=read(ROOT/'library.json',{}); failures=[]; saved=0
        wanted=set(args.ids.split(',')) if args.ids else set(rows)
        for key in wanted:
            if key not in rows: failures.append({'id':key,'reason':'unknown ID'}); continue
            r=rows[key]
            if r.get('local_image') and (ROOT/r['local_image']).exists(): continue
            url=r['source'].get('image')
            if not url: failures.append({'id':key,'reason':'no image URL; inspect carousel/video separately'});continue
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(url,timeout=60) as response:
                        content=response.read(); kind=response.headers.get('Content-Type','').split(';')[0]
                    if not kind.startswith('image/'): raise ValueError('Response is not an image')
                    digest=hashlib.sha256(content).hexdigest(); ext={'image/png':'.png','image/jpeg':'.jpg','image/webp':'.webp','image/gif':'.gif'}.get(kind,'.img')
                    dest=ROOT/'media'/f'{digest}{ext}';dest.parent.mkdir(exist_ok=True)
                    if not dest.exists(): dest.write_bytes(content)
                    r['local_image']=dest.relative_to(ROOT).as_posix();r['media_sha256']=digest;saved+=1;break
                except Exception as e:
                    if attempt==2: failures.append({'id':key,'reason':type(e).__name__})
                    else: time.sleep(1+attempt)
        write(ROOT/'library.json',rows);write(ROOT/'download-failures.json',failures)
        print(json.dumps({'saved':saved,'failures':len(failures)}))
def gallery():
    rows=read(ROOT/'library.json',{}); cards=[]
    for r in rows.values():
        s=r['source'];e=html.escape;image=r.get('local_image');days=s.get('running_duration',{}).get('days')
        search=json.dumps([r['brand'],r['advertiser'],r.get('headline_raw'),r.get('primary_text_raw'),r.get('classification')],ensure_ascii=False).lower()
        cards.append('<article data-search="'+e(search,quote=True)+'"><h2>'+e(r['brand'])+'</h2><p>'+e(str(days))+' recorded days · '+e(r['id'])+'</p>'+(('<a href="'+e(image)+'"><img loading="lazy" src="'+e(image)+'"></a>') if image else '<p>Media not downloaded</p>')+'<p><a href="'+e(s.get('foreplay_url') or '#',quote=True)+'">Source ad</a></p><details><summary>Original copy and evidence</summary><h3>Primary text</h3><pre>'+e(r.get('primary_text_raw') or '[not available]')+'</pre><h3>Headline</h3><pre>'+e(r.get('headline_raw') or '[not available]')+'</pre><p>Separate link description: not available</p><p>Classification: '+e(json.dumps(r['classification'],ensure_ascii=False))+'</p><p>Profitability unknown. Dates, status and provenance: library.json and raw snapshots.</p></details></article>')
    page='<!doctype html><meta charset="utf-8"><title>Saved leggings ad research</title><style>body{font:16px system-ui;background:#f5f6f8;margin:24px}input{padding:12px;width:80%;position:sticky;top:10px}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px}article{background:white;padding:16px;border-radius:10px}img{width:100%;height:340px;object-fit:contain}pre{white-space:pre-wrap;font:inherit}h2{font-size:20px}</style><h1>Saved ad library</h1><p>Research cache, not an approved shortlist. Includes irrelevant search results and unreviewed ads. Longevity is a proxy, not proof of sales. Search brand, copy, ID via library CLI, or classification here.</p><input placeholder="Filter brand, copy or classification" oninput="document.querySelectorAll(\'article\').forEach(x=>x.hidden=!x.dataset.search.includes(this.value.toLowerCase()))"><main>'+''.join(cards)+'</main>'
    (ROOT/'GALLERY.html').write_text(page,encoding='utf-8'); print('Built GALLERY.html:',len(rows),'records')
def validate():
    rows=read(ROOT/'library.json',{});missing=[];bad_hashes=[];checked={}
    for r in rows.values():
        for p in r.get('source_files',[])+([r['local_image']] if r.get('local_image') else []):
            if not (ROOT/p).is_file():missing.append(p)
        if r.get('local_image') and (ROOT/r['local_image']).is_file():
            p=r['local_image']
            if p not in checked:checked[p]=hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
            if checked[p]!=r.get('media_sha256'):bad_hashes.append(r['id'])
    print(json.dumps({'records':len(rows),'with_images':sum(bool(r.get('local_image')) for r in rows.values()),'missing_references':missing,'bad_media_hashes':bad_hashes},indent=2));return not missing and not bad_hashes
def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('search');q.add_argument('--text');q.add_argument('--brand');q.add_argument('--format');q.add_argument('--limit',type=int,default=30);q.add_argument('--min-days',type=int,default=0);q.add_argument('--saved-only',action='store_true')
    f=sub.add_parser('fetch');f.add_argument('endpoint',choices=['discovery','brand']);f.add_argument('--params',required=True);f.add_argument('--gap');f.add_argument('--refresh',action='store_true')
    d=sub.add_parser('download');d.add_argument('--ids')
    sub.add_parser('gallery');sub.add_parser('validate')
    a=p.parse_args()
    if a.command=='search':query(a)
    elif a.command=='fetch':fetch(a)
    elif a.command=='download':download(a)
    elif a.command=='gallery':gallery()
    elif not validate():raise SystemExit(1)
if __name__=='__main__':main()
