"""Add reviewed captions/disclosure to the native 1080p Higgsfield result."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parent

def stamp(seconds):
    c = round(seconds * 100)
    return f"{c//360000}:{(c//6000)%60:02}:{(c//100)%60:02}.{c%100:02}"

def main():
    # The generated bridge was rejected after the user saw fabric/table clipping.
    # Preserve the original clean hard cut and uninterrupted native performance.
    source = ROOT / 'outputs/higgsfield-original.mp4'
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(source)], text=True))
    video = next(s for s in probe['streams'] if s['codec_type']=='video')
    if (video['width'], video['height']) != (1080,1920):
        raise ValueError(f"Native 1080x1920 required, received {video['width']}x{video['height']}")
    if abs(float(probe['format']['duration']) - 30) > 0.15:
        raise ValueError('Expected a complete 30-second source')
    copy = json.loads((ROOT/'copy-manifest.json').read_text(encoding='utf-8'))
    header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,53,&H0000D0FC,&H0000D0FC,&H00121212,&H50000000,-1,0,0,0,100,100,0,0,1,3.5,1,5,90,90,0,1
Style: Brand,Arial,34,&H00FFFFFF,&H00FFFFFF,&H00101010,&H60000000,-1,0,0,0,100,100,1,0,1,2,0,5,0,0,0,1
Style: Label,Arial,29,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00101010,0,0,0,0,100,100,0,0,3,7,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    rows=[]
    for item in copy['captions']:
        text=item['text'].replace('\n',r'\N')
        rows.append(f"Dialogue: 1,{stamp(item['start'])},{stamp(item['end'])},Caption,,0,0,0,,{{\\pos(500,1410)}}{text}")
    rows += [
        r"Dialogue: 1,0:00:00.00,0:00:30.00,Brand,,0,0,0,,{\pos(500,165)}CELESTE L'AMOUR",
        r"Dialogue: 1,0:00:00.00,0:00:30.00,Label,,0,0,0,,{\pos(500,220)}AI actor | Scripted portrayal",
    ]
    (ROOT/'captions.ass').write_text(header+'\n'.join(rows)+'\n',encoding='utf-8')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-y','-i',str(source),'-t','30','-vf','setsar=1,ass=captions.ass','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-c:v','libx264','-preset','medium','-crf','17','-threads','4','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','outputs/celeste-selfie-story-final-30s.mp4'],cwd=ROOT,check=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','1','-i','outputs/celeste-selfie-story-final-30s.mp4','-frames:v','1','outputs/poster.jpg'],cwd=ROOT,check=True)
    (ROOT/'review.html').write_text((ROOT/'preview-template.txt').read_text(encoding='utf-8'),encoding='utf-8')
    print(ROOT/'outputs/celeste-selfie-story-final-30s.mp4')

if __name__=='__main__':
    main()
