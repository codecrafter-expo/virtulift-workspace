import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
DRAFTS = ROOT / "drafts"
FFMPEG = Path(r"C:\Users\keita\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")
FFPROBE = FFMPEG.with_name("ffprobe.exe")
REGULAR = "C:/Windows/Fonts/arial.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"


def run(arguments):
    return subprocess.run([str(value) for value in arguments], check=True, capture_output=True, text=True)


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def probe(path):
    return json.loads(run([FFPROBE, "-v", "error", "-show_format", "-show_streams", "-of", "json", path]).stdout)


def decode(path):
    result = run([FFMPEG, "-v", "error", "-i", path, "-f", "null", "-"])
    if result.stderr.strip():
        raise RuntimeError(result.stderr)


def contact_sheet(path, key, suffix):
    directory = DRAFTS / "qa" / (key + "-" + suffix)
    directory.mkdir(parents=True, exist_ok=True)
    timestamps = [0.1, 1.2, 2.3, 3.4, 4.5, 5.6, 6.7, 7.8, 8.9, 10.0, 11.1, 12.2, 13.3, 14.2, 14.8]
    sheet = Image.new("RGB", (1000, 4 * 470), "#e9e4dc")
    drawing = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(REGULAR, 17)
    for index, timestamp in enumerate(timestamps):
        frame = directory / f"frame-{index:02d}.jpg"
        run([FFMPEG, "-y", "-v", "error", "-ss", str(timestamp), "-i", path, "-frames:v", "1", "-q:v", "2", frame])
        with Image.open(frame) as original:
            picture = original.convert("RGB")
            picture.thumbnail((240, 430))
            horizontal = index % 4 * 250
            vertical = index // 4 * 470
            sheet.paste(picture, (horizontal + (250 - picture.width) // 2, vertical + 31))
            drawing.text((horizontal + 8, vertical + 6), f"{key.upper()} / {timestamp:.1f}s", font=font, fill="#191919")
    output = DRAFTS / "qa" / f"{key}-{suffix}-contact.jpg"
    sheet.save(output, quality=94)
    return output


def inspect(specifications, transcribe):
    model = None
    if transcribe:
        from faster_whisper import WhisperModel
        model = WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True)
    for specification in specifications:
        key = specification["key"]
        source = DRAFTS / "raw" / (key + ".mp4")
        metadata = probe(source)
        decode(source)
        save_json(DRAFTS / "qa" / (key + "-probe.json"), metadata)
        print(contact_sheet(source, key, "raw"), flush=True)
        if model:
            segments, information = model.transcribe(str(source), language="en", beam_size=3, word_timestamps=True, vad_filter=False)
            transcript = []
            for segment in segments:
                transcript.append({"start": segment.start, "end": segment.end, "text": segment.text, "words": [{"start": word.start, "end": word.end, "word": word.word, "probability": word.probability} for word in segment.words or []]})
            save_json(DRAFTS / "qa" / (key + "-asr.json"), {"method": "Local faster-whisper base.en; automatic transcript, not human listening", "segments": transcript})
            print(key + ": " + " ".join(segment["text"].strip() for segment in transcript), flush=True)


def wrap_text(drawing, text, font, width):
    lines = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = (current + " " + word).strip()
            if current and drawing.textlength(candidate, font=font) > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        lines.append(current)
    return lines


def make_plate(event, dimensions, destination):
    width, height = dimensions
    scale = width / 480
    plate = Image.new("RGBA", dimensions, (0, 0, 0, 0))
    drawing = ImageDraw.Draw(plate)
    style = event.get("style", "caption")
    text_size = int(event.get("size", 24 if style == "caption" else 30) * scale)
    font = ImageFont.truetype(BOLD if style != "caption" else REGULAR, text_size)
    horizontal = int(width * event.get("x", 0.065))
    vertical = int(height * event.get("y", 0.72 if style == "caption" else 0.13))
    max_width = int(width * event.get("width", 0.79))
    padding = int(12 * scale)
    lines = wrap_text(drawing, event["text"], font, max_width - padding * 2)
    line_height = int(text_size * 1.18)
    box_width = int(max(drawing.textlength(line, font=font) for line in lines)) + padding * 2
    box_height = line_height * len(lines) + padding * 2
    background = (20, 20, 20, 236) if style == "caption" else (247, 243, 236, 247)
    foreground = "#ffffff" if style == "caption" else "#181818"
    drawing.rounded_rectangle((horizontal, vertical, horizontal + box_width, vertical + box_height), radius=int(5 * scale), fill=background)
    if style != "caption":
        drawing.rectangle((horizontal, vertical, horizontal + int(4 * scale), vertical + box_height), fill="#a3513e")
    for index, line in enumerate(lines):
        drawing.text((horizontal + padding, vertical + padding + index * line_height - int(2 * scale)), line, font=font, fill=foreground)
    plate.save(destination)


def render(specifications):
    edits = json.loads((ROOT / "DRAFT-EDITS.json").read_text(encoding="utf-8"))
    receipts = []
    for specification in specifications:
        key = specification["key"]
        source = DRAFTS / "raw" / (key + ".mp4")
        destination = DRAFTS / specification["filename"]
        metadata = probe(source)
        video_stream = next(stream for stream in metadata["streams"] if stream["codec_type"] == "video")
        dimensions = (video_stream["width"], video_stream["height"])
        directory = DRAFTS / "plates" / key
        directory.mkdir(parents=True, exist_ok=True)
        commands = [FFMPEG, "-y", "-v", "error", "-i", source]
        filters = []
        previous = "0:v"
        for index, event in enumerate(edits[key]):
            plate = directory / f"{index:02d}.png"
            make_plate(event, dimensions, plate)
            commands.extend(["-loop", "1", "-i", plate])
            current = f"stage{index}"
            filters.append(f"[{previous}][{index + 1}:v]overlay=0:0:enable='gte(t,{event['start']})*lt(t,{event['end']})'[{current}]")
            previous = current
        commands.extend(["-filter_complex_threads", "1", "-filter_complex", ";".join(filters), "-map", f"[{previous}]", "-map", "0:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", "15", "-movflags", "+faststart", destination])
        run(commands)
        decode(destination)
        final_metadata = probe(destination)
        contact_sheet(destination, key, "final")
        receipts.append({"key": key, "path": str(destination.relative_to(ROOT)), "source_resolution": list(dimensions), "duration_seconds": float(final_metadata["format"]["duration"]), "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(), "bytes": destination.stat().st_size, "full_decode": "passed", "audio": "native provider voiceover retained; see QA limitations", "generation_credits_for_local_editing": 0})
        print(destination, flush=True)
    save_json(ROOT / "DRAFT-EXPORTS.json", receipts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["inspect", "render"])
    parser.add_argument("--transcribe", action="store_true")
    parser.add_argument("--key", choices=["a", "b", "c"])
    arguments = parser.parse_args()
    specifications = json.loads((ROOT / "DRAFT-REQUESTS.json").read_text(encoding="utf-8"))
    if arguments.key:
        specifications = [item for item in specifications if item["key"] == arguments.key]
    if arguments.action == "inspect":
        inspect(specifications, arguments.transcribe)
    else:
        render(specifications)


if __name__ == "__main__":
    main()
