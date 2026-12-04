"""Cut the Cactus King's animation sheet (idle 6, attack 8, take damage 4) into transparent frames and add them to the
ART block in index.html as the 'cactus' atlas.

usage: python tools/cut_cactus.py
Reads   villian/cactus-king.jpg (a baked-in transparency checkerboard, with a title and labels to leave out)
Writes  assets/atlas-cactus.webp and the 'cactus' entry of the ART block (other atlases are left as they are)
"""
import base64, io, json, re
import numpy as np
from PIL import Image
from scipy import ndimage
from cut_sprites import P, background, pack

SHEET = 'villian/cactus-king.jpg'


def main():
    im = np.asarray(Image.open(P(SHEET)).convert('RGB')).astype(int)
    fg = ndimage.binary_opening(~background(im, 'checker'), iterations=1)
    lab, n = ndimage.label(ndimage.binary_dilation(fg, iterations=3))
    frames = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = (lab[sl] == i + 1) & fg[sl]
        if m.sum() < 8000:  # the title, the row labels and the frame numbers are all small
            continue
        ys, xs = sl
        frames.append({'sl': sl, 'm': m, 'cx': (xs.start + xs.stop) / 2, 'cy': (ys.start + ys.stop) / 2})
    state = lambda f: 'idle' if f['cy'] < 320 else 'attack' if f['cy'] < 770 else 'hurt'
    groups, sprites = {'idle': [], 'attack': [], 'hurt': []}, []
    for f in sorted(frames, key=lambda f: (round(f['cy'] / 120), f['cx'])):
        rgb = im[f['sl']]
        mx, mn = rgb.max(-1), rgb.min(-1)
        # checkerboard trapped between the arms and the body is not part of the cactus
        m = f['m'] & ~(((mx - mn) < 22) & (mn > 165))
        ys, xs = np.where(m)
        crop = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        rgba = np.zeros(m[crop].shape + (4,), np.uint8)
        rgba[..., :3] = rgb[crop]; rgba[..., 3] = np.where(m[crop], 255, 0)
        groups[state(f)].append(len(sprites))
        sprites.append(Image.fromarray(rgba))
    for k, v in groups.items():
        print(f'{k}: {len(v)} frames')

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
