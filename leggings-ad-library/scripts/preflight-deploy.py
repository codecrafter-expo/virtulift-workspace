"""Refuse to deploy from a tree that is missing media the deploy would then delete.

A Vercel deployment replaces the entire file set, so deploying from a checkout that
lacks `img/`, `live/`, `workflow/` or the generated `foreplay/` silently strips those
files off production. The media is gitignored, so every `git worktree` copy of this
repo looks complete to git and is missing ~8,500 files in fact.

Run this before any manual deploy:

    python scripts/preflight-deploy.py && vercel deploy --prod

`auto-sync-foreplay.py` calls `check()` directly, so the automated path is covered too.
Exits 0 and prints a summary when the tree is deployable; exits 1 listing every problem.
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'prj_LNEk8q2cliXekrplIrUTXcxz4kQl'

# Minimum recursive file counts, from the tree that shipped on 2026-10-14.
# These only ever grow; if you deliberately prune a directory, update the floor
# in the same commit so the guard keeps meaning something.
MEDIA = {
    'img/thumb': 7169,
    'img/full': 181,
    'live/poster': 345,
    'live/clip': 61,
    'workflow': 37,
    'foreplay': 717,
    'kalorip/video': 22,
    'kalorip/original-parts': 3,
    'kalorip/poster': 23,
}
FILES = [
    'index.html', 'app.js', 'styles.css', 'live.js',
    'workflow.js', 'workflow.css', 'foreplay.js', 'vercel.json',
    'data/ads.json', 'data/top10.json', 'data/meta.json',
    'data/live-ads.json', 'data/workflow.json', 'data/foreplay-import.json',
    'research.js', 'research.css', 'data/research-import.json',
    'kalorip.js', 'kalorip.css', 'data/kalorip.json',
    'research/index.html', 'research/manifest.json', 'research/reader.html',
    'research/workspace/decision-dossier/index.html',
    'research/workspace/review-archive/hosted-review-bodies.json',
]


def count(directory, limit=None):
    """Files under `directory`, or None if it does not exist.

    Stops early once `limit` is reached, so the cheap path does not walk 7,000
    thumbnails on a OneDrive folder every time the scheduler ticks.
    """
    path = ROOT / directory
    if not path.is_dir():
        return None
    total = 0
    for item in path.rglob('*'):
        if item.is_file():
            total += 1
            if limit is not None and total >= limit:
                break
    return total


def check(deep=True):
    """Return a list of problems; empty means the tree is safe to deploy.

    `deep=True` (the CLI default) counts every file and compares against the
    floors below. `deep=False` only proves each directory exists and is not
    empty - enough to catch the worktree case, cheap enough to run on a timer.
    """
    problems = []

    link = ROOT / '.vercel/project.json'
    if not link.is_file():
        problems.append(f'.vercel/project.json is missing: {ROOT} is not linked to a Vercel project.')
    elif json.loads(link.read_text(encoding='utf-8-sig')).get('projectId') != PROJECT:
        problems.append('.vercel/project.json points at a different project; never relink automatically.')

    for name in FILES:
        if not (ROOT / name).is_file():
            problems.append(f'missing file: {name}')

    for directory, floor in sorted(MEDIA.items()):
        want = floor if deep else 1
        found = count(directory, limit=want)
        if found is None:
            problems.append(f'missing directory: {directory}/ (expected at least {floor:,} files)')
        elif found < want:
            problems.append(f'{directory}/ has {found:,} files, expected at least {floor:,}')

    receipt = ROOT / 'data/foreplay-import.json'
    if receipt.is_file():
        expected = len(json.loads(receipt.read_text(encoding='utf-8-sig'))['media'])
        for subdirectory in ('foreplay/media', 'foreplay/previews'):
            want = expected if deep else 1
            found = count(subdirectory, limit=want)
            if found is None:
                problems.append(f'missing directory: {subdirectory}/ (expected {expected} files)')
            elif found < want:
                problems.append(f'{subdirectory}/ has {found} files, expected {expected} from data/foreplay-import.json')

    research_receipt = ROOT / 'data/research-import.json'
    if research_receipt.is_file():
        research = json.loads(research_receipt.read_text(encoding='utf-8-sig'))
        expected_files = research.get('files', [])
        if not expected_files:
            problems.append('research export receipt has no files; rebuild the mirror')
        for entry in expected_files if deep else expected_files[:1]:
            target = (ROOT / entry['path']).resolve()
            if not target.is_relative_to(ROOT / 'research') or not target.is_file():
                problems.append('missing or invalid research export file: ' + entry['path'])
    return problems


def main():
    problems = check()
    if problems:
        print(f'Refusing to deploy from {ROOT}\n')
        for problem in problems:
            print(f'  - {problem}')
        print('\nA deploy replaces the whole file set, so this would delete those files from')
        print('production. Deploy from the checkout that holds the media, not from a worktree.')
        return 1
    total = sum(1 for item in ROOT.rglob('*') if item.is_file())
    print(f'Deployable: {ROOT}')
    for directory in sorted(MEDIA):
        print(f'  {directory + "/":<16} {count(directory):>6,} files')
    print(f'  {"tracked + media":<16} {total:>6,} files on disk')
    return 0


if __name__ == '__main__':
    sys.exit(main())
