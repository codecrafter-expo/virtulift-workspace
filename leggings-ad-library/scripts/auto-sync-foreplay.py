"""Publish reviewed Foreplay and workflow copy; preserve every other live file."""
from pathlib import Path
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

def _preflight():
    """Load the hyphenated sibling guard and return its list of problems."""
    import importlib.util
    path = Path(__file__).resolve().parent / 'preflight-deploy.py'
    spec = importlib.util.spec_from_file_location('preflight_deploy', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check(deep=False)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / 'celeste-ad-library'
STATE = ROOT / '.audit/foreplay-sync-state.json'
PROJECT = 'prj_LNEk8q2cliXekrplIrUTXcxz4kQl'
HOST = 'leggings-ad-library.vercel.app'
WORKFLOW_COPY_FILES = ('workflow.js', 'workflow.css', 'data/workflow-copy-variations.json')

def read(path, default=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else default

def run(args, cwd=ROOT, timeout=1200):
    print('Running: ' + ' '.join(args[:2]), file=sys.stderr, flush=True)
    command = [os.environ.get('COMSPEC', 'cmd.exe'), '/d', '/c', subprocess.list2cmdline(args)] if os.name == 'nt' and args[0].endswith('.cmd') else args
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if result.returncode:
        if len(args) > 1 and args[1] == 'scripts/build-foreplay.py':
            print((result.stdout + '\n' + result.stderr)[-5000:], file=sys.stderr, flush=True)
        raise RuntimeError(f'{args[0]} {args[1]} failed (exit {result.returncode}); inspect locally. Sync remains pending.')
    return result.stdout + '\n' + result.stderr

def json_output(output):
    for match in re.finditer(r'[\[{]', output):
        try: return json.JSONDecoder().raw_decode(output[match.start():])[0]
        except json.JSONDecodeError: pass
    raise RuntimeError('Missing JSON response.')

def fingerprint():
    paths = [SOURCE / 'data/library.json', SOURCE / 'data/media-manifest.json',
             SOURCE / 'package.json', SOURCE / 'package-lock.json',
             SOURCE / 'tsconfig.json', SOURCE / 'postcss.config.mjs',
             ROOT / 'scripts/build-foreplay.py', ROOT / 'scripts/auto-sync-foreplay.py', ROOT / 'foreplay.js',
             ROOT / 'scripts/build-workflow-copy.py', ROOT / 'data/workflow.json',
             SOURCE / 'scripts/copy_variations.py', SOURCE / 'copy-variations-policy.json']
    paths += [ROOT / name for name in WORKFLOW_COPY_FILES if name != 'data/workflow-copy-variations.json']
    paths += sorted((SOURCE / 'app').glob('*'))
    digest = hashlib.sha256()
    for path in paths:
        if path.is_file():
            digest.update(path.relative_to(ROOT.parent).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()

def inspect_live():
    output = run(['vercel.cmd', 'inspect', 'https://' + HOST], timeout=120)
    match = re.search(r'\bid\s+(dpl_[a-zA-Z0-9]+)', output)
    if not match or not re.search(r'\btarget\s+production\b', output) or not re.search(r'\bstatus\s+.*Ready', output):
        raise RuntimeError('Could not verify the current production deployment.')
    return match.group(1)

def activate_verified_deployment(deployment, previous):
    current = inspect_live()
    if current == deployment['id']:
        return current
    if current != previous:
        raise RuntimeError('The production alias changed during deployment; reconcile before assigning it.')
    domains = json_output(run(['vercel.cmd', 'api', f'/v9/projects/{PROJECT}/domains', '--raw']))
    if not any(domain.get('name') == HOST and domain.get('projectId') == PROJECT
               and domain.get('verified') for domain in domains.get('domains', [])):
        raise RuntimeError('The authorized alias is not a verified domain of the destination project.')
    run(['vercel.cmd', 'alias', 'set', deployment['url'], HOST], timeout=120)
    if inspect_live() != deployment['id']:
        raise RuntimeError('The production alias does not point at the verified deployment.')
    return deployment['id']

def flatten(nodes, prefix=''):
    result = {}
    for node in nodes:
        path = prefix + node['name']
        if node['type'] == 'directory': result.update(flatten(node.get('children', []), path + '/'))
        else: result[path.removeprefix('src/')] = node['uid']
    return result

def managed(path):
    return path.startswith('foreplay/') or path in ('data/foreplay-import.json', 'foreplay.js', 'vercel.json', *WORKFLOW_COPY_FILES)

def verify_preserved(remote):
    files = [(name, expected) for name, expected in remote.items() if not managed(name)]
    print(f'Checking {len(files)} preserved production files.', file=sys.stderr, flush=True)
    def verify(item):
        name, expected = item
        local = (ROOT / name).resolve()
        if not local.is_relative_to(ROOT) or not local.is_file():
            raise RuntimeError(f'Existing production file is missing locally: {name}')
        with local.open('rb') as handle:
            actual = hashlib.file_digest(handle, 'sha1').hexdigest()
        if actual != expected:
            raise RuntimeError(f'Production and local file differ outside Foreplay/workflow copy: {name}. Reconcile before syncing.')
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(verify, files):
            pass

@contextmanager
def lock():
    STATE.parent.mkdir(exist_ok=True)
    with (STATE.parent / 'foreplay-sync.lock').open('a+b') as handle:
        handle.seek(0)
        if not handle.read(1): handle.write(b'0'); handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try: yield
        finally:
            handle.seek(0)
            if os.name == 'nt': msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else: fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

def main():
    if read(ROOT / '.vercel/project.json', {}).get('projectId') != PROJECT:
        raise RuntimeError('Destination project link changed; never relink automatically.')
    problems = _preflight()
    if problems:
        raise RuntimeError('Tree is not deployable; a deploy would delete production files. '
                           + '; '.join(problems))
    with lock():
        before = fingerprint()
        state = read(STATE, {})
        if before == state.get('fingerprint'):
            print(json.dumps({'status': 'unchanged', 'url': 'https://' + HOST + '/#/foreplay-static-winners'})); return
        if '--check' in sys.argv:
            print(json.dumps({'status': 'changes_detected'})); return
        live = inspect_live()
        remote = flatten(json_output(run(['vercel.cmd', 'api', f'/v6/deployments/{live}/files', '--raw'])))
        verify_preserved(remote)
        run(['node', 'scripts/verify-library.mjs'], cwd=SOURCE)
        run([sys.executable, 'scripts/build-workflow-copy.py'])
        run([sys.executable, 'scripts/test-copy-variations.py'], cwd=SOURCE)
        run([sys.executable, 'scripts/build-foreplay.py'])
        if fingerprint() != before:
            raise RuntimeError('Source changed during export; retry next scheduled run.')
        # A deployment must include every referenced original and every preview.
        receipt = read(ROOT / 'data/foreplay-import.json')
        for asset in receipt['media']:
            path = ROOT / 'foreplay/media' / asset['file']
            if hashlib.sha256(path.read_bytes()).hexdigest() != asset['sha256']:
                raise RuntimeError('Exported original differs from its source.')
            if not (ROOT / 'foreplay/previews' / Path(asset['file']).with_suffix('.webp')).is_file():
                raise RuntimeError('Exported preview is missing.')
        if inspect_live() != live:
            raise RuntimeError('Destination was deployed during export; reconcile next run.')
        verify_preserved(remote)
        result = json_output(run(['vercel.cmd', 'deploy', '--yes', '--prod', '--format=json']))['deployment']
        if result.get('readyState') != 'READY' or result.get('target') not in (None, 'production'):
            raise RuntimeError('Destination did not report a ready production deployment.')
        actual = result['id']
        deployed = flatten(json_output(run(['vercel.cmd', 'api', f'/v6/deployments/{actual}/files', '--raw'])))
        for name, uid in remote.items():
            if not managed(name) and deployed.get(name) != uid:
                raise RuntimeError(f'Existing file was not preserved: {name}')
        for name in ['foreplay/index.html', 'data/foreplay-import.json', *WORKFLOW_COPY_FILES] + ['foreplay/media/' + a['file'] for a in receipt['media']]:
            if deployed.get(name) != hashlib.sha1((ROOT / name).read_bytes()).hexdigest():
                raise RuntimeError(f'Deployed Foreplay file differs: {name}')
        activate_verified_deployment(result, live)
        state = {'fingerprint': before, 'deploymentId': actual, 'sourceSyncedAt': receipt['syncedAt'], 'updatedAt': datetime.now(timezone.utc).isoformat(), 'ads': receipt['ads'], 'generatedAds': receipt['generatedAds']}
        temp = STATE.with_suffix('.tmp')
        temp.write_text(json.dumps(state, indent=2) + '\n', encoding='utf-8')
        os.replace(temp, STATE)
        print(json.dumps({'status': 'updated', 'url': 'https://' + HOST + '/#/foreplay-static-winners', **state}))

if __name__ == '__main__':
    try: main()
    except Exception as error:
        print(json.dumps({'status': 'error', 'message': str(error)})); sys.exit(1)
