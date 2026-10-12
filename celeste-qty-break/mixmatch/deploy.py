"""Upload only this build's files to its dedicated unpublished theme."""
import hashlib,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
# celeste-pdp-rebuild is a SEPARATE repo, so it sits beside this one on the Desktop and is
# absent from a git worktree. Try the sibling first, then the Desktop copy.
for _c in (ROOT.parents[1]/'celeste-pdp-rebuild/tools',
           Path.home()/'OneDrive/Desktop/celeste-pdp-rebuild/tools'):
    if (_c/'shopify_api.py').exists():
        sys.path.insert(0,str(_c)); break
import shopify_api as api
api.API_VERSION='2025-10'
THEME='gid://shopify/OnlineStoreTheme/146288148531'
LIVE='gid://shopify/OnlineStoreTheme/146022301747'
def read(theme,names):
    return api.gql('query($id:ID!,$names:[String!]!){theme(id:$id){id role files(first:50,filenames:$names){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}',{'id':theme,'names':names},retries=1)['theme']
files={str(p.relative_to(ROOT/'theme')).replace('\\','/'):p.read_text(encoding='utf-8') for p in (ROOT/'theme').rglob('*') if p.is_file() and not p.name.endswith('-native.js')}
originals=['templates/product.tc-pack.json','snippets/clx-pack.liquid','templates/product.tc-pack-working-copy.json','snippets/clx-pack-working-copy.liquid','layout/theme.liquid']
before=read(LIVE,originals)
assert read(THEME,list(files))['role']=='UNPUBLISHED','Refusing published theme'
result=api.gql('mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{filename message}}}',{'id':THEME,'files':[{'filename':k,'body':{'type':'TEXT','value':v}} for k,v in files.items()]},retries=1)['themeFilesUpsert']
assert not result['userErrors'],result['userErrors']
for attempt in range(5):
    after=read(THEME,list(files))
    saved={n['filename']:n['body']['content'] for n in after['files']['nodes']}
    if all(saved.get(k,'').rstrip()==v.rstrip() for k,v in files.items()):break
    time.sleep(2)
else:raise AssertionError('Read-back mismatch')
assert read(LIVE,originals)==before,'Live baseline changed during deployment'
report={'theme':THEME,'role':after['role'],'liveFilesUnchanged':True,'files':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()}}
(ROOT/'deploy-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'theme':THEME,'uploaded':len(files),'verified':True,'liveFilesUnchanged':True}))
