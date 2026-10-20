"""Prepare a preserved production snapshot, deploy a preview, then promote it.

Explicit commands: prepare, preview, promote, verify. No scheduler is created.
Production promotion is an external publish action; run only within user scope.
"""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import argparse,base64,hashlib,importlib.util,json,os,re,shutil,subprocess,sys,urllib.request
from urllib.parse import quote
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT/'.audit/research-mirror';STAGE=ROOT/'.research-build/site'
NODE=Path('C:/Program Files/nodejs/node.exe')
VERCEL=Path('C:/Users/keita/AppData/Roaming/npm/node_modules/vercel/dist/vc.js')
HOST='https://leggings-ad-library.vercel.app'
CHANGED={'app.js','index.html','vercel.json','.vercelignore','research.js','research.css'}
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def digest(p):return hashlib.sha1(p.read_bytes()).hexdigest()
def inventory(root):
    paths=[p for p in root.rglob('*') if p.is_file() and '.vercel' not in p.relative_to(root).parts]
    with ThreadPoolExecutor(max_workers=8) as pool:
        hashes=pool.map(digest,paths)
        return {p.relative_to(root).as_posix():value for p,value in zip(paths,hashes)}
def fingerprint(files):return hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
def cli(args,cwd=ROOT):
    r=subprocess.run([str(NODE),str(VERCEL),*args],cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=1200)
    if r.returncode:raise RuntimeError(r.stderr[-3000:] or r.stdout[-3000:])
    return r.stdout+'\n'+r.stderr
def parsed(s):
    for m in re.finditer(r'[\[{]',s):
        try:return json.JSONDecoder().raw_decode(s[m.start():])[0]
        except json.JSONDecodeError:pass
    raise RuntimeError('No JSON in CLI response')
def live():
    s=cli(['inspect',HOST]);m=re.search(r'\bid\s+(dpl_[\w]+)',s);u=re.search(r'\burl\s+(https://\S+)',s)
    if not m or not u or not re.search(r'\bstatus\s+.*Ready',s):raise RuntimeError('Production deployment could not be verified.')
    return {'id':m[1],'url':u[1]}
def flatten(nodes,prefix=''):
    result={}
    for n in nodes:
        path=prefix+n['name']
        if n['type']=='directory':result.update(flatten(n.get('children',[]),path+'/'))
        else:result[path.removeprefix('src/')]=n['uid']
    return result
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.is_file() and src.read_bytes()==dst.read_bytes():return
    # Immutable image/media source files can share storage with this snapshot.
    # Text is copied so shell integration never mutates the original checkout.
    if dst.exists():dst.unlink()
    if src.suffix.lower() in {'.jpg','.jpeg','.png','.webp','.gif','.mp4','.woff2'}:
        try:os.link(src,dst);return
        except OSError:pass
    shutil.copy2(src,dst)
