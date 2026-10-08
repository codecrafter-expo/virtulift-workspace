"""Replace the two mismatched slots by explicit Pexels ID, and probe for a
better 'family history' visual."""
import json
import pathlib
import requests

PROJ = pathlib.Path(__file__).parent
ENV = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\atkins-doc\.env")
KEY = next(l.split("=", 1)[1].strip().strip('"').strip("'")
           for l in ENV.read_text(encoding="utf-8", errors="ignore").splitlines()
           if l.strip().startswith("PEXELS_API_KEY"))
H = {"Authorization": KEY}

# probe first
for q in ["grandfather grandson family generations",
          "elderly couple hands together",
          "family portrait multi generation"]:
    r = requests.get("https://api.pexels.com/videos/search", headers=H,
                     params={"query": q, "orientation": "portrait", "per_page": 5},
                     timeout=60)
    print(f"\n=== {q}")
    for v in r.json().get("videos", []):
        print(f"   {v['id']:>9} {v.get('duration')}s {v['height']}p "
              f"{v['url'].rstrip('/').split('/')[-1]}")

BY_ID = {"r7_smoking": 10273281, "pivot": 26604015}

sources = json.loads((PROJ / "sources.json").read_text(encoding="utf-8"))
by_slot = {s["slot"]: s for s in sources}

for slot, vid in BY_ID.items():
    v = requests.get(f"https://api.pexels.com/videos/videos/{vid}",
                     headers=H, timeout=60).json()
    files = [f for f in v["video_files"] if f.get("height")]
    files.sort(key=lambda f: abs(f["height"] - 1920))
    src = files[0]
    dest = PROJ / "clips" / f"{slot}.mp4"
    with requests.get(src["link"], stream=True, timeout=300) as dl:
        dl.raise_for_status()
        with open(dest, "wb") as fh:
            for c in dl.iter_content(1 << 16):
                fh.write(c)
    by_slot[slot] = {
        "slot": slot, "query": f"explicit id {vid}", "pexels_id": v["id"],
        "page": v["url"], "author": v["user"]["name"],
        "author_url": v["user"]["url"],
        "res": f'{src["width"]}x{src["height"]}', "duration_s": v.get("duration"),
    }
    print(f"\n[{slot}] -> {src['width']}x{src['height']} {v['url']}")

(PROJ / "sources.json").write_text(
    json.dumps(list(by_slot.values()), indent=2), encoding="utf-8")
