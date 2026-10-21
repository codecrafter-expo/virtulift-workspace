# Free stock footage — what bit, and how to avoid it

Source: **Coverr** (`coverr.co`). Free for commercial use, no attribution required.
Public JSON API: `https://coverr.co/api/videos?page=1&page_size=20&query=<q>`
Download: `https://cdn.coverr.co/videos/{base_filename}/1080p.mp4`

Three problems, none of them visible in metadata. **Every one needed a human look at frames.**

## 1. Watermarks
Clips whose `base_filename` contains **`premium`** are served with a **"Coverr+" watermark burned
into the picture**. Nothing in the API flags this. Filter on the substring, not a prefix — the real
names are `coverr-premium-...`, so `startswith("premium")` silently passes them all.

## 2. Competitor branding
The gym / gymnastics cluster is one **PUMA-sponsored shoot**, with the wordmark across the
waistband. It surfaces under `gymnastics`, `backflip`, `handstand`, `aerial`, `spinning`,
`mirror-at-the-gym`, `walking-in-the-gym`. A competitor wordmark on a waistband, in a video about
waistbands, is the worst case — those keywords are excluded in `get_stock.py`.

**Outdoor and lifestyle queries return far less branded kit** than studio-gym ones: yoga outdoor,
meditation, park walk, beach yoga, sunrise run, hiking, morning routine.

## 3. Content drift
Queries return empty landscapes, men, couples, dogs, out-of-focus takes and red tracksuits.
`get_stock.py` filters names, but **names lie** — the final pass is always visual.

## Working method
1. `get_stock.py` → downloads with the name filters
2. Build a contact sheet of every clip and **look at it**
3. Build a second, larger sheet at two frames per clip and **look for logos**
4. Whitelist **by filename**, never by index — index mapping across differently-ordered folders is
   what let two PUMA clips back in after they had already been rejected
5. `grep` the final pool for `premium` and the gym keywords before building

`stock-whitelist.txt` is the verified pool: 19 clips, no watermarks, no visible branding.

## Ceiling
Generic stock supplies pace, not proof. A viewer registers that the woman on the pier is not wearing
the product. The fix is owned footage — the same shoot Shorts 1 and 2 need for their demonstrations.
