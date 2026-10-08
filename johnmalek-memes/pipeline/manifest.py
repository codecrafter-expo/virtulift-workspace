import gdown, json, collections, os

URL = 'https://drive.google.com/drive/folders/1igqfZMD1Is0NCmEupQpfMT7Ot70r5Zq0'
files = gdown.download_folder(URL, skip_download=True, quiet=True, use_cookies=False) or []
rows = [{'id': f.id, 'path': f.path} for f in files]
json.dump(rows, open('manifest.json', 'w'), indent=1)

print('TOTAL ENTRIES', len(rows))
byfolder = collections.Counter()
byext = collections.Counter()
vids_by_folder = collections.defaultdict(list)
VIDEO = {'.MP4', '.MOV', '.MTS', '.AVI', '.M4V'}

for r in rows:
    p = r['path'].replace(os.sep, '/').replace('\\', '/')
    parts = p.split('/')
    folder = '/'.join(parts[:-1]) or '(root)'
    name = parts[-1]
    ext = os.path.splitext(name)[1].upper()
    byfolder[folder] += 1
    byext[ext] += 1
    if ext in VIDEO:
        vids_by_folder[folder].append((r['id'], name))

print('\n--- FOLDERS (all entries / video-only) ---')
for k, v in byfolder.most_common():
    print('%5d  %4d vid  %s' % (v, len(vids_by_folder.get(k, [])), k))

print('\n--- EXTENSIONS ---')
for k, v in byext.most_common():
    print('%5d  %s' % (v, k or '(none)'))

tot_vid = sum(len(v) for v in vids_by_folder.values())
print('\nTOTAL VIDEO FILES', tot_vid)
json.dump({k: v for k, v in vids_by_folder.items()}, open('videos.json', 'w'), indent=1)
