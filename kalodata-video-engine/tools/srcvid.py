"""Where a source video lives, now that there are two folders.

The corpus was split on 2026-12-16: the 700 weakest performers by Kalodata rank moved
to videos_bottom700_by_rank/ and the 565 strongest stayed in videos/. 22 of the 40
de-brand carriers are in the moved set, so every '../videos/<id>.mp4' in this directory
would have broken for them. Ask here instead of hard-coding a folder.
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOTS = [os.path.join(_HERE, '..', 'videos'),
          os.path.join(_HERE, '..', 'videos_bottom700_by_rank')]


def video_path(vid):
    """Absolute path to <vid>.mp4, whichever folder holds it."""
    vid = os.path.basename(str(vid))
    if vid.endswith('.mp4'):
        vid = vid[:-4]
    for r in _ROOTS:
        p = os.path.normpath(os.path.join(r, vid + '.mp4'))
        if os.path.exists(p):
            return p
    raise FileNotFoundError('%s.mp4 is in neither %s' % (vid, ' nor '.join(
        os.path.normpath(r) for r in _ROOTS)))
