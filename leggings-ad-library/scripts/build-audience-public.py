"""Publishable audience report: hosted links, exact media, no workstation paths."""
import csv,hashlib,json,shutil,subprocess
from pathlib import Path
from urllib.parse import urlparse
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'scripts/bogo-interest-groups-2026-10-28'
OUT=ROOT/'audiences'

def load(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,text):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists() and dst.stat().st_size==src.stat().st_size and hashlib.file_digest(dst.open('rb'),'sha256').digest()==hashlib.file_digest(src.open('rb'),'sha256').digest():return
    shutil.copy2(src,dst)

def build():
    images=load(SOURCE/'image-manifest.json');videos=load(SOURCE/'video-audience-mapping.json')
    replacements={m['file']:urlparse(m['source_image_url']).path for m in images}
    hosted_details={}; originals=[]
    for v in videos:
        src=Path(v['path']);dest=OUT/'video'/v['file_name']
        assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==v['sha256'],'Video changed since mapping: '+v['file_name']
        playback=src
        if src.stat().st_size>99_000_000:
            playback=ROOT/'.audit/audience-web-video'/f"{v['sha256']}.mp4"
            if not playback.exists():
                playback.parent.mkdir(parents=True,exist_ok=True)
                subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(src),'-map','0:v:0','-map','0:a?','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(playback)],check=True)
            assert playback.stat().st_size<99_000_000,'Web video still exceeds hosting limit'
        copy(playback,dest)
        hosted_details[v['path']]={'source_path':str(src),'onedrive_relative_path':str(src).replace('\\','/').split('/OneDrive/',1)[-1],'onedrive_share_url':None,'source_sha256':v['sha256'],'source_bytes':src.stat().st_size,'sha256':hashlib.file_digest(dest.open('rb'),'sha256').hexdigest(),'bytes':dest.stat().st_size,'web_optimized':playback!=src}
        originals.append({'video_rank':v['rank'],'file_name':v['file_name'],**hosted_details[v['path']],'hosted_url':'https://leggings-ad-library.vercel.app/audiences/video/'+v['file_name'],'meta_upload_instruction':'Use source_path on this computer, or obtain a OneDrive sharing link to the exact original. Verify source_sha256 before upload. Do not substitute the smaller web playback copy.' if playback!=src else 'Use the exact local original, or the hosted URL (byte-identical original). Verify source_sha256 before Meta upload.'})
        replacements[src.as_uri()]='/audiences/video/'+v['file_name']
        replacements[v['path']]='/audiences/video/'+v['file_name']
        replacements[v['path'].replace('\\','/')]='/audiences/video/'+v['file_name']
    def convert(value):
        if isinstance(value,list):return [convert(x) for x in value]
        if isinstance(value,dict):
            result={k:convert(v) for k,v in value.items() if k!='source_transcript_file'}
            if value.get('path') in hosted_details:result.update(hosted_details[value['path']])
            return result
        if isinstance(value,str):
            for old,new in replacements.items():value=value.replace(old,new)
        return value
    files=['index.html','README.md','ranked-audiences.csv','ranked-audiences.json','all-group-copy-pairings.csv','all-150-copy-pairings.csv','audience-estimates.json','creative-bundles.json','image-manifest.json','video-audience-mapping.csv','video-audience-mapping.json','video-inventory.json']
    files += [p.relative_to(SOURCE).as_posix() for p in (SOURCE/'groups').rglob('*') if p.suffix in ['.csv','.md']]
    for name in files:
        src=SOURCE/name;dst=OUT/name
        if src.suffix=='.json':write(dst,json.dumps(convert(load(src)),ensure_ascii=False,indent=2))
        elif src.suffix=='.csv':
            with src.open(encoding='utf-8-sig',newline='') as f:reader=csv.DictReader(f);fields=reader.fieldnames;rows=[convert(r) for r in reader]
            fields=list(dict.fromkeys(fields+[key for row in rows for key in row]))
            dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
        else:write(dst,convert(src.read_text(encoding='utf-8')))
    for p in (SOURCE/'video-review').glob('video-*.jpg'):copy(p,OUT/'video-review'/p.name)
    write(OUT/'original-video-sources.json',json.dumps(originals,ensure_ascii=False,indent=2))
    with (OUT/'original-video-sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(originals[0]));writer.writeheader();writer.writerows(originals)
    handoff='''# Original video handoff for Meta uploads

Use original-video-sources.json or original-video-sources.csv for all 23 videos.

- On the owner's Windows computer, open source_path. These are the supplied original renders, not the smaller web preview.
- In OneDrive, locate onedrive_relative_path under the owner's OneDrive root. Folder membership does not prove cloud sync or sharing. No public OneDrive sharing links have been verified or supplied.
- A remote Claude session cannot read a Windows path. For web_optimized=false, hosted_url downloads the byte-identical original. For web_optimized=true, request a OneDrive sharing link or direct attachment of the exact source file; do not upload the web preview as a substitute.
- Verify source_bytes and source_sha256 against the downloaded original. In PowerShell: Get-FileHash -LiteralPath '<source_path>' -Algorithm SHA256. Stop and report a mismatch rather than silently substituting another revision.
- The hosted file's bytes and sha256 describe playback media only; source_bytes and source_sha256 identify the highest-quality supplied original.
- Source paths are included at the owner's request for creative handoff. No Meta campaign activation is authorized by this document.
'''
    write(OUT/'META-UPLOAD-HANDOFF.md',handoff)
    doc=BeautifulSoup((OUT/'index.html').read_text(encoding='utf-8'),'html.parser')
    robots=doc.new_tag('meta',attrs={'name':'robots','content':'noindex,nofollow,noarchive'});doc.html.insert(0,robots)
    for p in doc.find_all('p'):
        text=p.get_text()
        if 'The ZIP contains' in text:p.string='All static images, copy downloads, audience evidence and the 23 playable videos are hosted with this report. Source files were not edited.'
        elif 'Use the original-file link' in text:p.string='Play or download each supplied render below. Filmstrips show eight sampled times. Videos preserve the reviewed files, except V07 uses a smaller web playback copy to meet the hosting limit. Original and hosted hashes are retained in the video inventory; originals are unchanged.'
        elif 'Read-only research. Prepared for review; no Meta activation and no live library publication.' in text:p.string='Research and creative review. No Meta campaigns were created or activated.'
    for a in doc.find_all('a'):
        if a.get_text()=='Open original MP4':a.string='Open hosted MP4';a['target']='_blank';a['rel']='noopener'
    for v in doc.find_all('video'):
        v['playsinline']='';v['preload']='none'
        original=next(x for x in originals if x['file_name'] in v.get('src',''))
        box=doc.new_tag('details');summary=doc.new_tag('summary');summary.string='Get highest-quality original for Meta upload';box.append(summary)
        note=doc.new_tag('p',attrs={'class':'flag'});note.string=original['meta_upload_instruction'];box.append(note)
        location=doc.new_tag('pre');location.string=f"Original filename: {original['file_name']}\nLocal path: {original['source_path']}\nOneDrive-relative location: {original['onedrive_relative_path']}\nOriginal bytes: {original['source_bytes']}\nOriginal SHA-256: {original['source_sha256']}\nOneDrive share URL: not supplied or verified. Remote access requires a sharing link or direct attachment if the hosted file is optimized.";box.append(location)
        v.insert_after(box)
        if original['web_optimized']:
            flag=doc.new_tag('p',attrs={'class':'flag'});flag.string='WEB PREVIEW ONLY — smaller playback copy. Use the original source below for the highest-quality Meta creative. The original is unchanged.';v.insert_before(flag)
    handoff_box=BeautifulSoup('<div class="notice"><h2>Original files for Claude / Meta uploads</h2><p>Every video includes its original local path, OneDrive-relative location, size and SHA-256 hash. The hosted files are original quality except V07, which is a smaller web preview. For V07, use the original source file; a remote Claude session needs a OneDrive sharing link or attachment. No OneDrive share URLs have been supplied or verified.</p><p><a href="META-UPLOAD-HANDOFF.md" download>Download Claude upload instructions</a> · <a href="original-video-sources.csv" download>Original video sources CSV</a> · <a href="original-video-sources.json">Original video sources JSON</a></p></div>','html.parser')
    doc.header.insert_after(handoff_box)
    write(OUT/'index.html',str(doc))
    readme=(OUT/'README.md').read_text(encoding='utf-8').replace('Source MP4 files remain in their original folders and are linked rather than bundled.','All 23 MP4 files are hosted under /audiences/video/.').replace('No campaign or live library changes were made.','No Meta campaigns were created or activated. This report is hosted inside Live Ad Data.')
    write(OUT/'README.md',readme)
    for p in OUT.rglob('*'):
        if p.is_file() and p.suffix in ['.html','.csv','.json','.md']:
            content=p.read_text(encoding='utf-8-sig');assert 'file:///' not in content,'Unhosted media URL: '+str(p)
    assert len(doc.select('section.group'))==30 and len(doc.select('video'))==23 and len(doc.select('article'))==90
    for tag,attr in [('a','href'),('img','src'),('video','src')]:
        for element in doc.select(f'{tag}[{attr}]'):
            u=element[attr]
            if u.startswith(('#','https://','http://')):continue
            target=ROOT/u.lstrip('/') if u.startswith('/') else OUT/u
            assert target.is_file(),str(target)
    manifest={'schemaVersion':1,'rankedAudiences':30,'uniqueStaticImages':30,'staticImagePlacements':90,'copyAssignments':450,'uniqueImageCopyPairs':150,'videos':23,'files':[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()} for p in OUT.rglob('*') if p.is_file() and p.name not in ['.gitignore','manifest.json']]}
    write(OUT/'manifest.json',json.dumps(manifest,indent=2))
    print(json.dumps({'status':'PASS','hostedVideos':23,'rankedAudiences':30,'files':len(manifest['files']),'originalSourceRecords':len(originals),'webOptimizedVideos':sum(x['web_optimized'] for x in originals)}))

if __name__=='__main__':build()