def prepare():
    subprocess.run([sys.executable,str(ROOT/'scripts/check-research.py')],cwd=ROOT,check=True)
    qa=load(AUDIT/'qa.json')
    if qa.get('status')!='pass':raise RuntimeError('Research checks must pass before preparation.')
    preflight=module('research_preflight',ROOT/'scripts/preflight-deploy.py')
    problems=preflight.check()
    if problems:raise RuntimeError('; '.join(problems))
    before=live();files=flatten(parsed(cli(['api',f"/v6/deployments/{before['id']}/files",'--raw'])))
    save(AUDIT/'production-before.json',before);save(AUDIT/'production-file-hashes.json',files)
    if not STAGE.resolve().is_relative_to(ROOT/'.research-build'):raise RuntimeError('Stage path escaped build root.')
    STAGE.mkdir(parents=True,exist_ok=True)
    own={'research.js','research.css','data/research-import.json','.vercelignore','.vercel/project.json'}
    own.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'research').rglob('*') if p.is_file())
    allowed={name for name in files if not name.startswith('research/')} | own
    # Prune only stale files inside the verified generated staging directory.
    for p in STAGE.rglob('*'):
        if p.is_file() and p.relative_to(STAGE).as_posix() not in allowed:
            if not p.resolve().is_relative_to(STAGE.resolve()):raise RuntimeError('Unsafe stale stage path.')
            p.unlink()
    restored=[]
    for name,expected in files.items():
        if name.startswith('research/') or name in own:continue
        destination=(STAGE/name).resolve()
        if not destination.is_relative_to(STAGE):raise RuntimeError('Unexpected remote path.')
        source=ROOT/name
        if source.is_file() and digest(source)==expected:copy(source,destination)
        else:
            response=parsed(cli(['api',f"/v8/deployments/{before['id']}/files/{expected}",'--raw']))
            data=base64.b64decode(response['data'],validate=True)
            if hashlib.sha1(data).hexdigest()!=expected:raise RuntimeError('Production response hash differs: '+name)
            destination.parent.mkdir(parents=True,exist_ok=True)
            if destination.exists():destination.unlink()
            destination.write_bytes(data);restored.append(name)
    # Carry only this task's new surfaces into the preserved snapshot.
    for name in ['research.js','research.css','data/research-import.json','.vercelignore','.vercel/project.json']:
        copy(ROOT/name,STAGE/name)
    for p in sorted((ROOT/'research').rglob('*')):
        if p.is_file():copy(p,STAGE/p.relative_to(ROOT))
    module('research_integration',ROOT/'scripts/integrate-research.py').integrate(STAGE)
    preflight.ROOT=STAGE
    if preflight.check():raise RuntimeError('Prepared snapshot failed deploy preflight.')
    expected=inventory(STAGE)
    save(AUDIT/'prepared.json',{'baseline':before,'fingerprint':fingerprint(expected),'restoredUnpublishedLocalDifferences':restored,'files':expected,'preparedAt':datetime.now(timezone.utc).isoformat()})
    print(json.dumps({'status':'prepared','files':len(expected),'baseline':before,'preservedProductionVersions':restored}))
def check_baseline(validate_stage=True):
    prepared=load(AUDIT/'prepared.json');now=live()
    if now['id']!=prepared['baseline']['id']:raise RuntimeError('Production changed during this build; prepare again before deploying.')
    if validate_stage and inventory(STAGE)!=prepared['files']:raise RuntimeError('Prepared snapshot files changed; prepare again.')
    return prepared
def preview():
    prepared=check_baseline();result=parsed(cli(['deploy','--yes','--format=json'],STAGE))
    d=result.get('deployment',result)
    if not (d.get('url') or d.get('deploymentUrl')):raise RuntimeError('Deployment response has no URL.')
    save(AUDIT/'preview-deployment.json',{'result':result,'preparedFingerprint':prepared['fingerprint'],'baselineId':prepared['baseline']['id']})
    print(json.dumps({'status':'preview deployed','id':d.get('id'),'url':d.get('url') or d.get('deploymentUrl')}))
def connect_production(new_id,prepared):
    details=parsed(cli(['api',f'/v13/deployments/{new_id}','--raw']))
    if details.get('readyState')!='READY' or details.get('projectId')!=load(ROOT/'.vercel/project.json')['projectId']:
        raise RuntimeError('Production build is not ready in the expected project.')
    remote=flatten(parsed(cli(['api',f'/v6/deployments/{new_id}/files','--raw'])))
    if remote!=prepared['files']:raise RuntimeError('Production build differs from the verified preview.')
    now=live()
    if now['id'] not in {prepared['baseline']['id'],new_id}:raise RuntimeError('Requested site changed during promotion; do not replace it.')
    # This project's user-facing alias is separate from Vercel's default alias.
    if now['id']!=new_id:print(cli(['alias','set',details['url'],HOST.removeprefix('https://')],STAGE))
    save(AUDIT/'promoted.json',{'url':HOST,'productionDeploymentId':new_id,'deploymentUrl':details['url'],'promotedAt':datetime.now(timezone.utc).isoformat()})
