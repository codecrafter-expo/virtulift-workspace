"""Caption and export this completed Higgsfield result without paid generation."""
from pathlib import Path
import json
import subprocess

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"outputs"
COPY=[
    (0.00,1.25,"WAIT FOR THE FIT."),
    (1.30,3.40,"HIGH-WAISTED\\NTUMMY CONTROL LEGGINGS"),
    (3.46,4.83,"SUPPORTIVE WAISTBAND"),
    (4.83,5.60,"4-WAY STRETCH"),
    (5.60,6.65,"SIDE POCKETS"),
    (6.65,8.00,"READY FOR EVERYDAY"),
]

def stamp(seconds):
    centis=round(seconds*100)
    return f"{centis//360000}:{(centis//6000)%60:02}:{(centis//100)%60:02}.{centis%100:02}"

def main():
    OUT.mkdir(exist_ok=True)
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial,56,&H00FFFFFF,&H00FFFFFF,&H00111111,&H60000000,-1,0,0,0,100,100,0,0,1,3,1,5,90,90,0,1
Style: Brand,Arial,35,&H00111111,&H00111111,&H99FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,3,0,1,1,0,7,0,0,0,1
Style: CTA,Arial,54,&H00111111,&H00111111,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,1,0,3,18,0,5,0,0,0,1
Style: Label,Arial,28,&H00FFFFFF,&H00FFFFFF,&H00111111,&H60000000,0,0,0,0,100,100,0,0,1,2,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows=[]
    for start,end,copy in COPY:
        rows.append(f"Dialogue: 1,{stamp(start)},{stamp(end)},Caption,,0,0,0,,{{\\pos(500,1335)}}{copy}")
    rows.extend([
        "Dialogue: 1,0:00:00.00,0:00:10.00,Brand,,0,0,0,,{\\pos(78,160)}CELESTE",
        "Dialogue: 1,0:00:08.00,0:00:10.00,CTA,,0,0,0,,{\\pos(500,1375)}SHOP CELESTE",
        "Dialogue: 1,0:00:00.00,0:00:10.00,Label,,0,0,0,,{\\pos(500,1555)}AI-generated demonstration",
    ])
    (ROOT/"captions.ass").write_text(header+"\n".join(rows)+"\n",encoding="utf-8")
    (ROOT/"copy-manifest.json").write_text(json.dumps({"timed_captions":[{"start":s,"end":e,"text":t.replace("\\N","\n")} for s,e,t in COPY],"cta":{"start":8,"end":10,"text":"SHOP CELESTE"},"disclosure":"AI-generated demonstration","native_resolution":"480x854","delivery_resolution":"1080x1920; deterministic resize, not native HD"},indent=2),encoding="utf-8")
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","warning","-y","-i","outputs/higgsfield-original.mp4","-t","10","-vf","scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,ass=captions.ass","-af","loudnorm=I=-16:TP=-1.5:LRA=11","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","outputs/celeste-leggings-reveal.mp4"],cwd=ROOT,check=True)
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss","2.0","-i",str(OUT/"celeste-leggings-reveal.mp4"),"-frames:v","1",str(OUT/"poster.jpg")],check=True)
    print(OUT/"celeste-leggings-reveal.mp4")

if __name__=="__main__":
    main()
