"""Mirror only study text into a Git-compatible path; media stays in place.

The workspace intentionally ignores *.ai, including thebranding.ai directories.
This explicit text snapshot preserves that rule and existing local media paths.
"""
import argparse
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOCAL = BASE/'data'/'thebranding.ai'
BACKUP = BASE/'research'/'thebranding-ai'
FILES = ['ANALYSIS.md','VIDEO-NOTES.md','catalog.csv','coverage.json','index.html',
         'library.html','manifest.json','metrics.json','profile-observation.json',
         'study-bundle.json','verification.json']
FOLDERS = ['reviews','evidence','transcripts','transcript-originals']


def mirror(restore=False):
    source, target = (BACKUP, LOCAL) if restore else (LOCAL, BACKUP)
    paths = [Path(name) for name in FILES if (source/name).is_file()]
    for folder in FOLDERS:
        paths.extend(p.relative_to(source) for p in (source/folder).glob('*')
                     if p.is_file() and p.suffix in ('.json','.txt'))
    for relative in paths:
        destination = target/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source/relative, destination)
    print(f'Copied {len(paths)} text files to {target}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore',action='store_true',help='Restore text after cloning; leaves media in place')
    mirror(parser.parse_args().restore)
