"""Publish KaloRIP through an exact preserved snapshot and verified promotion."""
from pathlib import Path
import argparse,base64,importlib.util,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
d=module('kalorip_deploy_base',ROOT/'scripts/deploy-research.py')
d.AUDIT=ROOT/'.audit/kalorip-deployment';d.STAGE=ROOT/'.kalorip-build/site'
d.CHANGED={'index.html','app.js','vercel.json','.vercelignore','kalorip.js','kalorip.css','data/kalorip.json'}
def prepare(warm=False):
    if not warm:subprocess.run([sys.executable,str(ROOT/'scripts/check-kalorip.py')],check=True)
    preflight=module('kalorip_preflight',ROOT/'scripts/preflight-deploy.py')
    assert not preflight.check(),'Source tree failed preservation preflight'
    before=d.live();files=d.flatten(d.parsed(d.cli(['api',f"/v6/deployments/{before['id']}/files",'--raw'])))
    # Ensure the reviewed source copy is the same library currently shown live.
    assert files.get('foreplay/index.html')==d.digest(ROOT/'foreplay/index.html'),'Live Foreplay changed; review latest copy before deploying'
    d.save(d.AUDIT/'production-before.json',before);d.save(d.AUDIT/'production-file-hashes.json',files)
    d.STAGE.mkdir(parents=True,exist_ok=True)
    own={'kalorip.js','kalorip.css','data/kalorip.json','.vercel/project.json'}
    own.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'kalorip').rglob('*') if p.is_file())
    allowed=set(files)|own
    for p in d.STAGE.rglob('*'):
        if p.is_file() and p.relative_to(d.STAGE).as_posix() not in allowed:
            assert p.resolve().is_relative_to(d.STAGE.resolve());p.unlink()
    restored=[]
    for index,(name,expected) in enumerate(files.items()):
        if index%2000==0:print(f'Preserving production files: {index}/{len(files)}',flush=True)
        if name in own:continue
        target=(d.STAGE/name).resolve();assert target.is_relative_to(d.STAGE.resolve())
        source=ROOT/name
        if target.is_file() and d.digest(target)==expected:continue
        elif source.is_file() and d.digest(source)==expected:d.copy(source,target)
        else:
            response=d.parsed(d.cli(['api',f"/v8/deployments/{before['id']}/files/{expected}",'--raw']))
            raw=base64.b64decode(response['data'],validate=True)
            import hashlib
            assert hashlib.sha1(raw).hexdigest()==expected,'Downloaded file hash mismatch'
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():target.unlink()
            target.write_bytes(raw);restored.append(name)
    if warm:
        print(json.dumps({'status':'production snapshot cached','files':len(files)}),flush=True);return
    for name in own:d.copy(ROOT/name,d.STAGE/name)
    module('kalorip_integrate',ROOT/'scripts/integrate-kalorip.py').integrate(d.STAGE)
    preflight.ROOT=d.STAGE;assert not preflight.check(),'Prepared snapshot failed preflight'
    expected=d.inventory(d.STAGE)
    unrelated=[n for n,h in files.items() if n not in d.CHANGED and not n.startswith('kalorip/') and expected.get(n)!=h]
    assert not unrelated,'Unrelated production change: '+str(unrelated)
    d.save(d.AUDIT/'prepared.json',{'baseline':before,'fingerprint':d.fingerprint(expected),'restoredUnpublishedLocalDifferences':restored,'files':expected})
    print(json.dumps({'status':'prepared','files':len(expected),'videos':23,'restoredProductionFiles':restored}),flush=True)
def verify():
    actual=d.live();current=d.flatten(d.parsed(d.cli(['api',f"/v6/deployments/{actual['id']}/files",'--raw'])));prepared=d.load(d.AUDIT/'prepared.json');baseline=d.load(d.AUDIT/'production-file-hashes.json')
    different=[n for n,h in prepared['files'].items() if current.get(n)!=h]
    unexpected=sorted(set(current)-set(prepared['files']))
    unrelated=[n for n,h in baseline.items() if n not in d.CHANGED and not n.startswith('kalorip/') and current.get(n)!=h]
    report={'status':'PASS' if not different and not unexpected and not unrelated else 'FAIL','deployment':actual,'expectedFiles':len(prepared['files']),'actualFiles':len(current),'fileMismatches':different,'unexpectedFiles':unexpected,'unrelatedProductionChanges':unrelated}
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    data=d.load(ROOT/'data/kalorip.json')
    def head(v):
        with urllib.request.urlopen(urllib.request.Request(d.HOST+v['video'],method='HEAD'),timeout=45) as response:
            assert response.status==200 and int(response.headers['Content-Length'])==v['bytes'],v['id']+' public video failed'
            assert 'video/mp4' in response.headers.get('Content-Type',''),v['id']+' incorrect media type'
            return v['id']
    with ThreadPoolExecutor(max_workers=4) as pool:report['publicVideosVerified']=list(pool.map(head,data['videos']))
    with urllib.request.urlopen(d.HOST+'/data/kalorip.json',timeout=45) as response:assert json.load(response)==data,'Public copy manifest differs'
    d.save(d.AUDIT/'deployment-verification.json',report);print(json.dumps(report))
    assert report['status']=='PASS'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['warm','prepare','preview','promote','resume','verify']);a=p.parse_args();d.AUDIT.mkdir(parents=True,exist_ok=True)
    sync=module('kalorip_export_lock',ROOT/'scripts/auto-sync-foreplay.py')
    with sync.lock():({'warm':lambda:prepare(True),'prepare':prepare,'verify':verify}.get(a.command) or getattr(d,a.command))()
