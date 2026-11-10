from pathlib import Path
import hashlib
import json
import re
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
build = json.loads((ROOT / 'build-manifest.json').read_text(encoding='utf-8'))
remote = json.loads((HERE / 'remote-state.json').read_text(encoding='utf-8-sig'))
remote_files = {f['filename']: f['checksumMd5'] for f in remote['draft']['files']['nodes']}
assert remote['live']['role'] == 'MAIN'
assert remote['live']['files']['nodes'] == []
assert remote['product']['status'] == 'DRAFT'
files = []
secret = re.compile(rb'shpat_[A-Za-z0-9]+|gh[pousr]_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----')
for name, expected in sorted(build['files'].items()):
    assert 'v10' in name and not Path(name).is_absolute()
    data = (ROOT / 'after' / name).read_bytes()
    md5 = hashlib.md5(data).hexdigest()
    assert md5 == expected['md5'] == remote_files[name], name
    assert not secret.search(data), name
    files.append({'filename': name, 'bytes': len(data), 'md5': md5,
                  'sha256': hashlib.sha256(data).hexdigest()})
shared = ROOT / 'cart-validation/after/sb-cart.js'
data = shared.read_bytes()
md5 = hashlib.md5(data).hexdigest()
assert md5 == remote_files['assets/sb-cart.js']
assert not secret.search(data)
files.append({'filename': 'assets/sb-cart.js', 'bytes': len(data), 'md5': md5,
              'sha256': hashlib.sha256(data).hexdigest(),
              'shared_asset': True, 'scope': 'V10 whole-bundle removal only'})
assert len(files) == len(remote_files) == 28
manifest = {'created_on': '2026-11-10', 'purpose': 'manual V10-only transfer; not a full theme',
            'source_theme_id': '147038044211', 'target_theme_id': '146022301747',
            'product_id': '8057659490355', 'template_suffix': 'square-hero-v10',
            'live_transfer_completed': False, 'files': files}
(HERE / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
with zipfile.ZipFile(HERE / 'v10-files-only.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
    for f in files:
        source = shared if f['filename'] == 'assets/sb-cart.js' else ROOT / 'after' / f['filename']
        archive.write(source, 'theme-files/' + f['filename'])
    for name in ['README.md', 'manifest.json']:
        archive.write(HERE / name, name)
with zipfile.ZipFile(HERE / 'v10-files-only.zip') as archive:
    assert archive.testzip() is None
    assert len(archive.namelist()) == 30
print(json.dumps({'theme_files': len(files), 'draft_hashes_match': True,
                  'secret_scan': 'passed', 'zip_bytes': (HERE / 'v10-files-only.zip').stat().st_size}))
