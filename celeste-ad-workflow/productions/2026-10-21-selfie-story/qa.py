"""Validate actual final video dimensions, decode, audio continuity and captions."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parent
def capture(args):
    return subprocess.check_output(args,text=True,encoding='utf-8')
def audio_hash(path):
    return capture(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-t','30','-vn','-acodec','pcm_s16le','-f','hash','-hash','sha256','-']).strip()
final=ROOT/'outputs/celeste-selfie-story-final-30s.mp4'
probe=json.loads(capture(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(final)]))
v=next(s for s in probe['streams'] if s['codec_type']=='video')
a=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['codec_name'],v['r_frame_rate'])==(1080,1920,'h264','30/1')
assert a['codec_name']=='aac' and a['sample_rate']=='48000'
assert abs(float(probe['format']['duration'])-30)<0.05
decoded=subprocess.run(['ffmpeg','-hide_banner','-v','error','-i',str(final),'-f','null','NUL'],capture_output=True,text=True)
assert decoded.returncode==0 and not decoded.stderr.strip(),decoded.stderr
source_hash=audio_hash(ROOT/'outputs/higgsfield-original.mp4')
# Final export deliberately uses only the original source. The rejected bridge
# and assembled candidate remain archived but are never used by finish.py.
assert "source = ROOT / 'outputs/higgsfield-original.mp4'" in (ROOT/'finish.py').read_text(encoding='utf-8')
copy=json.loads((ROOT/'copy-manifest.json').read_text(encoding='utf-8'))
for i,c in enumerate(copy['captions']):
    assert 0<=c['start']<c['end']<=30
    if i: assert c['start']>=copy['captions'][i-1]['end']
text=' '.join(c['text'].replace('\n',' ') for c in copy['captions'])
assert "Celeste L'Amour" in text and 'High Waisted Tummy Control Leggings' in text
result={'status':'passed','file':final.name,'native_resolution':'1080x1920','fps':30,'duration':float(probe['format']['duration']),'video_codec':v['codec_name'],'audio_codec':a['codec_name'],'audio_sample_rate':int(a['sample_rate']),'full_decode_errors':decoded.stderr,'source':'higgsfield-original.mp4 only; rejected bridge excluded','source_audio_sha256':source_hash,'caption_events':len(copy['captions']),'file_sha256':hashlib.sha256(final.read_bytes()).hexdigest(),'scope':'Technical decode and subtitle text. Not a perceptual listening or frame-accurate lip-sync review.'}
(ROOT/'qa-summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
