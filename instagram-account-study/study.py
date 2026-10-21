"""Resumable public Instagram research. No credentials or remote AI required.

Acquisition, machine transcripts, visual evidence, and editorial review are separate
states. A download or transcript never marks a video as understood/reviewed.
"""
from __future__ import annotations
import argparse
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / '.deps'))
_dll_handles = []
if os.name == 'nt':
    for dll_dir in (ROOT/'.gpu-deps'/'nvidia').glob('*/bin'):
        _dll_handles.append(os.add_dll_directory(str(dll_dir)))
        os.environ['PATH'] = str(dll_dir) + os.pathsep + os.environ.get('PATH','')
HANDLE = re.compile(r'^[A-Za-z0-9_.]{1,30}$')
POST = re.compile(r'^https://(?:www\.)?instagram\.com/(?:([A-Za-z0-9_.]+)/)?(?:reel|reels|p)/([A-Za-z0-9_-]+)/?(?:\?.*)?$')

def now():
    return datetime.now(timezone.utc).isoformat()

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, path)

def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default

def canonical(url, account):
    m = POST.fullmatch(url.strip())
    if not m or (m[1] and m[1].lower() != account.lower()):
        raise ValueError('Expected an Instagram post URL for the selected account')
    return m[2], f'https://www.instagram.com/reel/{m[2]}/'

def inventory(root, account, limit):
    return read(root / 'manifest.json', {'schema': 1, 'account': account,
        'requested_videos': limit, 'selection': 'First videos in observed Reels grid order',
        'created_at': now(), 'videos': [], 'discovery_complete': False})

def merge_rows(manifest, rows, limit):
    by_id = {x['id']: x for x in manifest['videos']}
    for raw in rows:
        code, url = canonical(raw['url'], manifest['account'])
        if code in by_id:
            by_id[code].update({k:v for k,v in raw.items() if k not in ['id','url','rank'] and v is not None})
            continue
        if len(manifest['videos']) >= limit:
            break
        row = {'id': code, 'url': url, 'rank': len(manifest['videos']) + 1,
               'status': 'discovered', **{k:v for k,v in raw.items() if k not in ['id','url','rank']}}
        manifest['videos'].append(row)
        by_id[code] = row
    manifest['requested_videos'] = limit
    manifest['discovery_complete'] = len(manifest['videos']) >= limit
    manifest['updated_at'] = now()

def import_urls(args, root, manifest):
    path = Path(args.input)
    if path.suffix == '.json':
        rows = read(path)
        if isinstance(rows, dict):
            rows = rows['videos']
    else:
        rows = [{'url': x.strip(), 'discovery_source': 'observed profile grid'}
                for x in path.read_text(encoding='utf-8').splitlines() if x.strip() and not x.startswith('#')]
    merge_rows(manifest, rows, args.limit)
    save(root / 'manifest.json', manifest)
    print(f"Inventory: {len(manifest['videos'])}/{args.limit}", flush=True)

def discover(args, root, manifest):
    import instaloader
    loader = instaloader.Instaloader(max_connection_attempts=1, request_timeout=25,
                                    download_pictures=False, download_video_thumbnails=False)
    if args.session:
        if not args.login:
            raise ValueError('--session requires --login (username only; never a password)')
        loader.load_session_from_file(args.login, args.session)
    profile = instaloader.Profile.from_username(loader.context, args.account)
    save(root / 'profile.json', {'username': profile.username, 'name': profile.full_name,
        'biography': profile.biography, 'followers': profile.followers,
        'following': profile.followees, 'posts': profile.mediacount, 'observed_at': now()})
    # Reels gives video-only order. Login may be required by Instagram.
    for post in profile.get_reels():
        merge_rows(manifest, [{'url': f'https://www.instagram.com/reel/{post.shortcode}/',
            'caption': post.caption, 'published_at': post.date_utc.isoformat(),
            'discovery_source': 'Instaloader Reels', 'owner': post.owner_username}], args.limit)
        save(root / 'manifest.json', manifest)
        if len(manifest['videos']) >= args.limit:
            break

