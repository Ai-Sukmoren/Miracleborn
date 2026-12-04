"""Cut the town-boss animation sheet (frost-fire wraith, green wyrm, three-headed hound) into transparent frames,
pack them into one WebP atlas and add it to the ART block in index.html as 'tboss'.

usage: python tools/cut_bosses.py
Reads   villian/town-bosses.jpg
Writes  assets/atlas-tboss.webp and the 'tboss' entry of the ART block (other atlases are left as they are)
"""
import base64, io, json, os, re
import numpy as np
from PIL import Image
from scipy import ndimage
from cut_sprites import P, background, bleed, pack

SHEET = 'villian/town-bosses.jpg'


def main():
    im = np.asarray(Image.open(P(SHEET)).convert('RGB')).astype(int)
    H, W = im.shape[:2]
    fg = ~background(im, 'white')
    fg = ndimage.binary_opening(fg, iterations=1)
    # the wraith's fireball nearly touches the wyrm beside it: keep the two halves of the top apart
    fg[: int(0.55 * H), 511:517] = False
    # the first two wyrms of the second row touch wingtip to tail: cut at the emptiest column between them
    band = fg[280:520, 650:720]
    gap = 650 + int(np.argmin(band.sum(0)))
    fg[280:520, gap - 3:gap + 4] = False
    lab, n = ndimage.label(ndimage.binary_dilation(fg, iterations=2))
    found = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = (lab[sl] == i + 1) & fg[sl]
        if m.sum() < 1500:
            continue
        ys, xs = sl
        found.append({'sl': sl, 'm': m, 'cx': (xs.start + xs.stop) / 2, 'cy': (ys.start + ys.stop) / 2, 'h': ys.stop - ys.start})

    # which creature a frame belongs to, by where it sits on the sheet
    def who(f):
        if f['cy'] > 0.55 * H: return 'hound'
        return 'dragon' if f['cx'] > 0.5 * W else 'wraith'

    groups = {'wraith': [], 'dragon': [], 'hound': []}
    for f in found:
        groups[who(f)].append(f)
    sprites, meta_groups = [], {}
    for name, fs in groups.items():
        # reading order: rows, then left to right
        if not fs: continue
        rowh = 0.6 * float(np.median([g['h'] for g in fs]))
        fs.sort(key=lambda f: (round(f['cy'] / rowh), f['cx']))
        idx = []
        for f in fs:
            sl, m = f['sl'], f['m'].copy()
            rgb = im[sl]
            # paper trapped inside the shape (between legs, under wings) is not part of the creature
            white = (rgb.min(-1) > 222) & (rgb.max(-1) - rgb.min(-1) < 24)
            m &= ~white
            ys, xs = np.where(m)
            crop = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            rgba = np.zeros(m[crop].shape + (4,), np.uint8)
            rgba[..., :3] = rgb[crop]; rgba[..., 3] = np.where(m[crop], 255, 0)
            idx.append(len(sprites))
            sprites.append(Image.fromarray(rgba))
        meta_groups[name] = idx
        print(f'{name}: {len(idx)} frames')

    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-tboss.webp'), 'WEBP', quality=90, method=6, exact=True)
    print(f'atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')

    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))
    art['uri']['tboss'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['tboss'] = {'rows': [len(v) for v in meta_groups.values()], 'rects': rects, 'groups': meta_groups}
    new = 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';'
    html = html[:m.start()] + new + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
