"""Cut the Cactus King's second animation sheet into transparent frames and put them in index.html's ART block as the
'cactus' atlas (it replaces the first sheet's frames).

The sheet has six labelled strips on a baked-in transparency checkerboard:
  row 1: idle (4) on the left, walk (4) on the right
  row 2: attack (4) on the left, take damage (3) on the right
  row 3: death (4) on the left, skill / charge (4) on the right

usage: python tools/cut_cactus2.py
Reads   villian/cactus-king-v2.png
Writes  assets/atlas-cactus.webp and the 'cactus' entry of the ART block (other atlases are left as they are)
"""
import base64, io, json, re
import numpy as np
from PIL import Image
from scipy import ndimage
from cut_sprites import P, background, pack

SHEET = 'villian/cactus-king-v2.png'
# (row, left or right half) -> state; the split between halves differs per row
STATES = {(0, 0): 'idle', (0, 1): 'walk', (1, 0): 'attack', (1, 1): 'hurt', (2, 0): 'death', (2, 1): 'skill'}
SPLIT_X = [775, 870, 760]
BANDS = [(78, 312), (402, 618), (742, 1000)]  # the strips' rows, below each row of labels
EXPECT = {'idle': 4, 'walk': 4, 'attack': 4, 'hurt': 3, 'death': 4, 'skill': 4}


def main():
    im = np.asarray(Image.open(P(SHEET)).convert('RGB')).astype(int)
    H, W = im.shape[:2]
    fg = ndimage.binary_opening(~background(im, 'checker'), iterations=1)
    # drop specks; keep the frames, their effects and shadows
    lab, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 40])
    frames = []
    for row, (y0, y1) in enumerate(BANDS):
        for half in (0, 1):
            x0, x1 = (0, SPLIT_X[row]) if half == 0 else (SPLIT_X[row], W)
            state = STATES[(row, half)]; k = EXPECT[state]
            band = fg[y0:y1, x0:x1]
            prof = band.sum(0)
            xs = np.where(prof > 0)[0]; lo, hi = xs.min(), xs.max() + 1
            step = (hi - lo) / k
            cuts = [lo]
            for j in range(1, k):
                g = lo + step * j; a, b = int(g - step * 0.3), int(g + step * 0.3)
                cuts.append(a + int(np.argmin(prof[a:b])))
            cuts.append(hi)
            for j in range(k):
                m = np.zeros_like(band); m[:, cuts[j]:cuts[j + 1]] = band[:, cuts[j]:cuts[j + 1]]
                frames.append({'sl': (slice(y0, y1), slice(x0, x1)), 'm': m, 'cx': x0 + (cuts[j] + cuts[j + 1]) / 2, 'state': state})
    groups = {k: [] for k in EXPECT}
    sprites = []
    for f in sorted(frames, key=lambda f: (list(EXPECT).index(f['state']), f['cx'])):
        rgb = im[f['sl']]
        mx, mn = rgb.max(-1), rgb.min(-1)
        m = f['m'] & ~(((mx - mn) < 22) & (mn > 200))  # checkerboard caught between arms and body
        ys, xs = np.where(m)
        crop = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        rgba = np.zeros(m[crop].shape + (4,), np.uint8)
        rgba[..., :3] = rgb[crop]; rgba[..., 3] = np.where(m[crop], 255, 0)
        groups[f['state']].append(len(sprites))
        sprites.append(Image.fromarray(rgba))
    for k, v in groups.items():
        print(f'{k}: {len(v)} frames', '' if len(v) == EXPECT[k] else f'  <-- expected {EXPECT[k]}')
    assert all(len(groups[k]) == EXPECT[k] for k in EXPECT), 'frame count mismatch'
    # one canvas size for every frame, feet on the bottom edge: poses swap in place without the sprite resizing
    cw, ch = max(s.size[0] for s in sprites), max(s.size[1] for s in sprites)
    padded = []
    for s in sprites:
        c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); c.paste(s, ((cw - s.size[0]) // 2, ch - s.size[1])); padded.append(c)
    sprites = padded

    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-cactus.webp'), 'WEBP', quality=90, method=6, exact=True)
    print(f'atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')

    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))
    art['uri']['cactus'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['cactus'] = {'rows': [len(v) for v in groups.values()], 'rects': rects, 'groups': groups}
    html = html[:m.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
