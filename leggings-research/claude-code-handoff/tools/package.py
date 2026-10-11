"""Create and verify a self-contained ZIP. Never packages credentials or bytecode."""
import hashlib, html, json, pathlib, re, sys, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
archive=ROOT.with_suffix('.zip')
files=[p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith('.pyc')]
for p in files:
    n=p.name.lower()
    if n=='.env' or n.endswith(('.pem','.key')) or (n.startswith('credentials') and n.endswith('.json')) or ('token' in n and n.endswith('.json')):raise SystemExit('Forbidden credential filename detected')
    if p.suffix in {'.json','.jsonl','.py','.md','.html'}:
        data=p.read_text(encoding='utf-8')
        if re.search(r'(?:sk-proj-|ghp_|github_pat_)[A-Za-z0-9_-]{16,}',data):raise SystemExit('Potential secret found; inspect privately')
        # Check the specific locally saved source credential without echoing it or including its location in the ZIP.
        if len(sys.argv)>1:
            for line in pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
                if '=' in line and not line.lstrip().startswith('#'):
                    value=line.split('=',1)[1].strip().strip('\"\'')
                    if len(value)>20 and value in data:raise SystemExit('Source credential leaked; inspect privately')
broken=[]
for p in ROOT.rglob('*.html'):
    for link in re.findall(r'(?:src|href)=[\"\']([^\"\']+)',p.read_text(encoding='utf-8')):
        link=html.unescape(link).split('#')[0].split('?')[0]
        if not link or re.match(r'^[a-z]+:',link):continue
        if not (p.parent/link).exists():broken.append(str(p.relative_to(ROOT))+': '+link)
if broken:raise SystemExit('Broken local HTML links: '+json.dumps(broken))
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,ROOT.name+'/'+p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name in z.namelist():
        assert not name.startswith('/') and '..' not in pathlib.PurePosixPath(name).parts
        if name.endswith('.json'):json.loads(z.read(name))
print(json.dumps({'zip':str(archive),'bytes':archive.stat().st_size,'megabytes':round(archive.stat().st_size/1024/1024,1),'files':len(files),'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'secret_scan':'passed','zip_crc':'passed','html_relative_links':'passed','json_parse':'passed'},indent=2))
