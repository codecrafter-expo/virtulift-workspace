"""Bounded, variety-first downloader for the John Malek B-roll subset.

Round-robins across target folders so we get breadth, not 60 clips of one room.
Aborts any single file that exceeds PER_FILE_CAP mid-stream, and stops entirely
at TOTAL_BUDGET so this can never run away on 4K Sony files.
"""
import json, os, re, sys, requests

OUT = 'src'
PER_FILE_CAP = 350 * 1024 * 1024      # skip anything bigger than this
TOTAL_BUDGET = 5 * 1024 * 1024 * 1024  # hard stop
PER_FOLDER_MAX = 14                    # breadth over depth

TARGETS = [
    'B Roll/Penthouse B Roll',
    'B Roll/Lambo Huracan B Roll',
    'B Roll/Lambo Urus B Roll (More In Vlog 1)',
    'B Roll/Porche B-Roll',
    'B Roll/Sphere Footage Folder',
    'B Roll/Hotel B Roll',
    'B Roll/UFC B Roll',
    'B Roll/Spa B Roll',
    'B Roll/Beach B Roll',
    'B Roll/Ryan Garcia Broll',
    'B Roll/Rolls Royce B-Roll & Photos',
    'B Roll/Vegas New B Roll',
    'B Roll/Las Vegas Broll',
    'B Roll/Miami B Roll',
    'B Roll/Japan B Roll',
    'B Roll/Thailand B Roll',
    'B Roll/Colombia B Roll',
    'B Roll/2 Years Of B Roll',
]

VIDEO = ('.mp4', '.mov')


def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')


def stream_download(sess, fid, dest):
    """Returns bytes written, or -1 if skipped (too big / not a file)."""
    url = 'https://drive.google.com/uc?export=download&id=' + fid
    r = sess.get(url, stream=True, timeout=60)
    ctype = r.headers.get('Content-Type', '')
    if 'text/html' in ctype:
        # Large-file confirm interstitial: pull the confirm token and retry once.
        body = r.text
        r.close()
        m = re.search(r'name="confirm"\s+value="([^"]+)"', body) or \
            re.search(r'confirm=([0-9A-Za-z_-]+)', body)
        if not m:
            return -1
        r = sess.get(url + '&confirm=' + m.group(1), stream=True, timeout=60)
        if 'text/html' in r.headers.get('Content-Type', ''):
            r.close()
            return -1

    clen = r.headers.get('Content-Length')
    if clen and int(clen) > PER_FILE_CAP:
        r.close()
        return -1

    n = 0
    with open(dest, 'wb') as fh:
        for chunk in r.iter_content(1 << 20):
            if not chunk:
                continue
            n += len(chunk)
            if n > PER_FILE_CAP:          # unknown-length runaway
                r.close()
                fh.close()
                os.remove(dest)
                return -1
            fh.write(chunk)
    r.close()
    return n


def main():
    vids = json.load(open('videos.json'))
    os.makedirs(OUT, exist_ok=True)

    # Build round-robin queue: one file per folder per pass.
    queues = []
    for t in TARGETS:
        fs = [(fid, nm) for fid, nm in vids.get(t, [])
              if nm.lower().endswith(VIDEO)][:PER_FOLDER_MAX]
        if fs:
            queues.append((t, fs))

    order = []
    depth = max(len(f) for _, f in queues)
    for i in range(depth):
        for t, fs in queues:
            if i < len(fs):
                order.append((t, fs[i][0], fs[i][1]))

    print('QUEUED %d files across %d folders' % (len(order), len(queues)))
    sess = requests.Session()
    total = 0
    log = []
    for idx, (folder, fid, name) in enumerate(order):
        if total >= TOTAL_BUDGET:
            print('BUDGET REACHED, stopping')
            break
        ext = os.path.splitext(name)[1].lower()
        dest = os.path.join(OUT, '%s__%s%s' % (slug(folder), slug(os.path.splitext(name)[0]), ext))
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            total += os.path.getsize(dest)
            continue
        try:
            n = stream_download(sess, fid, dest)
        except Exception as e:
            print('  ERR', name, type(e).__name__)
            if os.path.exists(dest):
                os.remove(dest)
            continue
        if n < 0:
            print('  skip(too big/blocked)', folder, name)
            continue
        total += n
        log.append({'folder': folder, 'id': fid, 'name': name,
                    'file': dest, 'bytes': n})
        print('  ok %6.1fMB  %s | %s  [total %.2fGB]' %
              (n / 1048576, folder, name, total / 1073741824))
        json.dump(log, open('downloaded.json', 'w'), indent=1)

    json.dump(log, open('downloaded.json', 'w'), indent=1)
    print('\nDOWNLOADED %d files, %.2f GB' % (len(log), total / 1073741824))


if __name__ == '__main__':
    main()
