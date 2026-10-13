#!/usr/bin/env python
"""Optimise creative images for the static site.

Two tiers:
  thumb  400px webp q72  - every eligible creative, for grid browsing (~58MB)
  full  1100px webp q78  - recommended picks and their carousel cards, so the
                           image fed to ChatGPT is high enough resolution to edit

Originals stay untouched in media/. Output goes to site/public/img/.
"""
import json, os, io, sys, argparse, threading
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site', 'public', 'img')
Image.MAX_IMAGE_PIXELS = None


def convert(src, dest, width, quality):
    if os.path.exists(dest):
        return 0
    try:
        im = Image.open(os.path.join(ROOT, src))
        if im.mode in ('RGBA', 'P', 'LA'):
            bg = Image.new('RGB', im.size, (255, 255, 255))
            im = im.convert('RGBA')
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert('RGB')
        im.thumbnail((width, width), Image.LANCZOS)
        tmp = dest + '.part'
        im.save(tmp, 'WEBP', quality=quality, method=4)
        os.replace(tmp, dest)
        return os.path.getsize(dest)
    except Exception as e:
        print('  fail %s: %s' % (src, type(e).__name__), flush=True)
        return 0


def key_for(src):
    return os.path.splitext(os.path.basename(src))[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tier', choices=['thumb', 'full', 'cards'])
    ap.add_argument('--workers', type=int, default=12)
    a = ap.parse_args()
    width, quality, sub = {'thumb': (400, 72, 'thumb'), 'cards': (400, 72, 'thumb'),
                           'full': (1100, 78, 'full')}[a.tier]
    dest_dir = os.path.join(OUT, sub)
    os.makedirs(dest_dir, exist_ok=True)

    srcs = []
    if a.tier == 'thumb':
        d = json.load(open(os.path.join(ROOT, 'work', 'coordinator', 'reference-set.json'), encoding='utf-8'))
        for rows in d['by_format'].values():
            for r in rows:
                if r.get('local_image'):
                    srcs.append(r['local_image'])
    elif a.tier == 'cards':
        srcs = json.load(open(os.path.join(ROOT, 'work', 'site', 'card-image-list.json'), encoding='utf-8'))
    else:
        srcs = json.load(open(os.path.join(ROOT, 'work', 'site', 'full-image-list.json'), encoding='utf-8'))
    srcs = sorted(set(srcs))
    print('%s tier: %d images -> %s' % (a.tier, len(srcs), dest_dir), flush=True)

    done = {'n': 0, 'bytes': 0}
    lock = threading.Lock()

    def one(src):
        n = convert(src, os.path.join(dest_dir, key_for(src) + '.webp'), width, quality)
        with lock:
            done['n'] += 1
            done['bytes'] += n
            if done['n'] % 500 == 0:
                print('  %d/%d  %.0f MB' % (done['n'], len(srcs), done['bytes'] / 1e6), flush=True)

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(one, srcs))
    total = sum(os.path.getsize(os.path.join(dest_dir, f)) for f in os.listdir(dest_dir)
                if f.endswith('.webp'))
    print('DONE %s: %d files, %.0f MB' % (a.tier, len(os.listdir(dest_dir)), total / 1e6))


if __name__ == '__main__':
    main()
