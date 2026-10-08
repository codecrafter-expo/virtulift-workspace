"""Search-only probe: print candidate slugs so queries can be judged before download."""
import pathlib
import requests

ENV = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\atkins-doc\.env")
KEY = next(l.split("=", 1)[1].strip().strip('"').strip("'")
           for l in ENV.read_text(encoding="utf-8", errors="ignore").splitlines()
           if l.strip().startswith("PEXELS_API_KEY"))

QUERIES = [
    "cigarette smoking",
    "smoking man cigarette",
    "ashtray cigarette",
    "person sleeping bed night insomnia",
    "doctor stethoscope consultation",
    "nurse measuring patient blood pressure arm",
    "hospital doctor talking patient",
]

for q in QUERIES:
    r = requests.get("https://api.pexels.com/videos/search",
                     headers={"Authorization": KEY},
                     params={"query": q, "orientation": "portrait", "per_page": 5},
                     timeout=60)
    print(f"\n=== {q}  [{r.status_code}]")
    for v in r.json().get("videos", []):
        slug = v["url"].rstrip("/").split("/")[-1]
        print(f"   {v['id']:>9}  {v.get('duration')}s  {v['height']}p  {slug}")