def probe(path):
    result = subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)],
                            check=True, capture_output=True, text=True, timeout=60)
    data = json.loads(result.stdout)
    video = next((s for s in data['streams'] if s['codec_type'] == 'video'), None)
    duration = float(data['format'].get('duration', 0))
    if not video or duration <= 0:
        raise ValueError('Downloaded file has no valid video/duration')
    return {'duration': duration, 'width': video['width'], 'height': video['height'],
            'has_audio': any(s['codec_type']=='audio' for s in data['streams'])}

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def download(args, root, manifest):
    import yt_dlp
    folder = root / 'videos'
    folder.mkdir(exist_ok=True, parents=True)
    failures = 0
    for row in manifest['videos'][:args.limit]:
        existing = sorted(folder.glob(row['id'] + '.*'))
        existing = [p for p in existing if p.suffix in ('.mp4','.mkv','.webm')]
        if row.get('status') == 'downloaded' and existing:
            continue
        try:
            opts = {'outtmpl': str(folder / (row['id'] + '.%(ext)s')),
                'format': 'best[ext=mp4]/best', 'quiet': True, 'noprogress': True,
                'socket_timeout': 30, 'retries': 1, 'extractor_retries': 0,
                'noplaylist': True, 'continuedl': True, 'overwrites': False}
            if args.cookies:
                opts['cookiefile'] = args.cookies
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(row['url'], download=True)
                if info.get('_type') == 'playlist':
                    raise ValueError('Unexpected multi-video post: needs explicit child selection')
                path = Path(ydl.prepare_filename(info))
            owner = info.get('channel') or (info.get('uploader_id') if not str(info.get('uploader_id','')).isdigit() else None)
            if owner and str(owner).lower() != args.account.lower():
                raise ValueError(f'Account mismatch: {owner}')
            facts = probe(path)
            row.update({'status': 'downloaded', 'file': str(path.relative_to(root)),
                'bytes': path.stat().st_size, 'sha256': sha(path), **facts,
                'downloaded_at': now(), 'metadata_owner': owner,
                'caption': info.get('description') or row.get('caption', ''),
                'title': info.get('title'), 'timestamp': info.get('timestamp'),
                'like_count': info.get('like_count'), 'comment_count': info.get('comment_count'),
                'view_count': info.get('view_count')})
            row.pop('error', None)
            print(f"Downloaded {row['rank']:03d} {row['id']} {facts['duration']:.1f}s", flush=True)
            failures = 0
        except Exception as exc:
            # Avoid persisting signed CDN URLs, cookies, or request headers in reports.
            row['status'] = 'download_failed'
            row['error'] = type(exc).__name__
            failures += 1
            print(f"Failed {row['id']}: {type(exc).__name__}", flush=True)
        save(root / 'manifest.json', manifest)
        if failures >= 3:
            print('Stopped after three consecutive failures; resolve access before retrying.', flush=True)
            break
        time.sleep(args.delay)

