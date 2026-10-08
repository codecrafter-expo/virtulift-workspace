import os, glob, numpy as np, cv2
import heroqc_lib as L
files = sorted(glob.glob(os.path.join(L.DL, "celeste-ultrasculpt-*pack*.png")) + glob.glob(os.path.join(L.DL, "celeste-scrunch-*pack*.png")))
for f in files:
    rgb = L.load_rgb(f); h, w, _ = rgb.shape
    lab = L.srgb_to_lab(rgb)
    fr = np.concatenate([lab[:16].reshape(-1,3), lab[-16:].reshape(-1,3), lab[:, :16].reshape(-1,3), lab[:, -16:].reshape(-1,3)])
    ref = np.median(fr, 0)
    d = np.sqrt(((lab - ref)**2).sum(-1))
    garment = (d > 5).astype(np.uint8)
    dil = cv2.dilate(garment, np.ones((41, 41), np.uint8))
    bgmask = dil == 0
    B = 48; grid = np.full((h//B, w//B), np.nan)
    for by in range(h//B):
        for bx in range(w//B):
            m = bgmask[by*B:(by+1)*B, bx*B:(bx+1)*B]
            if m.mean() > 0.95:
                grid[by,bx] = np.median(lab[by*B:(by+1)*B, bx*B:(bx+1)*B][m][:,0])
    g = grid[~np.isnan(grid)]
    rows = np.nanmedian(grid, 1)
    print("%-44s bgL %.1f..%.1f (rng %.2f) rowmed rng %.2f | top %.2f mid %.2f bot %.2f | edgeref L%.1f a%.1f b%.1f" % (
        os.path.basename(f)[8:52], g.min(), g.max(), g.max()-g.min(), np.nanmax(rows)-np.nanmin(rows), np.nanmedian(grid[:4]), np.nanmedian(grid[grid.shape[0]//2-3:grid.shape[0]//2+3]), np.nanmedian(grid[-4:]), *ref))
