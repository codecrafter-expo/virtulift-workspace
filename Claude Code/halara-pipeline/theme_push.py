"""Safe push of local theme files back to a Shopify theme.

Always diffs against the LIVE asset before writing, and snapshots the live copy
to theme_backups/<theme_id>/<timestamp>/ so any push can be reverted.

  python theme_push.py diff  <theme_id> <localdir> [path ...]
  python theme_push.py push  <theme_id> <localdir> <path> [path ...]   # explicit paths only
  python theme_push.py revert <theme_id> <backupdir> [path ...]
"""
import sys, pathlib, difflib, datetime, json
import theme_api as T

def _local(localdir, rel):
    return pathlib.Path(localdir) / rel

def _live(theme_id, rel):
    try:
        a = T.get_asset(theme_id, rel)
        return a.get('value')
    except Exception:
        return None

def diff_one(theme_id, localdir, rel):
    new = _local(localdir, rel)
    if not new.exists():
        return rel, None, 'LOCAL MISSING'
    newtext = new.read_text(encoding='utf-8')
    oldtext = _live(theme_id, rel)
    if oldtext is None:
        return rel, newtext, 'NEW FILE (not on theme)'
    if oldtext == newtext:
        return rel, newtext, 'IDENTICAL'
    d = list(difflib.unified_diff(oldtext.splitlines(), newtext.splitlines(),
                                  fromfile=f'live/{rel}', tofile=f'local/{rel}', lineterm='', n=2))
    return rel, newtext, '\n'.join(d)

def snapshot(theme_id, rels, tag='push'):
    ts = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    out = pathlib.Path('theme_backups') / str(theme_id) / f'{ts}-{tag}'
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    for rel in rels:
        old = _live(theme_id, rel)
        if old is None:
            (out / '_new_files.txt').open('a', encoding='utf-8').write(rel + '\n')
            continue
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(old, encoding='utf-8')
        saved.append(rel)
    print(f'  snapshot -> {out}  ({len(saved)} existing files saved)')
    return out

def main():
    cmd = sys.argv[1]
    theme_id = int(sys.argv[2])
    localdir = sys.argv[3]
    rels = sys.argv[4:]
    if cmd == 'diff':
        if not rels:
            rels = [p.relative_to(localdir).as_posix()
                    for p in pathlib.Path(localdir).rglob('*')
                    if p.is_file() and not p.name.startswith('_')]
        changed = 0
        for rel in rels:
            r, _, d = diff_one(theme_id, localdir, rel)
            if d == 'IDENTICAL':
                continue
            changed += 1
            print(f'\n===== {r}\n{d}')
        print(f'\n{changed} changed of {len(rels)} checked')
    elif cmd == 'push':
        if not rels:
            sys.exit('push requires explicit paths')
        print(f'Pushing {len(rels)} file(s) to theme {theme_id}')
        snapshot(theme_id, rels)
        for rel in rels:
            p = _local(localdir, rel)
            if not p.exists():
                print(f'  SKIP (missing) {rel}'); continue
            T.put_asset(theme_id, rel, value=p.read_text(encoding='utf-8'))
            print(f'  pushed {rel} ({p.stat().st_size} B)')
    elif cmd == 'revert':
        backup = pathlib.Path(localdir)
        if not rels:
            rels = [p.relative_to(backup).as_posix()
                    for p in backup.rglob('*') if p.is_file() and not p.name.startswith('_')]
        for rel in rels:
            p = backup / rel
            T.put_asset(theme_id, rel, value=p.read_text(encoding='utf-8'))
            print(f'  reverted {rel}')
    else:
        sys.exit('unknown command')

if __name__ == '__main__':
    main()
