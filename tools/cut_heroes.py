"""Cut the six-hero sheet (Gladiator, Duelist, Bowman, Caster, Conjurer, Tinker; six frames each, one hero per column)
and make them the playable characters: the 'chars' atlas gets one standing sprite per hero, and the 'anims' atlas gets
their frames (idle loop, action, effects). The goblin monster's frames are kept from the old 'anims' atlas.

usage: python tools/cut_heroes.py
Reads   heroes/heroes.png (a baked-in transparency checkerboard)
Writes  assets/atlas-chars.webp, assets/atlas-anims.webp and both entries of the ART block in index.html
"""
import base64, io, json, re
import numpy as np
from PIL import Image
from scipy import ndimage
from cut_sprites import P, background, pack

SHEET = 'heroes/heroes.png'
NAMES = ['Gladiator', 'Duelist', 'Bowman', 'Caster', 'Conjurer', 'Tinker']
# per hero, by frame number in its column (0-5): the idle loop, the action, and effect-only frames (no hero in them)
PLAN = [
    {'idle': [0, 1], 'act': [2, 3, 4, 5], 'fx': []},
    {'idle': [0, 5], 'act': [1, 2, 3, 4], 'fx': []},
    {'idle': [0, 1], 'act': [2, 3, 4, 5], 'fx': []},
    {'idle': [0, 1], 'act': [2, 3, 4, 5], 'fx': []},
    {'idle': [0, 1], 'act': [2, 5], 'fx': [3, 4]},
    {'idle': [0, 1], 'act': [2, 3, 4, 5], 'fx': []},
]


def clusters(vals, k):
    """Split sorted values into k groups at the k-1 biggest gaps; return each group's centre."""
    v = sorted(vals)
    gaps = sorted(range(1, len(v)), key=lambda i: v[i] - v[i - 1], reverse=True)[: k - 1]
    cuts = sorted(gaps)
    out, start = [], 0
    for c in cuts + [len(v)]:
        out.append(float(np.mean(v[start:c]))); start = c
    return out


def cut_sheet():
    im = np.asarray(Image.open(P(SHEET)).convert('RGB')).astype(int)
    H, W = im.shape[:2]
    fg = ndimage.binary_opening(~background(im, 'checker'), iterations=1)
    # drop specks of noise, keep anything bigger than a few pixels (effects and small props stay)
    lab, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 30])
    # the frames sit on a 6 x 6 grid; cut along the emptiest line near each expected boundary
    def best_cut(profile, guess, reach):
        lo, hi = max(1, int(guess - reach)), min(len(profile) - 1, int(guess + reach))
        return lo + int(np.argmin(profile[lo:hi]))
    colprof = fg.sum(0)
    xb = [0] + [best_cut(colprof, W * k / 6, W / 14) for k in range(1, 6)] + [W]
    frames = {}
    for col in range(6):
        strip = fg[:, xb[col]:xb[col + 1]]
        yb = [0] + [best_cut(strip.sum(1), H * k / 6, H / 16) for k in range(1, 6)] + [H]
        for row in range(6):
            m = strip[yb[row]:yb[row + 1]].copy()
            ys, xs = np.where(m)
            if not len(ys):
                continue
            crop = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            rgb = im[yb[row]:yb[row + 1], xb[col]:xb[col + 1]][crop]
            mask = m[crop]
            mx, mn = rgb.max(-1), rgb.min(-1)
            mask &= ~(((mx - mn) < 22) & (mn > 165))  # checkerboard trapped between arms, legs and weapons
            rgba = np.zeros(mask.shape + (4,), np.uint8)
            rgba[..., :3] = rgb; rgba[..., 3] = np.where(mask, 255, 0)
            frames[(col, row)] = Image.fromarray(rgba)
    print('columns cut at', xb)
    missing = [(c, r) for c in range(6) for r in range(6) if (c, r) not in frames]
    assert not missing, f'missing frames {missing}'
    return frames


def from_atlas(uri, rects):
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGBA')
    return [im.crop((x, y, x + w, y + h)) for x, y, w, h in rects]


def main():
    frames = cut_sheet()
    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))

    # ---- anims: the six heroes, then the goblin (kept from the old atlas)
    old = from_atlas(art['uri']['anims'], art['meta']['anims']['rects'])
    gob = art['meta']['anims']['chars'][8]
    sprites, chars = [], []
    for col, plan in enumerate(PLAN):
        idx = {}
        for row in range(6):
            idx[row] = len(sprites); sprites.append(frames[(col, row)])
        chars.append({'name': NAMES[col], 'rows': [[idx[r] for r in plan['idle']], [idx[r] for r in plan['act']]], 'fx': [idx[r] for r in plan['fx']]})
    remap = {}
    for i in sorted({i for row in gob['rows'] for i in row} | set(gob.get('fx', []))):
        remap[i] = len(sprites); sprites.append(old[i])
    chars.append({**gob, 'rows': [[remap[i] for i in row] for row in gob['rows']], 'fx': [remap[i] for i in gob.get('fx', [])]})
    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-anims.webp'), 'WEBP', quality=90, method=6, exact=True)
    art['uri']['anims'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['anims'] = {**art['meta']['anims'], 'rects': rects, 'chars': chars}
    print(f'anims: {len(rects)} frames, atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')

    # ---- chars: one standing sprite per hero (its first frame)
    stand = [frames[(col, 0)] for col in range(6)]
    atlas, rects = pack(stand)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-chars.webp'), 'WEBP', quality=90, method=6, exact=True)
    art['uri']['chars'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['chars'] = {'rows': [6], 'rects': rects}
    print(f'chars: {len(rects)} sprites, atlas {atlas.size}')

    html = html[:m.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
