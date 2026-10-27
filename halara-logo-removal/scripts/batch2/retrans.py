"""Transcribe only the videos that returned no segments, in a process of their own.

The align model and large-v3 do not fit on a 4GB card together, so these run
alone and drop their segments beside the audio for align_only.py to pick up.
"""
import os, json, sys, whisperx, torch
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(HERE,"work"); A=os.path.join(W,"audio")
dev="cuda" if torch.cuda.is_available() else "cpu"
m=whisperx.load_model("large-v3", dev, compute_type="float16" if dev=="cuda" else "int8")
for vid in sys.argv[1:]:
    audio=whisperx.load_audio(os.path.join(A,vid+".wav"))
    r=m.transcribe(audio,batch_size=4,chunk_size=10)
    segs=[{"start":s.get("start"),"end":s.get("end"),"text":(s.get("text") or "").strip()}
          for s in r["segments"] if (s.get("text") or "").strip()]
    json.dump(segs,open(os.path.join(W,"retrans_"+vid+".json"),"w",encoding="utf-8"),ensure_ascii=False)
    print(vid,"segments",len(segs),flush=True)
    for s in segs: print("   [%.2f-%.2f] %s"%(s["start"],s["end"],s["text"][:90]),flush=True)
