"""Transcribe the exact supplied renders locally for copy-selection review."""
from pathlib import Path
import json,subprocess,math
from faster_whisper import WhisperModel
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.audit/kalorip-review'
if __name__=='__main__':
    model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
    rows=json.loads((OUT/'inventory.json').read_text())
    for row in rows:
        target=OUT/(row['id']+'-transcript.json')
        if target.exists():continue
        result={'id':row['id'],'language':'en','segments':[]}
        for start in range(0,math.ceil(row['duration']),30):
            wav=OUT/f"{row['id']}-{start}.wav"
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-i',row['sourceFile'],'-t','30','-vn','-ac','1','-ar','16000',str(wav)],check=True)
            segments,info=model.transcribe(str(wav),beam_size=1,vad_filter=False,language='en',condition_on_previous_text=False)
            result['segments'].extend({'start':s.start+start,'end':s.end+start,'text':s.text} for s in segments)
            print(f"{row['id']} reviewed audio through {min(start+30,row['duration']):.1f}s",flush=True)
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Transcribed '+row['id'],flush=True)
