"""Download lululemon PDP images per variant, from manifest.json.

Python urllib hangs on this machine against images.lululemon.com, so the
actual transfer is done by `curl --parallel`; Python builds the job list,
verifies every file (exists, >=3KB, JPEG magic), and writes index.csv +
download_report.json. Idempotent: valid existing files are not re-fetched.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MIN_BYTES = 3000
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def kebab(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")


def build_jobs(manifest):
    jobs = []  # dicts: product, variant, url, path (Path)
    for p in manifest["products"]:
        pdir = ROOT / p["folder"]
        seen_swatch = set()
        for vs in p["variant_sets"]:
            sc = vs["style_color_id"]
            style = sc.split("-")[0]
            base = sc.replace("-", "_")
            vdir = pdir / f"{vs['color_code']}-{kebab(vs['color_name'])}--{style}"
            for i in range(1, vs["image_count"] + 1):
                name = f"{base}_{i}"
                jobs.append({"product": p["product_id"], "variant": sc,
                             "url": manifest["image_url_template"].format(image_name=name),
                             "path": vdir / f"{name}.jpg"})
            if vs["color_code"] not in seen_swatch:
                seen_swatch.add(vs["color_code"])
                jobs.append({"product": p["product_id"], "variant": "swatch:" + vs["color_code"],
                             "url": manifest["swatch_url_template"].format(color_code=vs["color_code"]),
                             "path": pdir / "_swatches" / f"{vs['color_code']}-{kebab(vs['color_name'])}.jpg",
                             "min": 400})  # solid-color chips are ~1KB
    return jobs


def valid(path, min_bytes=MIN_BYTES):
    try:
        if path.stat().st_size < min_bytes:
            return False
        with open(path, "rb") as f:
            return f.read(2) == b"\xff\xd8"
    except OSError:
        return False


def main():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    jobs = build_jobs(manifest)

    for attempt in (1, 2):
        todo = [j for j in jobs if not valid(j["path"], j.get("min", MIN_BYTES))]
        if not todo:
            break
        cfg_lines = []
        for j in todo:
            j["path"].parent.mkdir(parents=True, exist_ok=True)
            cfg_lines.append(f'url = "{j["url"]}"\noutput = "{j["path"].as_posix()}"')
        cfg = ROOT / "jobs.curl"
        cfg.write_text("\n".join(cfg_lines), encoding="utf-8")
        print(f"attempt {attempt}: fetching {len(todo)} files via curl --parallel")
        # No browser UA and an explicit JPEG-only Accept: Scene7 "Smart Imaging"
        # otherwise serves WebP/AVIF to browser-looking clients despite fmt=jpeg.
        subprocess.run(
            ["curl", "--parallel", "--parallel-max", "4", "--retry", "3",
             "--retry-delay", "1", "--max-time", "60", "-sS",
             "-H", "Accept: image/jpeg",
             "-e", "https://shop.lululemon.com/", "-K", str(cfg)],
            cwd=ROOT, timeout=1200,
        )

    results = []
    for j in jobs:
        ok = valid(j["path"], j.get("min", MIN_BYTES))
        size = j["path"].stat().st_size if j["path"].exists() else 0
        results.append({"product": j["product"], "variant": j["variant"], "url": j["url"],
                        "path": j["path"].relative_to(ROOT).as_posix(),
                        "bytes": size, "status": "ok" if ok else "failed"})

    results.sort(key=lambda r: r["path"])
    with open(ROOT / "index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["product", "variant", "url", "path", "bytes", "status"])
        w.writeheader()
        w.writerows(results)

    failed = [r for r in results if r["status"] == "failed"]
    report = {"total_files": len(results), "ok": len(results) - len(failed),
              "failed": len(failed), "failures": failed,
              "total_mb": round(sum(r["bytes"] for r in results) / 1048576, 1)}
    (ROOT / "download_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "failures"}))
    if failed:
        print("FAILED:", *[f["path"] for f in failed], sep="\n  ")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
