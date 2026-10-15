"""One safe scheduled refresh. Scheduling is owned by the Codex heartbeat."""
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import sys
import time

APP = Path(__file__).resolve().parents[1]
DESKTOP = APP.parent
STATE_DIR = APP / '.sync'
EXPECTED_PROJECT = 'prj_q0Eejvc1zgA3Zcu0PaTZjJfEu85f'
EXPECTED_NAME = 'celeste-ad-library-01a137cf'

def read_json(path, fallback=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else fallback

def write_json(path, data):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
    os.replace(temporary, path)

def fingerprint(paths):
    digest = hashlib.sha256()
    newest = 0
    for path in sorted(set(paths)):
        stat = path.stat()
        newest = max(newest, stat.st_mtime)
        digest.update(path.relative_to(DESKTOP).as_posix().encode())
        with path.open('rb') as handle:
            digest.update(hashlib.file_digest(handle, 'sha256').digest())
    return digest.hexdigest(), newest

def source_paths(settings):
    paths = []
    for relative in settings['sourceDirectories']:
        root = (DESKTOP / relative).resolve()
        if not root.is_relative_to(DESKTOP) or not root.is_dir():
            raise RuntimeError('Configured source folder is missing or outside Desktop.')
        for p in root.rglob('*'):
            if not p.is_file() or any(part in ['__pycache__', 'qa', 'product-reference', 'inputs'] for part in p.relative_to(root).parts):
                continue
            if p.suffix.lower() in ['.json', '.png', '.jpg', '.jpeg', '.webp']:
                paths.append(p)
    paths += list((APP / 'app').rglob('*.tsx')) + list((APP / 'app').rglob('*.css')) + list((APP / 'scripts').glob('*.*'))
    paths += [APP / n for n in ['package.json', 'package-lock.json', 'next.config.ts', 'vercel.json', 'auto-sync.json', 'copy-policy.json', 'copy-variations-policy.json']]
    return paths

def unknown_sources(settings):
    known = {(DESKTOP / p).resolve() for p in settings['sourceDirectories']}
    base = DESKTOP / 'leggings-research/justblessedformore'
    return sorted(str(p.relative_to(DESKTOP)) for name in ['review-manifest.json', 'creative-package.json', 'selection.json'] for p in base.rglob(name) if p.parent.resolve() not in known and 'node_modules' not in p.parts)

@contextmanager
def lock():
    STATE_DIR.mkdir(exist_ok=True)
    with (STATE_DIR / 'run.lock').open('a+b') as handle:
        handle.seek(0)
        if handle.read(1) == b'':
            handle.write(b'0'); handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            try: msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError: raise RuntimeError('Another sync is already running.')
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try: yield
        finally:
            handle.seek(0)
            if os.name == 'nt': msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else: fcntl.flock(handle.fileno(), fcntl.LOCK_UN)

def run(args, timeout=900):
    if os.name == 'nt' and args[0] in ['npm.cmd', 'vercel.cmd']:
        command = [os.environ.get('COMSPEC', 'cmd.exe'), '/d', '/c', subprocess.list2cmdline(args)]
    else: command = args
    result = subprocess.run(command, cwd=APP, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    if result.returncode:
        # Do not persist raw subprocess logs or credentials.
        raise RuntimeError(f'{args[0]} {args[1]} failed (exit {result.returncode}); previous preview remains unchanged. Inspect the command locally for details.')
    return result.stdout, result.stderr

def deployment_result(output):
    for match in re.finditer(r'\{', output):
        try: value, _ = json.JSONDecoder().raw_decode(output[match.start():])
        except json.JSONDecodeError: continue
        if isinstance(value, dict) and isinstance(value.get('deployment'), dict):
            return value['deployment']
    raise RuntimeError('Vercel did not return verifiable deployment metadata.')

def verify_preview(deployment):
    if deployment.get('readyState') != 'READY' or deployment.get('target') not in [None, 'preview']:
        raise RuntimeError('Unexpected Vercel environment or readiness. Stop; do not promote, delete or alias automatically.')
    url = deployment.get('url', '')
    if not re.fullmatch(r'https://' + EXPECTED_NAME + r'-[a-z0-9]+-virtulift\.vercel\.app', url):
        raise RuntimeError('Unexpected preview hostname.')
    stdout, stderr = run(['vercel.cmd', 'inspect', url], timeout=120)
    if not re.search(r'\btarget\s+preview\b', stdout + stderr):
        raise RuntimeError('Could not independently confirm the Preview target.')
    return url

def main():
    settings = read_json(APP / 'auto-sync.json')
    project = read_json(APP / '.vercel/project.json', {})
    if project.get('projectId') != EXPECTED_PROJECT or settings.get('projectId') != EXPECTED_PROJECT:
        raise RuntimeError('Expected existing Vercel link is missing or changed. Never relink automatically.')
    with lock():
        state = read_json(STATE_DIR / 'state.json', {})
        before, newest = fingerprint(source_paths(settings))
        unknown = unknown_sources(settings)
        if unknown:
            print(json.dumps({'status': 'new_source_needs_adapter', 'manifests': unknown})); return
        if before == state.get('sourceFingerprint'):
            downstream = sync_foreplay(settings, check='--check' in sys.argv)
            print(json.dumps({'status': downstream.get('status', 'unchanged'), 'previewUrl': state.get('previewUrl'), 'libraryUrl': state.get('libraryUrl'), 'foreplay': downstream})); return
        if '--check' in sys.argv:
            print(json.dumps({'status': 'changes_detected', 'files': len(source_paths(settings))})); return
        if time.time() - newest < settings['quietSeconds']:
            print(json.dumps({'status': 'waiting_for_files_to_settle'})); return
        run([sys.executable, 'scripts/sync-library.py'])
        run(['node', 'scripts/verify-library.mjs'])
        data = read_json(APP / 'data/library.json')
        old_count = state.get('adCount', 0)
        if len(data['ads']) < old_count:
            raise RuntimeError('Import would remove existing ads; owner review required.')
        run(['npm.cmd', 'run', 'build'])
        after, _ = fingerprint(source_paths(settings))
        if before != after:
            print(json.dumps({'status': 'source_changed_during_build', 'action': 'retry_next_run'})); return
        # Never create/link a project or target production here.
        output, _ = run(['vercel.cmd', 'deploy', '--yes', '--target=preview', '--format=json'])
        deployment = deployment_result(output)
        url = verify_preview(deployment)
        library_url = url
        alias = settings.get('authorizedPreviewAlias')
        if alias:
            if alias != 'celeste-creative-library-preview-virtulift.vercel.app':
                raise RuntimeError('Alias does not match the one authorized for this library.')
            run(['vercel.cmd', 'alias', 'set', url, alias], timeout=120)
            library_url = 'https://' + alias
        state = {'sourceFingerprint': before, 'previewUrl': url, 'libraryUrl': library_url, 'deploymentId': deployment['id'], 'adCount': len(data['ads']), 'generatedCount': sum(any(v['image'] for v in a['versions']) or any(c['generated'] for c in a['cards']) for a in data['ads']), 'updatedAt': datetime.now(timezone.utc).isoformat()}
        write_json(STATE_DIR / 'state.json', state)
        downstream = sync_foreplay(settings)
        print(json.dumps({'status': 'updated', **state, 'foreplay': downstream}))

def sync_foreplay(settings, check=False):
    if not settings.get('syncForeplayStaticWinners'): return {}
    args = [sys.executable, str(DESKTOP / 'leggings-ad-library/scripts/auto-sync-foreplay.py')]
    if check: args.append('--check')
    output, _ = run(args, timeout=2400)
    return json.loads(output.strip())

if __name__ == '__main__':
    try: main()
    except Exception as error:
        print(json.dumps({'status': 'error', 'message': str(error)}))
        sys.exit(1)
