import json, io, os, sys, time, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

MAN, DEST = sys.argv[1], sys.argv[2]
os.makedirs(DEST, exist_ok=True)
man = json.load(io.open(MAN, encoding='utf-8'))
lock = threading.Lock()
done = {'ok': 0, 'skip': 0, 'fail': 0, 'bytes': 0}
fails = []

def fetch(rec):
    path = os.path.join(DEST, rec['filename'])
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        with lock: done['skip'] += 1
        return
    tmp = path + '.part'
    for attempt in range(4):
        try:
            req = urllib.request.Request(rec['download_url'], headers={'User-Agent': 'curl/8'})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
                n = 0
                while True:
                    chunk = r.read(1 << 18)
                    if not chunk: break
                    f.write(chunk); n += len(chunk)
            if n < 10000: raise IOError(f'too small {n}')
            os.replace(tmp, path)
            with lock:
                done['ok'] += 1; done['bytes'] += n
                if done['ok'] % 25 == 0:
                    print(f"  {done['ok']} ok / {done['fail']} fail / {done['bytes']/1e9:.2f} GB", flush=True)
            return
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20 * (attempt + 1)); continue
            last = f'HTTP {e.code}'
            if e.code in (403, 404): break
        except Exception as e:
            last = repr(e)[:120]
        time.sleep(3 * (attempt + 1))
    try: os.remove(tmp)
    except OSError: pass
    with lock:
        done['fail'] += 1; fails.append({'ad_id': rec['ad_id'], 'media_id': rec['media_id'], 'error': locals().get('last', 'unknown')})

t0 = time.time()
with ThreadPoolExecutor(max_workers=5) as ex:
    list(ex.map(fetch, man))
print(f"DONE ok={done['ok']} skip={done['skip']} fail={done['fail']} size={done['bytes']/1e9:.2f}GB in {time.time()-t0:.0f}s")
if fails:
    json.dump(fails, io.open(os.path.join(os.path.dirname(MAN), 'download-failures.json'), 'w'), indent=1)
    print('failures written'); print(json.dumps(fails[:5], indent=1))
