"""Build the complete research mirror without changing its local source.

Run with the bundled Python runtime. This creates research/ and a versioned
data/research-import.json receipt. It does not deploy or schedule anything.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, html, json, re, shutil
from urllib.parse import urlsplit, unquote

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_SOURCE=Path('C:/Users/keita/.codex/visualizations/2026/10/19/01a15611-a2d8-7491-a783-84dfef4fd3fc/leggings-phase-1-2')
UI=ROOT/'scripts/research-ui'
TEXT={'.html','.md','.json','.jsonl','.csv','.txt','.js','.mjs','.py','.css'}
IMAGES={'.jpg','.jpeg','.png','.webp','.gif','.svg'}
ALLOWED=TEXT|IMAGES|{'.pdf','.mp4','.webm'}
DENY=re.compile(r'(^\.env(?:\.|$)|\.(?:pem|key)$|token.*\.json$|^credentials.*\.json$)',re.I)
SECRET=[re.compile(p) for p in [r'AKIA[A-Z0-9]{16}',r'gh[pousr]_[A-Za-z0-9]{30,}',r'sk_live_[A-Za-z0-9]{20,}',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----']]
def sha(b):return hashlib.sha256(b).hexdigest()
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def writej(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def group(path):
    if path.startswith('landing-page-copy/'):return 'Landing-page copy & journey'
    if path.startswith('book-foundation/'):return 'Schwartz foundation'
    if path.startswith('decision-dossier/ad-audit/'):return 'Competitor ad audit'
    if path.startswith('decision-dossier/customer-media-review/'):return 'Customer media'
    if path.startswith(('decision-dossier/previous-summaries/','wave-1-snapshot/','wave-2-snapshot/')):return 'Historical snapshots'
    if path.startswith('decision-dossier/'):return 'Decision dossier'
    if path.startswith('review-archive/'):return 'Customer review archive'
    if path.startswith(('wave-2/','wave-3/','sources/')):return 'Sources and collection'
    return 'Market evidence'
def title(path,text):
    if path.endswith('.html'):
        m=re.search(r'<title>(.*?)</title>',text,re.S|re.I)
        if m:return html.unescape(m[1]).strip()
    if path.endswith('.md'):
        m=re.search(r'^# (.+)',text,re.M)
        if m:return m[1].strip()
    return Path(path).name.replace('-',' ').replace('_',' ')

def portable(text,source):
    """Convert known evidence paths; local-only receipts retain their basenames."""
    for raw in [str(source),source.as_posix()]:
        text=text.replace(raw.replace('\\','\\\\'),'/research/workspace').replace(raw,'/research/workspace')
    adroot=str(ROOT)
    for raw in [adroot,ROOT.as_posix()]:
        text=text.replace(raw.replace('\\','\\\\')+'\\\\img\\\\','/img/').replace(raw+'\\img\\','/img/').replace(raw+'/img/','/img/')
    # Do not publish local session, temp or download directory structure. These
    # are provenance receipts, not the underlying evidence source URLs.
    pattern=r'C:(?:\\\\|\\|/)[^\r\n"<>]+?(?:\.jsonl|\.jpg|\.png|\.webp|\.tmp)'
    def receipt(m):
        value=m[0]
        if any(x in value.lower() for x in ['sessions','appdata','downloads','temp']):
            return '[local receipt: '+re.split(r'[\\/]+',value)[-1]+']'
        return value
    text=re.sub(pattern,receipt,text)
    return re.sub(r'C:(?:[/\\])+Users(?:[/\\])+[^/\\\s"<>]+','[local user]',text,flags=re.I)

def sections():
    def sec(id,title,description,items):return {'id':id,'title':title,'description':description,'items':[{'label':label,'path':path} for label,path in items]}
    return [
      sec('copy','Landing-page copy & journey','The complete page draft, wording decisions, current-page audit and remaining work.',[
       ('Copy workbench — start here','landing-page-copy/index.html'),('Paste-ready page copy','landing-page-copy/copy-only.md'),('Every wording choice & book technique','landing-page-copy/copy-and-rationale.md'),('Final book-to-copy completion audit','landing-page-copy/final-completion-audit.md'),('Schwartz journey — pre-draft baseline','landing-page-copy/schwartz-journey-audit.md'),('Evidence → copy map','landing-page-copy/evidence-to-copy-map.md'),('Release decisions & next sequence','landing-page-copy/release-decisions.md'),('Live page & exact variant audit','landing-page-copy/live-page-audit.json')]),
      sec('decision','Decision & next steps','The recommendation, its evidence, and the plan for putting it to work.',[
       ('Product-to-desire dossier','decision-dossier/index.html'),('Phase completion & next sequence','decision-dossier/foundation-audit.md'),('Product → performance → desire','decision-dossier/product-performance-desire-map.md'),('38 headline treatments & briefs','decision-dossier/headline-treatment-audit.md'),('Claim & proof register','decision-dossier/claim-proof-register.csv'),('Product facts & assumptions','decision-dossier/product-facts-and-assumptions.json')]),
      sec('market','Market evidence','Customer language, competing desires and the contradictions worth keeping.',[
       ('Interactive evidence explorer','evidence-explorer.html'),('Latest findings','latest-findings.md'),('Coded customer ledger','evidence-ledger.csv'),('Contradiction register','contradictions.json'),('Source register','source-register.json'),('Seven-desire comparison — earlier foundation','schwartz-desire-comparison.md'),('Theme codebook','theme-codebook.json')]),
      sec('reviews','Reviews & customer media','Full captured reviews, original attachments and clear collection boundaries.',[
       ('Searchable customer review reader','review-archive/review-browser.html'),('Customer-photo findings','decision-dossier/customer-media-review/visual-findings.md'),('Photo inspection records','decision-dossier/customer-media-review/visual-review.json'),('Review archive index','review-archive/review-index.json'),('Media source & download manifest','review-archive/media-download-manifest.json'),('Supplier review expansion','decision-dossier/review-expansion-b/reviews.json')]),
      sec('ads','Competitor ad audit','All captured copy, record coverage and imagery inspection.',[
       ('All captured ad copy','decision-dossier/ad-audit/ad-review-browser.html'),('Ad-copy findings','decision-dossier/ad-audit/summary-b.md'),('Record-by-record completeness','decision-dossier/ad-audit/per-ad-completeness.json'),('Ad coverage checks','decision-dossier/ad-audit/coverage-quality-check.json'),('Original image inspection map','decision-dossier/ad-audit/visual-review-map.json'),('Larger image inspection','decision-dossier/ad-audit/full-resolution-review.json'),('Facebook ad & comment register','active-ad-register.json')]),
      sec('audit','Coverage & audit','What is complete, what is missing and how the evidence was checked.',[
       ('Final collection audit','decision-dossier/collection-audit.md'),('Current capture status','research-capture-status.md'),('Dossier checks','decision-dossier/dossier-quality-check.json'),('File, link & media checks','decision-dossier/final-package-check.json'),('Reader checks','decision-dossier/reader-check.json'),('Remaining supplier-photo queue','decision-dossier/remaining-media-queue.json'),('Exclusions & caveats','exclusions-and-caveats.json'),('Amazon archive checks','review-archive/quality-check.json')]),
      sec('foundation','Schwartz foundation & history','The book notes, original plan and retained research waves.',[
       ('Book reading notes','book-foundation/breakthrough-advertising-reading-notes.md'),('Book reading coverage','book-foundation/breakthrough-advertising-reading-coverage.json'),('Original Part I research plan','book-foundation/tummy-control-leggings-part-1-research-plan.md'),('Workspace README','README.md'),('Wave 1 evidence explorer — historical','wave-1-snapshot/evidence-explorer.html'),('Wave 2 evidence explorer — historical','wave-2-snapshot/evidence-explorer.html'),('Earlier Halara reference — historical','product-dossier.md'),('Completed media-recovery worksheet — historical','decision-dossier/media-recovery-queue.html')])]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,default=DEFAULT_SOURCE);parser.add_argument('--output',type=Path,default=ROOT/'research');args=parser.parse_args()
    source=args.source.resolve();out=args.output.resolve();workspace=out/'workspace'
    if not source.is_dir():raise SystemExit('Research source folder is missing; no mirror was changed.')
    if out!=ROOT/'research' and not out.is_relative_to(ROOT/'.research-build'):
        raise SystemExit('Output must be research/ or a directory inside .research-build/.')
    for required in ['index.html','hub.css','hub.js','reader.html','reader.js','mirror-navigation.js']:
        if not (UI/required).is_file():raise SystemExit('Missing UI template: '+required)
    jobs=[];excluded=[]
    for p in sorted(source.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(source).as_posix()
        if p.suffix.lower() not in ALLOWED or DENY.search(p.name) or '__pycache__' in p.parts:
            excluded.append({'path':rel,'reason':'non-research runtime or disallowed file type/name'});continue
        jobs.append((rel,p))
    for name in ['breakthrough-advertising-reading-notes.md','breakthrough-advertising-reading-coverage.json','tummy-control-leggings-part-1-research-plan.md']:
        p=source.parent/name
        if p.is_file():jobs.append(('book-foundation/'+name,p))
    known={rel for rel,p in jobs};entries=[];repairs=[]
    workspace.mkdir(parents=True,exist_ok=True)
    intended={'workspace/'+rel for rel,p in jobs}
    intended.update(p.name for p in UI.iterdir() if p.is_file())
    intended.update({'manifest.json','workspace/review-archive/hosted-review-bodies.json'})
    # The output is a regenerable mirror, so removed source files must not remain
    # in its fresh receipt. Never prune anything outside the checked build root.
    for stale in out.rglob('*'):
        if stale.is_file() and stale.relative_to(out).as_posix() not in intended:
            if not stale.resolve().is_relative_to(out):raise SystemExit('Unsafe stale mirror path.')
            stale.unlink()
    for rel,p in jobs:
        original=p.read_bytes();data=original;text='';transforms=[]
        if p.suffix.lower() in TEXT:
            text=original.decode('utf-8-sig')
            if any(s.search(text) for s in SECRET):raise SystemExit('Potential credential content: '+rel)
            clean=portable(text,source)
            if clean!=text:transforms.append('portable local evidence paths and minimized local receipt paths')
            text=clean
            if rel in {'README.md','research-capture-status.md','latest-findings.md'}:
                text='> Hosted mirror note: the full captured reviews and all saved images are available in this research workspace. References below to a local folder picker or media remaining local describe the original collection and Git backup. Rebuild scripts are reference source; they do not run in the browser.\n\n'+text
                transforms.append('hosted usage note; historical local instructions retained')
            if p.suffix.lower()=='.html':
                # Repair known historical relative links only when the root
                # workspace contains the referenced destination.
                def link(m):
                    value=html.unescape(m[2]);u=urlsplit(value)
                    if u.scheme or value.startswith(('/','#')) or not u.path:return m[0]
                    target=(workspace/rel).parent/unquote(u.path)
                    resolved=target.resolve()
                    if resolved.is_relative_to(workspace):
                        normalized=resolved.relative_to(workspace).as_posix()
                        if normalized not in known and unquote(u.path) in known:
                            replacement='/research/workspace/'+u.path+('#'+u.fragment if u.fragment else '')
                            repairs.append({'from':rel,'old':value,'new':replacement});return m[1]+'"'+replacement+'"'
                    return m[0]
                text=re.sub(r'(href=)"([^"]+)"',link,text)
                if rel=='review-archive/review-browser.html':
                    text=text.replace("connect-src 'none'","connect-src 'self'").replace("script-src 'unsafe-inline'","script-src 'self' 'unsafe-inline'")
                    text=text.replace('Review bodies stay in their original local records until you choose the folder.','Captured review bodies load automatically from this hosted archive.')
                    text=text.replace('Metadata and saved photo previews are available now. Choose the folder to read and search captured review bodies.','Loading the hosted review archive…')
                    text=text.replace('placeholder="Review ID, product or loaded review text…"','placeholder="Search review text, product, variant or review ID…"')
                    text=text.replace('</style>','.folder-panel label,.folder-panel p.small{display:none}</style>',1)
                    loader="""\n(async()=>{const status=document.getElementById('folder-status');try{const r=await fetch('hosted-review-bodies.json');if(!r.ok)throw Error('archive unavailable');const rows=await r.json();for(const row of rows)localRecords.set(row.reviewId,row);status.textContent=rows.length+' captured review bodies loaded. Search includes the full archived text.';page=1;render();}catch(e){status.textContent='Review text could not load. Reload this page or open the archived JSON links below.';}})();\n"""
                    pos=text.rfind('</script>');text=text[:pos]+loader+text[pos:]
                    transforms.append('same-origin automatic review text loading')
                # Dedicated navigation bridge makes local Markdown/data links
                # readable while preserving each original page's CSS and layout.
                if "script-src 'unsafe-inline'" in text:text=text.replace("script-src 'unsafe-inline'","script-src 'self' 'unsafe-inline'")
                text=text.replace('</body>','<script src="/research/mirror-navigation.js"></script></body>')
                transforms.append('hosted navigation bridge')
            data=text.encode('utf-8')
        dst=workspace/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        if not dst.is_file() or dst.read_bytes()!=data:dst.write_bytes(data)
        kind='image' if p.suffix.lower() in IMAGES else 'page' if p.suffix.lower()=='.html' else 'document' if p.suffix.lower()=='.md' else 'data' if p.suffix.lower() in {'.json','.jsonl','.csv'} else 'script' if p.suffix.lower() in {'.js','.mjs','.py'} else 'text'
        entries.append({'path':rel,'title':title(rel,text),'kind':kind,'group':group(rel),'bytes':len(data),'sha256':sha(data),'sourceSha256':sha(original),'transforms':transforms})
    bodies=[]
    for p in sorted((source/'review-archive/reviews').glob('*.json')):
        r=readj(p);bodies.append({k:r.get(k,'') for k in ['reviewId','title','bodyText','dateText','variantText','verifiedPurchaseLabelObserved','incentiveLabelObserved']})
    writej(workspace/'review-archive/hosted-review-bodies.json',bodies)
    for p in UI.iterdir():
        if p.is_file():shutil.copy2(p,out/p.name)
    idx=readj(source/'review-archive/review-index.json')
    curated=sections()
    for section in curated:
        for item in section['items']:
            if item['path'] not in known:raise SystemExit('Curated link missing: '+item['path'])
    fingerprint=sha(json.dumps([(e['path'],e['sourceSha256']) for e in entries],separators=(',',':')).encode())
    manifest={'snapshot':datetime.now(timezone.utc).isoformat(),'sourceDate':'2026-10-19','fingerprint':fingerprint,'counts':{'files':len(entries),'images':sum(e['kind']=='image' for e in entries),'html':sum(e['kind']=='page' for e in entries),'bytes':sum(e['bytes'] for e in entries),'reviews':idx['uniqueReviewsArchived'],'supplierReviews':sum('B0CKZ4ZWYG' in r.get('sourceAsins',[]) for r in idx['reviews']),'ads':4017},'sections':curated,'files':entries,'excluded':excluded,'linkRepairs':repairs,'notes':['Mirror of the saved research, not a fresh research run.','All source files are inventoried; browser-only adaptations are recorded per file.','Review photos and ad references remain research evidence; video download gaps remain visible.']}
    writej(out/'manifest.json',manifest)
    receipt={'schema':1,'sourceWorkspace':'leggings-phase-1-2','builtAt':manifest['snapshot'],'fingerprint':fingerprint,'counts':manifest['counts'],'excluded':excluded,'linkRepairs':repairs,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]}
    writej(ROOT/'data/research-import.json',receipt)
    print(json.dumps({'status':'built','counts':manifest['counts'],'excluded':excluded,'historicalLinkRepairs':len(repairs),'fingerprint':fingerprint}))

if __name__=='__main__':main()
