"""Drive downloader that actually handles the virus-scan interstitial.

fetch.py / fetch2.py silently skipped 47 files because Google serves a
"Virus scan warning" page for large files, and my old regex looked for
`name="confirm" value="..."` in the legacy shape. The real page is a form:

    <form id="download-form" action="https://drive.usercontent.google.com/download" method="get">
      <input type="hidden" name="id"      value="...">
      <input type="hidden" name="export"  value="download">
      <input type="hidden" name="confirm" value="t">
      <input type="hidden" name="uuid"    value="...">

So: parse the form, resubmit to drive.usercontent.google.com. Everything that
looked like a size problem was actually this.
"""
import json, os, re, sys, requests

OUT = 'src2'
PER_FILE_CAP = 900 * 1024 * 1024
TOTAL_BUDGET = 9 * 1024 * 1024 * 1024

# A-side (students/campus) is the gap -- weight it heavily.
TARGETS = [
    ('Cal State Northridge (Vlog 8)/Short Form Videos', 30),
    ('Giveaway College June (Short Form)', 30),
    ('September Vlog 1 (Downtown LA _ High School)', 22),
    ('Cal State Northridge (Vlog 8)', 18),
    ('February (Matcha) Vlog 7/Girls And Dad', 16),
    ('B Roll/Rolls Royce B-Roll & Photos', 14),
]
VIDEO = ('.mp4', '.mov')
FORM_ACTION = 'https://drive.usercontent.google.com/download'


def slug(s):
    return re.sub(r'[^A-Za-z0-9]+', '_', s).strip('_')


def fetch(sess, fid, dest):
    """-1 = skipped/failed, else bytes written."""
    r = sess.get('https://drive.google.com/uc?export=download&id=' + fid,
                 stream=True, timeout=90)

    if 'text/html' in r.headers.get('Content-Type', ''):
        body = r.text
        r.close()
        fields = dict(re.findall(
            r'<input type="hidden" name="([^"]+)" value="([^"]*)">', body))
        if 'id' not in fields:
            fields['id'] = fid
        fields.setdefault('export', 'download')
        fields.setdefault('confirm', 't')
        if 'uuid' not in fields and 'confirm' not in fields:
            return -1
        r = sess.get(FORM_ACTION, params=fields, stream=True, timeout=90)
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
            if n > PER_FILE_CAP:
                r.close(); fh.close(); os.remove(dest); return -1
            fh.write(chunk)
    r.close()
    if n < 40000:                      # too small to be real video
        os.remove(dest)
        return -1
    return n


def main():
    vids = json.load(open('videos.json'))
    os.makedirs(OUT, exist_ok=True)
    prev = []
    if os.path.exists('downloaded2.json'):
        prev = json.load(open('downloaded2.json'))
    have = {r['name'] for r in prev}

    queues = []
    for folder, cap in TARGETS:
        fs = [(fid, nm) for fid, nm in vids.get(folder, [])
              if nm.lower().endswith(VIDEO) and nm not in have][:cap]
        if fs:
            queues.append((folder, fs))

    order = []
    for i in range(max((len(f) for _, f in queues), default=0)):
        for folder, fs in queues:
            if i < len(fs):
                order.append((folder, fs[i][0], fs[i][1]))

    print('QUEUED %d files across %d folders' % (len(order), len(queues)))
    sess = requests.Session()
    total = sum(r['bytes'] for r in prev)
    log = list(prev)
    ok = skip = 0
    for folder, fid, name in order:
        if total >= TOTAL_BUDGET:
            print('BUDGET REACHED'); break
        dest = os.path.join(OUT, '%s__%s%s' % (
            slug(folder), slug(os.path.splitext(name)[0]),
            os.path.splitext(name)[1].lower()))
        if os.path.exists(dest) and os.path.getsize(dest) > 40000:
            continue
        try:
            n = fetch(sess, fid, dest)
        except Exception as e:
            print('  ERR %-30s %s' % (name[:30], type(e).__name__))
            if os.path.exists(dest):
                os.remove(dest)
            skip += 1
            continue
        if n < 0:
            print('  skip %-30s %s' % (name[:30], folder[:34]))
            skip += 1
            continue
        total += n; ok += 1
        log.append(dict(folder=folder, id=fid, name=name, file=dest, bytes=n))
        print('  ok %7.1fMB %-40s %s [%.2fGB]' % (
            n / 1048576, folder[:40], name[:24], total / 1073741824))
        json.dump(log, open('downloaded2.json', 'w'), indent=1)

    json.dump(log, open('downloaded2.json', 'w'), indent=1)
    print('\nDONE  new_ok=%d  skipped=%d  total_files=%d  %.2f GB'
          % (ok, skip, len(log), total / 1073741824))


if __name__ == '__main__':
    main()
