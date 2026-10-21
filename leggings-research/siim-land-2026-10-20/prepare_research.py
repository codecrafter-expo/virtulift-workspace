import concurrent.futures
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
REFERENCES = ROOT / "references"
SHEETS = ROOT / "review-sheets"
FFMPEG = Path(r"C:\Users\keita\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.2-full_build\bin\ffmpeg.exe")
YOUTUBE_ORDER = ["I6V-ojxUDg4", "Y65Vb41k43M", "iIE7EJMl-oY", "7kMi8JlAHfc", "vaekK1TuIik", "64SkAkuAHn4", "jsRQGUzu66o", "nHLEOCSpOos", "0DxCh_4smi0", "Bqn8BNcEsLM"]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)"}
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)


def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def download(task):
    destination = ROOT / task["path"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = {key: value for key, value in task.items() if key != "url"}
    try:
        if not destination.exists():
            response = requests.get(task["url"], headers=HEADERS, timeout=(10, 20))
            response.raise_for_status()
            temporary = destination.with_suffix(destination.suffix + ".part")
            temporary.write_bytes(response.content)
            with Image.open(temporary) as picture:
                picture.verify()
            temporary.replace(destination)
        with Image.open(destination) as picture:
            result["dimensions"] = list(picture.size)
        result.update(status="downloaded", bytes=destination.stat().st_size, sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    except Exception as error:
        result.update(status="failed", error=str(error).split(" for url:")[0])
    return result


def contact_sheet(paths, destination, labels=None, columns=5, cell_width=300, cell_height=405):
    canvas = Image.new("RGB", (columns * cell_width, ((len(paths) + columns - 1) // columns) * cell_height), "#e4e4e4")
    drawing = ImageDraw.Draw(canvas)
    for index, path in enumerate(paths):
        with Image.open(path) as source:
            picture = source.convert("RGB")
            picture.thumbnail((cell_width - 12, cell_height - 36))
            horizontal = (index % columns) * cell_width
            vertical = (index // columns) * cell_height
            canvas.paste(picture, (horizontal + (cell_width - picture.width) // 2, vertical + 30))
            drawing.text((horizontal + 8, vertical + 5), labels[index] if labels else path.name[:30], font=FONT, fill="black")
    canvas.save(destination)


def clean_captions(path):
    captions = []
    for block in path.read_text(encoding="utf-8").split("\n\n"):
        lines = block.splitlines()
        timing = next((index for index, line in enumerate(lines) if " --> " in line), None)
        if timing is None:
            continue
        for line in lines[timing + 1:]:
            content = html.unescape(re.sub(r"<[^>]*>", "", line)).strip()
            if content and (not captions or captions[-1] != content):
                captions.append(content)
    return "\n".join(captions)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    SHEETS.mkdir(exist_ok=True)
    tasks = []
    instagram = json.loads((EVIDENCE / "instagram-reference-urls.json").read_text(encoding="utf-8"))
    for post in instagram:
        for index, url in enumerate(post["urls"], 1):
            tasks.append({"source": f"https://www.instagram.com/siimland/p/{post['code']}/", "code": post["code"], "slide": index, "url": url, "path": f"references/instagram/{post['code']}/{index:02d}.webp"})
    product = json.loads((EVIDENCE / "product-media.json").read_text(encoding="utf-8"))
    seen = set()
    for entry in product:
        if entry["alt"].startswith("Black -") and entry["src"] not in seen:
            seen.add(entry["src"])
            tasks.append({"source": "https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0", "code": "product-black", "label": entry["alt"], "url": entry["src"], "path": f"references/product/black-{len(seen):02d}.png"})
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        receipts = list(executor.map(download, tasks))
    save_json(ROOT / "download-manifest.json", receipts)
    ranked = json.loads((EVIDENCE / "instagram-ranked.json").read_text(encoding="utf-8"))
    cleaned_ranked = []
    for rank, row in enumerate(ranked, 1):
        code = row["url"].split("/p/")[1].split("/")[0]
        selected = rank <= 10
        cleaned_ranked.append({"sample_rank": rank, "url": row["url"], "code": code, "comments_display": row["commentsDisplay"], "comments_numeric_approx": row["comments"], "reposts_display": row["reposts"], "selected": selected})
        if selected:
            images = [ROOT / receipt["path"] for receipt in receipts if receipt["code"] == code and receipt["status"] == "downloaded"]
            if images:
                contact_sheet(images, SHEETS / f"instagram-{rank:02d}-{code}.jpg", [f"{code} / {number}" for number in range(1, len(images) + 1)])
    save_json(ROOT / "instagram-sample.json", cleaned_ranked)
    youtube = []
    for rank, code in enumerate(YOUTUBE_ORDER, 1):
        source = REFERENCES / "youtube" / f"{code}.mp4"
        metadata = json.loads(source.with_suffix(".info.json").read_text(encoding="utf-8"))
        caption = source.with_suffix(".en.vtt")
        if caption.exists():
            caption.with_suffix(".txt").write_text(clean_captions(caption), encoding="utf-8")
        duration = metadata["duration"]
        moments = [0.1, 2, 5, 10, duration / 2, max(0, duration - 2)]
        frames = []
        for index, moment in enumerate(moments):
            frame = SHEETS / f"{code}-{index}.jpg"
            subprocess.run([str(FFMPEG), "-v", "error", "-y", "-ss", str(moment), "-i", str(source), "-frames:v", "1", "-vf", "scale=360:-2", str(frame)], check=True)
            frames.append(frame)
        contact_sheet(frames, SHEETS / f"youtube-{rank:02d}-{code}.jpg", [f"{code} / {moment:.1f}s" for moment in moments], columns=6, cell_width=250, cell_height=460)
        youtube.append({"rank": rank, "id": code, "url": f"https://www.youtube.com/shorts/{code}", "title": metadata["title"], "views": metadata.get("view_count"), "likes": metadata.get("like_count"), "comments": metadata.get("comment_count"), "upload_date": metadata.get("upload_date"), "duration_seconds": duration, "reference_path": str(source.relative_to(ROOT)).replace("\\", "/"), "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "auto_captions_available": caption.exists()})
    save_json(ROOT / "youtube-top10.json", youtube)
    print(json.dumps({"youtube_copies": len(youtube), "image_downloads": sum(receipt["status"] == "downloaded" for receipt in receipts), "failed_images": [receipt for receipt in receipts if receipt["status"] == "failed"], "instagram_posts": len(instagram)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
