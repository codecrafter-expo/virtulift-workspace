"""Re-transcribe selected clips in 15-second chunks after a detected ASR gap."""
import argparse
import subprocess
import tempfile
import numpy as np
from study import ROOT, read, save
from faster_whisper import WhisperModel

p = argparse.ArgumentParser()
p.add_argument('ranks', type=int, nargs='+')
p.add_argument('--model', default='small')
a = p.parse_args()
root = ROOT/'data'/'thebranding.ai'
model = WhisperModel(a.model, device='cuda', compute_type='int8_float16', local_files_only=True)
for row in read(root/'manifest.json')['videos']:
    if row['rank'] not in a.ranks:
        continue
    path = root/'transcripts'/(row['id']+'.json')
    old = read(path)
    save(root/'transcript-originals'/(row['id']+'.json'), old)
    raw = subprocess.run(['ffmpeg','-v','error','-i',str(root/'videos'/(row['id']+'.mp4')),
        '-f','f32le','-ac','1','-ar','16000','pipe:1'],capture_output=True,check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    result = []
    for offset in range(0, len(audio), 15*16000):
        segments, _ = model.transcribe(audio[offset:offset+15*16000], language='en',
            vad_filter=False, beam_size=5, condition_on_previous_text=False, no_speech_threshold=None)
        for s in segments:
            result.append({'start':round(offset/16000+s.start,2),
                'end':round(min(offset/16000+s.end,row['duration']),2),'text':s.text.strip(),
                'avg_logprob':s.avg_logprob,'no_speech_prob':s.no_speech_prob})
    old.update({'segments':result,'model':a.model,'repair':'15-second chunks, VAD disabled; original retained',
                'status':'machine_transcript_unreviewed'})
    save(path,old)
    path.with_suffix('.txt').write_text('\n'.join(f"[{s['start']:.2f}-{s['end']:.2f}] {s['text']}" for s in result),encoding='utf-8')
    print(f"Reprocessed {row['rank']} {row['id']}",flush=True)
