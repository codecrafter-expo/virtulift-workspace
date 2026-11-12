"""Package the current review, exact image outputs and reproducible White recolor."""
from pathlib import Path
import fnmatch
import hashlib
import json
import zipfile

base = Path(__file__).resolve().parent
files = json.loads((base / 'backup-files.json').read_text(encoding='utf-8'))
required = [
    'README.md',
    'ARCHITECTURE.md',
    'CLAUDE-LIVE-DEPLOY-PROMPT.md',
    'REVIEW.html',
    'DEPLOY-FILES.json',
    'after/assets/sb-cart.js',
    'after/assets/sb-cart.css',
    'after/assets/theme.js',
    'after/sections/sb-cart.liquid',
    'after/sections/clx-square-pdp-v10.liquid',
    'after/snippets/sb-bra-pack-config.liquid',
    'catalog/shopify-autods-pack-map.csv',
    'catalog/shopify-pack-metadata.json',
    'catalog/image-coverage.json',
    'catalog/individual-image-urls.json',
    'catalog/individual-image-square-grey-urls.json',
    'polish-review-20261111/image-audit/square-grey-manifest.json',
    'polish-review-20261111/theme-inventory-before.json',
    'polish-review-20261111/theme-inventory-after.json',
    'last-product-tracker.js',
    'cart-return.js',
    'footer-presentation.css',
    'protection.js',
    'protection.css',
    'qa_local.py',
    'qa_footer.py',
    'tests/cart-navigation.cjs',
    'tests/cart-navigation-results.json',
    'tests/protection-behavior.cjs',
    'tests/protection-behavior-results.json',
    'sticky-footer/before/assets__theme.js',
    'manual-recolour.cjs',
    'images/individual/black.png',
    'images/individual/white-manual.png',
    'images/individual/blue.jpg',
    'images/individual/green.png',
    'images/individual/colony-blue.png',
    'images/individual/brown.png',
    'images/individual/grey-matching-pose.png',
    'images/individual/light-grey.png',
    'images/individual/dark-blue.png',
    'images/individual/quetzal-green.png',
    'images/individual/red.png',
    'images/individual/plum-red.png',
    'images/individual/manual-source.png',
    'images/individual/white-garment-mask.svg',
    'images/individual/white-manual-mask.png',
    'images/individual/white-manual-overlay.png',
    'images/individual/white-manual-audit.json',
    'compact-update/STATUS.md',
    'compact-update/qa-local/qa-results.json',
    'single-total-review/README.md',
    'total-compare-review/README.md',
    'shipping-unlocked-review/README.md',
    'protection-review/README.md',
    'polish-review-20261111/README.md',
    'polish-review-20261111/build_pdp_benefits.py',
    'polish-review-20261111/qa_pdp_benefits.py',
]
missing_required = [name for name in required if not (base / name).is_file()]
if missing_required:
    raise FileNotFoundError('Required review files missing: ' + ', '.join(missing_required))

extras = list(required)
for folder, pattern in [
    ('images/individual', 'retry-*.json'),
    ('images/references', '*.jpg'),
    ('images/cart-square-grey', '*.png'),
    ('qa-local', '*.png'),
    ('qa-final', '*.png'),
]:
    extras.extend(p.relative_to(base).as_posix() for p in (base / folder).glob(pattern))

# Include compact/sticky revisions, QA, image-upload evidence and rollback sources.
allowed_extensions = {'.png', '.jpg', '.json', '.html', '.md', '.js', '.cjs', '.css', '.py', '.liquid', '.svg'}
for revision in ('compact-update', 'sticky-footer', 'single-total-review', 'total-compare-review', 'shipping-unlocked-review', 'protection-review', 'polish-review-20261111'):
    extras.extend(
        p.relative_to(base).as_posix()
        for p in (base / revision).rglob('*')
        if p.is_file() and p.suffix.lower() in allowed_extensions and '__pycache__' not in p.parts
    )

excluded = {'images/individual/grey.png', 'images/individual/manual-grid-reference.png'}
deny_names = ('.env', '.env.*', '*.pem', '*.key', '*token*.json', 'credentials*.json')
paths, skipped = [], []
for name in sorted(set(files + extras) - excluded):
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise ValueError('Review path outside package root: ' + name)
    if any(fnmatch.fnmatch(path.name.lower(), pattern) for pattern in deny_names):
        raise ValueError('Refusing possible credential file: ' + name)
    if path.is_file():
        paths.append((path, path.relative_to(base).as_posix()))
    else:
        skipped.append(name)

manifest = json.loads((base / 'DEPLOY-FILES.json').read_text(encoding='utf-8'))
if len(manifest['scopeKeys']) != 6 or set(manifest['scopeKeys']) != {item['key'] for item in manifest['files']}:
    raise ValueError('Expected exact six-file deployment manifest')
for item in manifest['files']:
    content = (base / item['source']).read_bytes()
    if hashlib.md5(content).hexdigest() != item['md5'] or hashlib.sha256(content).hexdigest() != item['sha256']:
        raise ValueError('Deployment source hash mismatch: ' + item['key'])
    if item['md5'] != item['draftVerifiedMd5']:
        raise ValueError('Deployment source differs from verified draft: ' + item['key'])

target = base.parent / 'sports-bras-draft-review-20261111.zip'
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
    for path, relative in paths:
        archive.write(path, 'sports-bras-20261111/' + relative)
with zipfile.ZipFile(target) as archive:
    if archive.testzip() is not None:
        raise ValueError('ZIP integrity verification failed')
    after_keys = {name.removeprefix('sports-bras-20261111/after/') for name in archive.namelist() if name.startswith('sports-bras-20261111/after/')}
    if after_keys != set(manifest['scopeKeys']):
        raise ValueError('ZIP must contain exactly the six reviewed theme assets')
    for item in manifest['files']:
        content = archive.read('sports-bras-20261111/' + item['source'])
        if hashlib.sha256(content).hexdigest() != item['sha256']:
            raise ValueError('Archived deployment source hash mismatch: ' + item['key'])
print(json.dumps({'zip': str(target), 'files': len(paths), 'bytes': target.stat().st_size,
                  'individual_colors': 12, 'deployment_keys': len(manifest['scopeKeys']),
                  'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                  'integrity_verified': True, 'skipped_historical_files': skipped}))
