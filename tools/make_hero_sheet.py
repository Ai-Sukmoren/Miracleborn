"""Cut the 24-frame hero sheet (a JPG on a beige grid) into a clean, transparent 6x4 sprite sheet.

usage: python tools/make_hero_sheet.py "image_cb72fade (1).jpg" assets/hero-sheet.png
Frames out: 6 columns x 4 rows, each FW x FH, character feet on a common baseline, centred.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
FW, FH = 112, 144

im = np.asarray(Image.open(src).convert('RGB')).astype(int)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
# beige paper and the darker beige grid lines: warm, light, with a steady R>G>B spread
beige = (R > 185) & (np.abs((R - G) - 17) < 14) & (np.abs((G - B) - 30) < 16)
fg = ~beige
fg = ndimage.binary_opening(fg, iterations=1)

H, W = fg.shape
# rows of the grid: horizontal bands that contain characters
rows = [(0, 190), (190, 384), (384, 578), (578, H)]
frames = []
for (y0, y1) in rows:
    band = fg[y0:y1]
    lab, n = ndimage.label(band)
    sizes = ndimage.sum(band, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 400])
    # group by columns: merge blobs whose x-ranges are within 30px of each other
    cols = keep.any(axis=0)
    xs = np.where(cols)[0]
    groups, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > 30:
            groups.append((start, prev)); start = x
        prev = x
    groups.append((start, prev))
    assert len(groups) == 6, f'row {y0}: found {len(groups)} figures {groups}'
    for (x0, x1) in groups:
        # include smaller bits (sword tips, slash arcs) inside this column span
        sub = band[:, x0:x1 + 1]
        lab2, n2 = ndimage.label(sub)
        sz2 = ndimage.sum(sub, lab2, range(1, n2 + 1))
        m = np.isin(lab2, [i + 1 for i, s in enumerate(sz2) if s > 40])
        ys = np.where(m.any(axis=1))[0]
        frames.append((y0, x0, ys[0], ys[-1], m))

print('frames', len(frames))
sheet = Image.new('RGBA', (FW * 6, FH * 4), (0, 0, 0, 0))
# a common scale so every frame keeps the same pixel size
maxh = max(f[3] - f[2] + 1 for f in frames)
maxw = max(f[4].shape[1] for f in frames)
scale = min((FH - 6) / maxh, (FW - 2) / maxw)
for k, (y0, x0, ya, yb, m) in enumerate(frames):
    w = m.shape[1]
    crop = im[y0 + ya:y0 + yb + 1, x0:x0 + w]
    mask = m[ya:yb + 1]
    rgba = np.zeros(crop.shape[:2] + (4,), np.uint8)
    rgba[..., :3] = crop
    # soft edge: erode one pixel of the halo where the JPG blends into the paper
    mask = ndimage.binary_erosion(mask, iterations=1) | (mask & ~ndimage.binary_erosion(mask, iterations=1) & ~beige[y0 + ya:y0 + yb + 1, x0:x0 + w])
    rgba[..., 3] = np.where(mask, 255, 0)
    fig = Image.fromarray(rgba)
    fig = fig.resize((max(1, round(fig.width * scale)), max(1, round(fig.height * scale))), Image.LANCZOS)
    cx, cy = (k % 6) * FW, (k // 6) * FH
    sheet.alpha_composite(fig, (cx + (FW - fig.width) // 2, cy + FH - 3 - fig.height))
sheet.save(out, optimize=True)
print('saved', out, sheet.size, 'scale', round(scale, 3))
