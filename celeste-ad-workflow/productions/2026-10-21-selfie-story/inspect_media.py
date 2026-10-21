"""Probe, transcribe and sample a local Higgsfield video. No generation calls."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent

def run(args):
    return subprocess.check_output(args, text=True, encoding="utf-8")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--transcribe", action="store_true")
    args = parser.parse_args()
    video = Path(args.video).resolve()
    output = ROOT / "review" / video.stem
    output.mkdir(parents=True, exist_ok=True)
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)]))
    probe["sha256"] = hashlib.sha256(video.read_bytes()).hexdigest()
    (output/"probe.json").write_text(json.dumps(probe, indent=2), encoding="utf-8")
    duration = float(probe["format"]["duration"])
    frames = []
    for i in range(int(duration * 2)):
        t = i / 2
        path = output / f"frame-{i:03}.jpg"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",str(t),"-i",str(video),"-frames:v","1","-q:v","2",str(path)], check=True)
        frames.append((path,t))
    for start in range(0,len(frames),10):
        subset=frames[start:start+10]
        sheet=Image.new("RGB",(5*240,2*450),"#eeeeee")
        draw=ImageDraw.Draw(sheet)
        for i,(path,t) in enumerate(subset):
            im=Image.open(path)
            im.thumbnail((240,420))
            x=(i%5)*240; y=(i//5)*450
            sheet.paste(im,(x+(240-im.width)//2,y))
            draw.text((x+8,y+424),f"{t:.1f}s",fill="black")
        sheet.save(output/f"sheet-{start//10+1}.jpg",quality=92)
    if args.transcribe:
        study_root = ROOT.parents[2] / "instagram-account-study"
        sys.path.insert(0,str(study_root))
        import study  # Configures bundled dependencies, but submits no requests.
        from faster_whisper import WhisperModel
        model=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=6,local_files_only=True)
        segments, info=model.transcribe(str(video),language="en",beam_size=5,word_timestamps=True,condition_on_previous_text=False)
        rows=[{"start":s.start,"end":s.end,"text":s.text,"words":[{"word":w.word,"start":w.start,"end":w.end,"probability":w.probability} for w in (s.words or [])]} for s in segments]
        (output/"transcript.json").write_text(json.dumps({"method":"faster-whisper base.en; machine transcript, not listening verification","segments":rows},indent=2),encoding="utf-8")
        print(" ".join(r["text"] for r in rows))
    print(json.dumps({"duration":duration,"frames":len(frames),"review":str(output)}))

if __name__ == "__main__":
    main()
