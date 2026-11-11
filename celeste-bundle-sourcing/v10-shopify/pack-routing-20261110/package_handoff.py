"""Package only explicit public-source/code/mapping artifacts; exclude raw browser data."""
import hashlib
import json
from pathlib import Path
import re
import zipfile
from validate_handoff import main as validate

ROOT = Path(__file__).resolve().parent
ROOT_FILES = [
    'README.md', 'QA.md', 'CLAUDE-INSTALL-PROMPT.md', 'ARCHITECTURE.md',
    'V10-AMAZON-PACK-MAP.xlsx', 'SIZE-SPECIFIC-MAPPING.csv', 'BUNDLE-OVERVIEW.csv',
    'AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv', 'mapping.json', 'routing-disabled.json',
    'build_pack_map.py', 'validate_handoff.py', 'package_handoff.py', 'inspect_live_cart.py',
]
SOURCE_FILES = [
    'research/leafigure-two-pack.json', 'research/leafigure-two-pack.md',
    'research/four-six.json', 'research/four-six.md',
    'live-cart-reference/live-inspection.json',
    'live-cart-reference/cart-images.json', 'live-cart-reference/pair-images.json',
    'live-cart-reference/admin-assets/sb-cart.js',
    'live-cart-reference/admin-assets/sb-cart.css',
    'live-cart-reference/admin-assets/clx-v10-cart.js',
    'live-cart-reference/theme-source/assets/clx-v10-offers.js',
    'live-cart-reference/theme-source/snippets/clx-v10-source-part-2.liquid',
    'live-cart-reference/theme-source/sections/clx-square-pdp-v10.liquid',
    'live-cart-reference/live-v10-mobile.png',
]
SOURCE_FILES += [f'live-cart-reference/live-cart-{width}-tier-{tier}.png'
                 for width in (393, 1440) for tier in (1, 2, 3)]

def main():
    validate()
    files = [ROOT / n for n in ROOT_FILES + SOURCE_FILES]
    for folder, suffixes in [('shopify', {'.json'}), ('staged', {'.mjs', '.md'}),
                             ('staged-ui', {'.js', '.mjs', '.css', '.json', '.py', '.md'}),
                             ('staged-cart', {'.js', '.mjs', '.json', '.py', '.md'})]:
        files += [p for p in (ROOT / folder).iterdir() if p.is_file() and p.suffix in suffixes]
    for folder in ('staged-ui', 'staged-cart'):
        manifest = json.loads((ROOT/folder/'build/manifest.json').read_text())
        files += [ROOT/folder/'build'/n for n in manifest['files']]
        files.append(ROOT/folder/'build/manifest.json')
    files = sorted(set(files))
    secret = re.compile(rb'(?:shpat_[A-Za-z0-9]{12,}|shpss_[A-Za-z0-9]{12,}|ghp_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')
    for p in files:
        assert p.is_file(), p
        assert not re.search(r'(^\.env|\.pem$|\.key$|token.*\.json$|^credentials.*\.json$)', p.name, re.I), p
        assert not secret.search(p.read_bytes()), f'Secret-like content in {p.name}'
    sums = ROOT/'SHA256SUMS.txt'
    sums.write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}\n' for p in files), encoding='utf-8')
    files.append(sums)
    archive = ROOT/'V10-FIXED-PACK-HANDOFF.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, 'V10-fixed-pack-handoff/'+p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
    stage = files + [archive, ROOT/'package-files.txt']
    (ROOT/'package-files.txt').write_text(''.join(str(p.relative_to(ROOT)).replace('\\','/')+'\n' for p in stage), encoding='utf-8')
    print(json.dumps({'zip': str(archive), 'files': len(files), 'bytes': archive.stat().st_size, 'secretScan': 'passed'}))

if __name__ == '__main__':
    main()
