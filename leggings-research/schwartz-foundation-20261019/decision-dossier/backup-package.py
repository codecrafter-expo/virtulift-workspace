"""Copy research text and manifests into the existing private-repo backup.

Does not copy media, book PDF, whole session transcripts or credentials.
Does not stage, commit or push; inspect Git scope separately.
"""
from pathlib import Path
import json, re, shutil, hashlib
D=Path(__file__).resolve().parent;B=D.parent
TARGET=Path('C:/Users/keita/OneDrive/Desktop/leggings-research/schwartz-foundation-20261019')
ALLOW={'.md','.json','.jsonl','.csv','.txt','.html','.py','.js','.mjs'}
deny_name=re.compile(r'(^\.env(?:\.|$)|\.(?:pem|key)$|token.*\.json$|^credentials.*\.json$)',re.I)
secret_patterns=[re.compile(x) for x in [r'AKIA[A-Z0-9]{16}',r'gh[pousr]_[A-Za-z0-9]{30,}',r'sk_live_[A-Za-z0-9]{20,}',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----']]
jobs=[];issues=[]
for p in sorted(B.rglob('*')):
    if not p.is_file() or p.suffix.lower() not in ALLOW or p.name=='backup-manifest.json':continue
    rel=p.relative_to(B)
    if '__pycache__' in rel.parts:continue
    if deny_name.search(p.name):issues.append({'file':str(rel),'reason':'secret filename pattern'});continue
    data=p.read_bytes();text=data.decode('utf-8-sig')
    if any(pat.search(text) for pat in secret_patterns):issues.append({'file':str(rel),'reason':'potential secret content pattern'});continue
    if len(data)>95_000_000:issues.append({'file':str(rel),'reason':'large Git object'});continue
    jobs.append((p,TARGET/rel,data))
for name in ['breakthrough-advertising-reading-notes.md','breakthrough-advertising-reading-coverage.json','tummy-control-leggings-part-1-research-plan.md']:
    p=B.parent/name
    jobs.append((p,TARGET/'book-foundation'/name,p.read_bytes()))
if issues:
    print(json.dumps({'status':'BLOCKED','issues':issues}));raise SystemExit(1)
manifest=[];changed=0
for src,dst,data in jobs:
    if not dst.is_file() or dst.read_bytes()!=data:
        dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data);changed+=1
    manifest.append({'file':str(dst.relative_to(TARGET)).replace('\\','/'),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
report={'status':'COPIED','target':str(TARGET),'files':len(manifest),'changedFiles':changed,'totalBytes':sum(x['bytes'] for x in manifest),'secretScan':'passed filename and common credential-content patterns before staging','mediaBackup':'excluded under repository rules; original media remains in working visualization folder','items':manifest}
(D/'backup-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copy2(D/'backup-manifest.json',TARGET/'decision-dossier/backup-manifest.json')
print(json.dumps({k:v for k,v in report.items() if k!='items'}))
