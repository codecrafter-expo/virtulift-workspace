"""Upload the prepared callouts to their short-lived Shopify staging targets."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent

def upload(job):
    with open(job['path'], 'rb') as image:
        response = requests.post(job['url'], data={p['name']: p['value'] for p in job['parameters']}, files={'file': (job['filename'], image, 'image/png')}, timeout=120)
    response.raise_for_status()
    print(job['key'], response.status_code, flush=True)
    return {'key': job['key'], 'filename': job['filename'], 'resourceUrl': job['resourceUrl'], 'status': response.status_code}

if __name__ == '__main__':
    jobs = json.loads((ROOT / 'sources/staged-upload.json').read_text(encoding='utf-8'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(upload, jobs))
    (ROOT / 'sources/upload-results.json').write_text(json.dumps(results, indent=2), encoding='utf-8', newline='\n')