def evidence(args, root, manifest):
    from PIL import Image, ImageDraw, ImageOps
    model = None
    for row in manifest['videos'][:args.limit]:
        if row.get('status') != 'downloaded':
            continue
        receipt = root / 'evidence' / (row['id'] + '.json')
        source = root / row['file']
        folder = root / 'frames' / row['id']
        transcript = root / 'transcripts' / (row['id'] + '.json')
        previous = read(receipt, {})
        if (previous.get('sheets') and all((root/s).is_file() for s in previous['sheets'])
                and len(list(folder.glob('*.jpg'))) == previous.get('frame_count')
                and transcript.exists()):
            continue
        # A Git restore contains receipts but no binary evidence; rebuild it.
        row.pop('evidence_ready', None)
        if not row.get('evidence_ready'):
            folder.mkdir(parents=True, exist_ok=True)
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-vf',
                f'fps=1/{args.interval},scale=480:-2','-q:v','3',str(folder/'%04d.jpg')],
                check=True, timeout=300)
            frames = sorted(folder.glob('*.jpg'))
            if not frames:
                subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-frames:v','1',
                    '-vf','scale=480:-2',str(folder/'0001.jpg')],check=True,timeout=60)
                frames = sorted(folder.glob('*.jpg'))
            # Every sampled frame goes into a paginated sheet; no hidden frame cap.
            sheets = []
            for start in range(0, len(frames), 12):
                batch = frames[start:start+12]
                sheet = Image.new('RGB', (1280, math.ceil(len(batch)/4)*610), '#101419')
                draw = ImageDraw.Draw(sheet)
                for j, frame in enumerate(batch):
                    image = ImageOps.contain(Image.open(frame), (314, 572))
                    x,y = (j%4)*320,(j//4)*610
                    sheet.paste(image,(x+(320-image.width)//2,y+25))
                    draw.text((x+6,y+5),f"#{row['rank']:03d} {row['id']} ~{(start+j+.5)*args.interval:.1f}s",fill='white')
                target = root/'sheets'/f"{row['rank']:03d}-{row['id']}-{start//12+1}.jpg"
                target.parent.mkdir(exist_ok=True)
                sheet.save(target,quality=90)
                sheets.append(str(target.relative_to(root)))
            row.update({'evidence_ready': True, 'sample_interval_seconds': args.interval,
                        'frame_count': len(frames), 'sheets': sheets})
        if not transcript.exists():
            if row['has_audio']:
                if model is None:
                    from faster_whisper import WhisperModel
                    model = WhisperModel(args.model, device=args.device,
                                         compute_type='int8_float16' if args.device=='cuda' else 'int8',cpu_threads=6,
                                         local_files_only=not args.allow_model_download)
                segments, info = model.transcribe(str(source),vad_filter=True,beam_size=3,language=args.language,
                    condition_on_previous_text=False)
                segs = [{'start':s.start,'end':s.end,'text':s.text.strip(),
                         'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob} for s in segments]
                data = {'source_sha256':row['sha256'],'model':args.model,'language':info.language,
                    'duration':row['duration'],'segments':segs,'status':'machine_transcript_unreviewed',
                    'note':'Speech recognition can miss or hallucinate words; inspect visual evidence and audio.'}
            else:
                data = {'source_sha256':row['sha256'],'segments':[],'status':'no_audio_stream'}
            save(transcript,data)
            transcript.with_suffix('.txt').write_text('\n'.join(
                f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}" for s in data['segments']),encoding='utf-8')
        row['transcript_status'] = read(transcript)['status']
        save(receipt, {k:row[k] for k in ['evidence_ready','sample_interval_seconds',
            'frame_count','sheets','transcript_status']})
        print(f"Evidence {row['rank']:03d} {row['id']}: {row['frame_count']} frames",flush=True)

def report(args, root, manifest):
    rows = manifest['videos'][:args.limit]
    for row in rows:
        row.update(read(root/'evidence'/(row['id']+'.json'),{}))
    summary = {'account': args.account, 'requested': args.limit,'discovered': len(rows),
        'downloaded':sum(r.get('status')=='downloaded' for r in rows),
        'evidence_prepared':sum(bool(r.get('evidence_ready')) for r in rows),
        'editorially_reviewed':sum((read(root/'reviews'/(r['id']+'.json'),{})).get('reviewed',False) for r in rows),
        'generated_at':now()}
    save(root/'coverage.json',summary)
    cards=[]
    study=[]
    for r in rows:
        t=read(root/'transcripts'/(r['id']+'.json'),{})
        review=read(root/'reviews'/(r['id']+'.json'),{})
        study.append({'rank':r['rank'],'id':r['id'],'caption':r.get('caption'),
                      'duration':r.get('duration'),'views':r.get('views'),'transcript':t.get('segments',[]),'review':review})
        caption=html.escape(r.get('caption') or '')
        txt=html.escape('\n'.join(f"[{s['start']:.1f}] {s['text']}" for s in t.get('segments',[])))
        media=f'<video controls preload="none" src="{html.escape(r["file"].replace(chr(92),"/"))}"></video>' if r.get('file') else ''
        sheets=''.join(f'<a href="{html.escape(x.replace(chr(92),"/"))}">Visual sheet {i+1}</a> ' for i,x in enumerate(r.get('sheets',[])))
        note=html.escape(json.dumps(review,ensure_ascii=False,indent=2)) if review else 'Editorial review pending'
        cards.append(f'<article><h2>#{r["rank"]:03d} <a href="{r["url"]}">{r["id"]}</a></h2>'
            f'<p>{html.escape(r["status"])} · Views shown: {html.escape(str(r.get("views","unavailable")))}</p>'
            f'{media}<p>{sheets}</p><details><summary>Caption</summary><pre>{caption}</pre></details>'
            f'<details><summary>Machine transcript</summary><pre>{txt}</pre></details><pre>{note}</pre></article>')
    save(root/'study-bundle.json',study)
    header=html.escape(json.dumps(summary,indent=2))
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
    page+='<title>Instagram video study</title><style>body{font:16px system-ui;background:#101419;color:#eee;margin:30px auto;max-width:1100px;padding:20px}a{color:#8acaff}article{padding:24px;border:1px solid #485565;margin:24px 0;border-radius:12px}video{max-width:320px;width:100%;max-height:560px}pre{white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer;padding:12px}</style>'
    page+=f'<h1>@{html.escape(args.account)} video study</h1><pre>{header}</pre><p>Selection: first {args.limit} videos in observed Reels grid order. Counts are an observation, not causal performance evidence. Machine transcripts and sampled frames require review.</p>'+''.join(cards)+'</html>'
    (root/'index.html').write_text(page,encoding='utf-8')
    print(json.dumps(summary),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['import','discover','download','evidence','report','run'])
    p.add_argument('--account',default='thebranding.ai')
    p.add_argument('--limit',type=int,default=100)
    p.add_argument('--input')
    p.add_argument('--root',type=Path)
    p.add_argument('--cookies',help='User-supplied Netscape cookie file; keep outside Git')
    p.add_argument('--login',help='Username for an existing Instaloader session')
    p.add_argument('--session',help='Existing Instaloader session file; keep outside Git')
    p.add_argument('--delay',type=float,default=2)
    p.add_argument('--interval',type=float,default=2)
    p.add_argument('--model',default='small')
    p.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    p.add_argument('--language',default='en',help='Speech language; default English for this account')
    p.add_argument('--allow-model-download',action='store_true')
    p.add_argument('--watch',action='store_true',help='Wait for the download process, processing new files as they arrive')
    args=p.parse_args()
    if not HANDLE.fullmatch(args.account) or args.limit<1 or args.interval<=0 or args.delay<0:
        p.error('Invalid account, limit, interval, or delay')
    if args.mode=='import' and not args.input:
        p.error('import requires --input')
    root=args.root or ROOT/'data'/args.account
    root.mkdir(parents=True,exist_ok=True)
    manifest=inventory(root,args.account,args.limit)
    if manifest['account'] != args.account:
        p.error('Output folder belongs to another account')
    try:
        if args.mode=='import': import_urls(args,root,manifest)
        if args.mode=='discover': discover(args,root,manifest)
        if args.mode in ('download','run'): download(args,root,manifest)
        if args.mode in ('evidence','run'):
            while True:
                manifest = inventory(root,args.account,args.limit)
                evidence(args,root,manifest)
                prepared = len(list((root/'evidence').glob('*.json'))) if (root/'evidence').exists() else 0
                if not args.watch or prepared >= args.limit:
                    break
                report(args,root,manifest)
                print(f'Waiting for downloads: {prepared}/{args.limit} evidence packages ready',flush=True)
                time.sleep(15)
    except Exception as exc:
        save(root/'last-error.json',{'stage':args.mode,'type':type(exc).__name__,'at':now(),
            'message':'Stage stopped; inspect console locally. No credentials or signed URLs stored.'})
        print(f'Stage stopped: {type(exc).__name__}',file=sys.stderr)
        raise
    finally:
        report(args,root,manifest)

if __name__=='__main__': main()