def promote():
    # Promotion operates on an immutable hosted preview; verify that exact remote
    # inventory below instead of re-reading the local multi-gigabyte media tree.
    prepared=check_baseline(validate_stage=False);receipt=load(AUDIT/'preview-deployment.json')
    if receipt.get('preparedFingerprint')!=prepared['fingerprint'] or receipt.get('baselineId')!=prepared['baseline']['id']:raise RuntimeError('Preview belongs to a different prepared snapshot.')
    result=receipt['result'];d=result.get('deployment',result)
    url=d.get('url') or d.get('deploymentUrl');url=url if url.startswith('https://') else 'https://'+url
    details=parsed(cli(['api',f'/v13/deployments/{url.removeprefix("https://")}','--raw']))
    project=load(ROOT/'.vercel/project.json')['projectId']
    if details.get('readyState')!='READY' or details.get('projectId')!=project:raise RuntimeError('Preview is not ready in the expected project.')
    remote=flatten(parsed(cli(['api',f"/v6/deployments/{details['id']}/files",'--raw'])))
    if remote!=prepared['files']:raise RuntimeError('Preview files differ from the prepared snapshot.')
    output=cli(['promote',url,'--yes'],STAGE)
    match=re.search(r'https://vercel\.com/[^/\s]+/[^/\s]+/([A-Za-z0-9]+)',output)
    new_id='dpl_'+match[1] if match else None
    save(AUDIT/'promoted.json',{'url':url,'productionDeploymentId':new_id,'promotedAt':datetime.now(timezone.utc).isoformat()})
    print(json.dumps({'status':'promotion requested','previewUrl':url,'productionDeploymentId':new_id}),flush=True)
    if new_id:
        print(cli(['inspect',new_id,'--wait','--timeout','60s'],STAGE))
        connect_production(new_id,prepared)
    else:raise RuntimeError('Could not identify the production build; inspect promotion before retrying.')
def verify():
    actual=live();current=flatten(parsed(cli(['api',f"/v6/deployments/{actual['id']}/files",'--raw'])));prepared=load(AUDIT/'prepared.json');baseline=load(AUDIT/'production-file-hashes.json')
    missing=[name for name in prepared['files'] if current.get(name)!=prepared['files'][name]]
    unexpected=sorted(set(current)-set(prepared['files']))
    unrelated=[name for name,uid in baseline.items() if name not in CHANGED and not name.startswith(('research/','data/research-import.json')) and current.get(name)!=uid]
    report={'status':'PASS' if not missing and not unrelated and not unexpected else 'FAIL','deployment':actual,'expectedFiles':len(prepared['files']),'actualFiles':len(current),'fileMismatches':missing,'unexpectedFiles':unexpected,'unrelatedProductionChanges':unrelated}
    save(AUDIT/'deployment-verification.json',report)
    print(json.dumps({**{k:v for k,v in report.items() if not isinstance(v,list)},'fileMismatches':len(missing),'unexpectedFiles':len(unexpected),'unrelatedProductionChanges':len(unrelated),'report':str(AUDIT/'deployment-verification.json')}))
    if missing or unrelated or unexpected:raise SystemExit(1)

def resume():
    """Finish alias connection after an interrupted, already-created promotion."""
    receipt=load(AUDIT/'promoted.json')
    new_id=receipt.get('productionDeploymentId')
    if not new_id:raise RuntimeError('No saved production build to resume; do not create another promotion blindly.')
    connect_production(new_id,load(AUDIT/'prepared.json'))
    print(json.dumps({'status':'saved production build connected','productionDeploymentId':new_id}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','preview','promote','resume','verify']);args=parser.parse_args();AUDIT.mkdir(parents=True,exist_ok=True)
    # Share the existing exporter lock so its recurring job cannot deploy an
    # in-between state while this explicit snapshot operation is running.
    sync=module('research_export_lock',ROOT/'scripts/auto-sync-foreplay.py')
    with sync.lock():globals()[args.command]()
