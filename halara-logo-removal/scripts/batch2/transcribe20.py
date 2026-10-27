"""Transcribe all 20 with WhisperX; flag any spoken brand mention with timings."""
import os, json, glob, gc, re, subprocess, time
import whisperx, torch

HERE=os.path.dirname(os.path.abspath(__file__))
VID=os.path.join(HERE,"videos"); W=os.path.join(HERE,"work"); A=os.path.join(W,"audio")
os.makedirs(A,exist_ok=True)
NEEDLE=re.compile(r"halara|halar|hal ara", re.I)

dev="cuda" if torch.cuda.is_available() else "cpu"
model=whisperx.load_model("large-v3", dev, compute_type="float16" if dev=="cuda" else "int8")
print("device",dev,flush=True)

out={}
for p in sorted(glob.glob(os.path.join(VID,"*.mp4"))):
    vid=os.path.splitext(os.path.basename(p))[0]
    wav=os.path.join(A,vid+".wav")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg","-y","-v","error","-i",p,"-vn","-ac","1","-ar","16000",
                        "-c:a","pcm_s16le",wav],check=True)
    t0=time.time()
    audio=whisperx.load_audio(wav)
    res=model.transcribe(audio,batch_size=8)
    lang=res.get("language","en")
    try:
        am,meta=whisperx.load_align_model(language_code=lang,device=dev)
        res=whisperx.align(res["segments"],am,meta,audio,dev,return_char_alignments=False)
        del am; gc.collect()
    except Exception as e:
        print("  align failed",vid,str(e)[:60],flush=True)
    segs=[{"start":s.get("start"),"end":s.get("end"),"text":(s.get("text") or "").strip()}
          for s in res["segments"]]
    hits=[s for s in segs if NEEDLE.search(s["text"])]
    out[vid]={"lang":lang,"segments":segs,"brand_hits":hits,"secs":round(time.time()-t0,1)}
    print(f"{vid} lang={lang} segs={len(segs)} brand_mentions={len(hits)} ({out[vid]['secs']}s)",flush=True)
    for h in hits:
        print(f"    [{h['start']:.2f}-{h['end']:.2f}] {h['text'][:90]}",flush=True)

json.dump(out,open(os.path.join(W,"transcripts.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
tot=sum(v["secs"] for v in out.values())
print(f"\nDONE {len(out)} videos, whisper time {tot/60:.1f} min")
print("with spoken Halara:", sum(1 for v in out.values() if v["brand_hits"]))
