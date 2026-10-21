import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
FFMPEG = Path(r"C:\Users\keita\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")
FFPROBE = FFMPEG.with_name("ffprobe.exe")
FONT = "C:/Windows/Fonts/arialbd.ttf"
RAW = ROOT / "raw" / "superfoods-ad.mp4"
FINAL = ROOT / "celeste-superfoods-style-20s.mp4"
QA = ROOT / "qa"


def run(arguments):
    return subprocess.run([str(value) for value in arguments], check=True, capture_output=True, text=True)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def probe(path):
    return json.loads(run([FFPROBE, "-v", "error", "-show_streams", "-show_format", "-of", "json", path]).stdout)


def decode(path):
    result = run([FFMPEG, "-v", "error", "-i", path, "-f", "null", "-"])
    if result.stderr.strip():
        raise RuntimeError(result.stderr)


def sheets(path, name):
    directory = QA / name
    directory.mkdir(parents=True, exist_ok=True)
    run([FFMPEG, "-y", "-v", "error", "-i", path, "-vf", "fps=2", directory / "%03d.jpg"])
    frames = sorted(directory.glob("*.jpg"))
    font = ImageFont.truetype(FONT, 18)
    for offset in range(0, len(frames), 20):
        board = Image.new("RGB", (1200, 4 * 460), "#e5e5e5")
        draw = ImageDraw.Draw(board)
        for index, frame in enumerate(frames[offset:offset + 20]):
            with Image.open(frame) as source:
                picture = source.convert("RGB")
                picture.thumbnail((230, 415))
            horizontal = index % 5 * 240
            vertical = index // 5 * 460
            board.paste(picture, (horizontal + (240 - picture.width) // 2, vertical + 33))
            draw.text((horizontal + 6, vertical + 6), f"{name} {(offset + index) / 2:.1f}s", font=font, fill="black")
        board.save(QA / f"{name}-{offset // 20 + 1}.jpg", quality=94)


def inspect():
    from faster_whisper import WhisperModel
    QA.mkdir(parents=True, exist_ok=True)
    decode(RAW)
    save(QA / "raw-probe.json", probe(RAW))
    sheets(RAW, "raw")
    model = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    segments, information = model.transcribe(str(RAW), language="en", beam_size=5, word_timestamps=True, vad_filter=False)
    transcript = [{"start": segment.start, "end": segment.end, "text": segment.text, "words": [{"start": word.start, "end": word.end, "word": word.word, "probability": word.probability} for word in segment.words or []]} for segment in segments]
    save(QA / "asr.json", {"method": "faster-whisper small local CPU; automatic transcription, not human listening", "segments": transcript})
    print(json.dumps(transcript, ensure_ascii=False), flush=True)


def centered(draw, dimensions, text, top, size, fill="#8ed8ff", outline=4):
    width, height = dimensions
    font = ImageFont.truetype(FONT, size)
    while draw.textbbox((0, 0), text, font=font, stroke_width=outline)[2] > width * 0.83 and size > 20:
        size -= 1
        font = ImageFont.truetype(FONT, size)
    bounds = draw.textbbox((0, 0), text, font=font, stroke_width=outline)
    horizontal = (width - (bounds[2] - bounds[0])) // 2 - bounds[0]
    vertical = int(height * top) - bounds[1]
    draw.text((horizontal + 2, vertical + 3), text, font=font, fill="#111821", stroke_width=outline + 1, stroke_fill="#111821")
    draw.text((horizontal, vertical), text, font=font, fill=fill, stroke_width=outline, stroke_fill="#151c25")
    return list(draw.textbbox((horizontal, vertical), text, font=font, stroke_width=outline))


def plate(dimensions, events, timestamp, destination):
    width, height = dimensions
    scale = width / 720
    result = Image.new("RGBA", dimensions, (0, 0, 0, 0))
    if 15.583333 <= timestamp < 17.166667:
        result.paste((226, 232, 236, 255), (0, 0, width, height))
        with Image.open(ROOT.parent / "references" / "product" / "black-07.png") as source:
            product = source.convert("RGBA").resize((width, width), Image.Resampling.LANCZOS)
        result.alpha_composite(product, (0, int(height * 0.19)))
    draw = ImageDraw.Draw(result)
    boxes = []
    for event in events:
        if not event["start"] <= timestamp < event["end"]:
            continue
        if event.get("style") == "plaque":
            rectangle = (int(width * 0.18), int(height * 0.035), int(width * 0.82), int(height * 0.115))
            draw.rounded_rectangle(rectangle, radius=int(7 * scale), fill="#109fa8", outline="#087179", width=2)
            boxes.append(centered(draw, dimensions, event["text"], 0.047, int(37 * scale), fill="white", outline=int(2 * scale)))
            boxes.append(centered(draw, dimensions, event["subtext"], 0.084, int(20 * scale), fill="white", outline=int(1 * scale)))
        elif event.get("style") == "disclosure":
            boxes.append(centered(draw, dimensions, event["text"], event.get("top", 0.76), int(20 * scale), fill="white", outline=int(2 * scale)))
        else:
            boxes.append(centered(draw, dimensions, event["text"], event.get("top", 0.625), int(event.get("size", 48) * scale), fill=event.get("fill", "#8ed8ff"), outline=int(4 * scale)))
    result.save(destination)
    return boxes


def render():
    metadata = probe(RAW)
    stream = next(item for item in metadata["streams"] if item["codec_type"] == "video")
    dimensions = (stream["width"], stream["height"])
    if dimensions[0] * 16 != dimensions[1] * 9:
        raise ValueError(f"Expected exact native 9:16, got {dimensions}")
    events = json.loads((ROOT / "captions.json").read_text(encoding="utf-8"))
    boundaries = sorted({0.0, 15.583333, 17.166667, 20.0, *(event["start"] for event in events), *(event["end"] for event in events)})
    directory = ROOT / "plates"
    directory.mkdir(exist_ok=True)
    concat = ["ffconcat version 1.0"]
    layouts = []
    for index, (start, end) in enumerate(zip(boundaries, boundaries[1:])):
        destination = directory / f"{index:03d}.png"
        boxes = plate(dimensions, events, (start + end) / 2, destination)
        concat.extend([f"file '{destination.name}'", f"duration {end - start:.6f}"])
        layouts.append({"start": start, "end": end, "ink_bounds": boxes})
    concat.append(f"file '{destination.name}'")
    sequence = directory / "sequence.ffconcat"
    sequence.write_text("\n".join(concat) + "\n", encoding="utf-8")
    run([FFMPEG, "-y", "-v", "error", "-i", RAW, "-f", "concat", "-safe", "0", "-i", sequence, "-filter_complex_threads", "1", "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[video]", "-map", "[video]", "-map", "0:a:0", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-af", "volume=2.5dB", "-c:a", "aac", "-b:a", "192k", "-t", "20", "-movflags", "+faststart", FINAL])
    decode(FINAL)
    final_metadata = probe(FINAL)
    sheets(FINAL, "final")
    save(QA / "layout.json", layouts)
    save(ROOT / "export.json", {"path": FINAL.name, "duration_seconds": float(final_metadata["format"]["duration"]), "dimensions": dimensions, "native_resolution": True, "sha256": hashlib.sha256(FINAL.read_bytes()).hexdigest(), "bytes": FINAL.stat().st_size, "full_decode": "passed", "audio": "Native Higgsfield dialogue, +2.5dB gain, AAC192k; no regenerated words or retiming", "generation_job_id": "2414c18c-42d1-4f93-8a7a-d71f9b03631c", "local_finishing_credits": 0, "qa_coverage": "Full technical decode, automatic full-speech transcript, 40 half-second frames. Continuous normal-speed human audiovisual review not performed."})
    print(FINAL, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["inspect", "render"])
    arguments = parser.parse_args()
    if arguments.action == "inspect":
        inspect()
    else:
        render()


if __name__ == "__main__":
    main()
