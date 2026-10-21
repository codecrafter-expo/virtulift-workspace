"""Resolve uncertain ASR brand spelling and a segment-boundary repeat locally."""
from pathlib import Path
import json, subprocess, sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[2]/'instagram-account-study'))
import study
from faster_whisper import WhisperModel
model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
result=[]
for name,start,length,prompt in [('brand',10.5,4.2,"Brand name: Celeste L'Amour."),('ending',24.5,5.5,None)]:
    path=ROOT/'review'/f'{name}.wav'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(start),'-i',str(ROOT/'outputs/higgsfield-original.mp4'),'-t',str(length),'-ar','16000','-ac','1',str(path)],check=True)
    segments,_=model.transcribe(str(path),language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=True,initial_prompt=prompt)
    rows=[{'start':s.start+start,'end':s.end+start,'text':s.text,'words':[{'word':w.word,'start':w.start+start,'end':w.end+start,'probability':w.probability} for w in s.words]} for s in segments]
    result.append({'clip':name,'initial_prompt':prompt,'segments':rows})
(ROOT/'review/audio-spot-check.json').write_text(json.dumps({'method':'Targeted local ASR, not human listening; brand spelling supplied as proper-noun context only','results':result},indent=2),encoding='utf-8')
print(json.dumps(result))
