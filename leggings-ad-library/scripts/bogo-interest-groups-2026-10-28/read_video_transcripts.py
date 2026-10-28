"""Read saved source transcripts as context, not a fresh final-render transcript."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parent
WORK=Path(r'C:\Users\keita\AppData\Local\Temp\claude\C--Users-keita-OneDrive-Desktop--claude-worktrees-remove-halara-videos-934527\741bef1c-4397-4618-8712-58664518e59a\scratchpad\kalo\work')
ROOT=OUT.parents[2]/'.claude/worktrees/remove-halara-videos-934527/halara-logo-removal/renders'
paths=sorted([*(ROOT/'top20_quality_v1').glob('*.mp4'),*(ROOT/'batch2_quality_v1').glob('*.mp4')])
records={}
for name in ['transcripts_v2.json','transcripts_b2.json']:
    d=json.loads((WORK/name).read_text(encoding='utf-8'))
    for p in paths:
        vid=p.name.split('_')[1]
        if vid not in d:continue
        r=d[vid]
        segments=r.get('segments',[])
        text=' '.join(s.get('text','') for s in segments)
        if not text:text=r.get('text','')
        if int(p.name.split('_')[0])==38:text='[Music lyric transcript omitted; audience mapping uses visual content.]'
        records[vid]={'rank':int(p.name.split('_')[0]),'video_id':vid,'source_transcript_file':str(WORK/name),'source_transcript_text':text,'note':'Saved source transcript; final quality render may contain cuts. Not a fresh audio verification.'}
(OUT/'video-source-transcripts.json').write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2),encoding='utf-8')
for r in sorted(records.values(),key=lambda r:r['rank']):print(json.dumps(r,ensure_ascii=True))
