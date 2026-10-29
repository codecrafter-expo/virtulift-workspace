"""Deploy only Live Ad Data's audience disclosure and hosted report; preserve production."""
from pathlib import Path
import argparse,base64,hashlib,importlib.util,json,subprocess,sys,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
d=module('audience_deploy_base',ROOT/'scripts/deploy-research.py')
d.AUDIT=ROOT/'.audit/audience-deployment';d.STAGE=d.AUDIT/'site'
d.CHANGED={'live.js','vercel.json'}

def prepare():
    before=d.live();files=d.flatten(d.parsed(d.cli(['api',f"/v6/deployments/{before['id']}/files",'--raw'])))
    d.save(d.AUDIT/'production-before.json',before);d.save(d.AUDIT/'production-file-hashes.json',files)
    own={p.relative_to(ROOT).as_posix() for p in (ROOT/'audiences').rglob('*') if p.is_file() and p.name!='.gitignore'}
    assert len(own)>100,'Hosted report was not built'
    baseline=subprocess.check_output(['git','show','HEAD:leggings-ad-library/live.js'],cwd=ROOT)
    # Git stores LF while this checkout can use CRLF. Compare normalized source.
    with urllib.request.urlopen(d.HOST+'/live.js',timeout=40) as r:remote=r.read()
    assert remote.replace(b'\r\n',b'\n')==baseline.replace(b'\r\n',b'\n') or remote.replace(b'\r\n',b'\n')==(ROOT/'live.js').read_bytes().replace(b'\r\n',b'\n'),'Live metrics code changed; reconcile before deploying'
    assert hashlib.sha1(remote).hexdigest()==files['live.js'],'Production changed during preparation'
    d.STAGE.mkdir(parents=True,exist_ok=True);allowed=set(files)|own|{'.vercel/project.json'}
    for p in d.STAGE.rglob('*'):
        if p.is_file() and p.relative_to(d.STAGE).as_posix() not in allowed:
            assert p.resolve().is_relative_to(d.STAGE.resolve());p.unlink()
    restored=[]
    for name,expected in files.items():
        if name.startswith('audiences/'):continue
        target=(d.STAGE/name).resolve();assert target.is_relative_to(d.STAGE.resolve())
        candidates=[target,ROOT/name,ROOT/'.kalorip-build/site'/name,ROOT/'.research-build/site'/name]
        source=next((p for p in candidates if p.is_file() and d.digest(p)==expected),None)
        if source:
            if source!=target:d.copy(source,target)
        else:
            response=d.parsed(d.cli(['api',f"/v8/deployments/{before['id']}/files/{expected}",'--raw']))
            raw=base64.b64decode(response['data'],validate=True);assert hashlib.sha1(raw).hexdigest()==expected
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():target.unlink()
            target.write_bytes(raw);restored.append(name)
    for name in own|{'live.js','.vercel/project.json'}:d.copy(ROOT/name,d.STAGE/name)
    config=d.load(d.STAGE/'vercel.json');headers=config.setdefault('headers',[])
    for path,values in [('/audiences/:path*',[{'key':'X-Robots-Tag','value':'noindex, nofollow, noarchive'}]),('/live.js',[{'key':'Cache-Control','value':'no-cache, must-revalidate'}]),('/audiences/index.html',[{'key':'Cache-Control','value':'no-cache, must-revalidate'}])]:
        if not any(h['source']==path for h in headers):headers.append({'source':path,'headers':values})
    d.save(d.STAGE/'vercel.json',config)
    expected=d.inventory(d.STAGE)
    assert not [n for n,h in files.items() if n not in d.CHANGED and not n.startswith('audiences/') and expected.get(n)!=h]
    d.save(d.AUDIT/'prepared.json',{'baseline':before,'fingerprint':d.fingerprint(expected),'files':expected,'restoredProductionFiles':restored})
    print(json.dumps({'status':'prepared','files':len(expected),'baseline':before,'restored':restored}),flush=True)

def verify():
    actual=d.live();current=d.flatten(d.parsed(d.cli(['api',f"/v6/deployments/{actual['id']}/files",'--raw'])))
    prepared=d.load(d.AUDIT/'prepared.json');before=d.load(d.AUDIT/'production-file-hashes.json')
    mismatches=[n for n,h in prepared['files'].items() if current.get(n)!=h]
    unrelated=[n for n,h in before.items() if n not in d.CHANGED and not n.startswith('audiences/') and current.get(n)!=h]
    assert not mismatches and not unrelated and set(current)==set(prepared['files'])
    from concurrent.futures import ThreadPoolExecutor
    videos=d.load(ROOT/'audiences/video-inventory.json')
    def head(v):
        with urllib.request.urlopen(urllib.request.Request(d.HOST+v['path'],method='HEAD'),timeout=60) as r:
            assert r.status==200 and int(r.headers['Content-Length'])==v['bytes'] and 'video/mp4' in r.headers.get('Content-Type','')
        return v['rank']
    with ThreadPoolExecutor(max_workers=4) as pool:checked=list(pool.map(head,videos))
    for path in ['live.js','audiences/index.html','audiences/ranked-audiences.csv','audiences/video-audience-mapping.csv','audiences/original-video-sources.csv','audiences/original-video-sources.json','audiences/META-UPLOAD-HANDOFF.md']:
        with urllib.request.urlopen(d.HOST+'/'+path,timeout=60) as r:assert hashlib.sha1(r.read()).hexdigest()==prepared['files'][path],path
    report={'status':'PASS','deployment':actual,'verifiedFiles':len(current),'unrelatedChanges':unrelated,'publicVideos':checked,'report':d.HOST+'/#/livedata'}
    d.save(d.AUDIT/'deployment-verification.json',report);print(json.dumps(report))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','preview','promote','resume','verify']);a=p.parse_args();d.AUDIT.mkdir(parents=True,exist_ok=True)
    sync=module('audience_lock',ROOT/'scripts/auto-sync-foreplay.py')
    for attempt in range(61):
        guard=sync.lock()
        try:guard.__enter__();break
        except PermissionError:
            if attempt==60:raise
            if attempt==0:print('Waiting for the existing site deployment lock...',flush=True)
            time.sleep(10)
    try:({'prepare':prepare,'verify':verify}.get(a.command) or getattr(d,a.command))()
    finally:guard.__exit__(None,None,None)
