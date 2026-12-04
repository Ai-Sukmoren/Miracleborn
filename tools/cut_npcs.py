"""Cut the NPC idle sheet (4 frames per character on a checkerboard) into an 'npcs' atlas in the ART block.

usage: python tools/cut_npcs.py [sheet.jpeg]
Each character becomes meta.npcs.chars[name] = [frame rect indexes]; the frames go in left-to-right order.
"""
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
from cut_sprites import background, pack, P

LEFT = ['dwarf_elder', 'archer', 'old_man', 'mage', 'maid', 'warrior', 'child', 'dwarf_smith', 'mercenary']
RIGHT = ['dwarf_pipe', 'scholar', 'aristocrat', 'rogue', 'bard', 'healer', 'alchemist', 'crystara', 'gunslinger']


def main(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    H, W = im.shape[:2]
    # mid-grey checker squares (~140 and ~190) and darker grey gutters (~106), all joined to the edges; grey inside a
    # character (armour, robes) sits behind its dark outline, so the fill can't reach it
    sat = im.max(-1) - im.min(-1)
    cand = (sat < 24) & (im.min(-1) > 95)
    lab, _ = ndimage.label(cand)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, edge[edge > 0])
    # the grey gutters and the title bar are not characters, and neither are the black labels
    fg = ndimage.binary_opening(~bg, iterations=1)
    groups, n = ndimage.label(ndimage.binary_dilation(fg, iterations=3))
    found = []
    for i, sl in enumerate(ndimage.find_objects(groups)):
        ys, xs = sl
        h, w = ys.stop - ys.start, xs.stop - xs.start
        if h < 55 or h > 160 or w > 160 or w < 25:
            continue  # labels, gutters, specks
        m = (groups[sl] == i + 1) & fg[sl]
        # keep the figure and what touches it (staffs, sparkles close by); drop bits of the black labels
        lab2, k = ndimage.label(ndimage.binary_dilation(m, iterations=2))
        if k > 1:
            sizes = ndimage.sum(m, lab2, range(1, k + 1))
            m &= np.isin(lab2, [j + 1 for j, s in enumerate(sizes) if s > 0.12 * sizes.max()])
        ys2, xs2 = np.where(m)
        if not len(ys2):
            continue
        crop = (slice(ys2.min(), ys2.max() + 1), slice(xs2.min(), xs2.max() + 1))
        m = m[crop]
        sl = (slice(ys.start + crop[0].start, ys.start + crop[0].stop), slice(xs.start + crop[1].start, xs.start + crop[1].stop))
        ys, xs = sl
        if m.shape[0] < 55:
            continue
        rgba = np.zeros(m.shape + (4,), np.uint8)
        rgba[..., :3] = im[sl]; rgba[..., 3] = np.where(m, 255, 0)
        found.append({'img': Image.fromarray(rgba), 'cy': (ys.start + ys.stop) / 2, 'cx': (xs.start + xs.stop) / 2})
    # rows of the sheet: 4 frames on the left half, 4 on the right
    found.sort(key=lambda s: s['cy'])
    rows, cur = [], []
    for s in found:
        if cur and s['cy'] - np.mean([c['cy'] for c in cur]) > 45:
            rows.append(cur); cur = []
        cur.append(s)
    rows.append(cur)
    sprites, chars = [], {}
    mid = W * 0.5
    for r, row in enumerate(rows):
        for side, names in ((0, LEFT), (1, RIGHT)):
            frames = sorted([s for s in row if (s['cx'] > mid) == bool(side)], key=lambda s: s['cx'])
            if r >= len(names) or not frames:
                continue
            chars[names[r]] = list(range(len(sprites), len(sprites) + len(frames)))
            sprites += [s['img'] for s in frames]
    for name, idx in chars.items():
        print(f'{name}: {len(idx)} frames')
    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-npcs.webp'), 'WEBP', quality=90, method=6, exact=True)
    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (.*?);</script><!--/ART-->', html, re.S)
    art = json.loads(m.group(1))
    art['uri']['npcs'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['npcs'] = {'rects': rects, 'chars': chars}
    block = '<script>/* ART: sprite atlases cut by tools/cut_sprites.py, tools/cut_anims.py and tools/cut_npcs.py */const ART = ' + json.dumps(art, separators=(',', ':')) + ';</script>'
    html = re.sub(r'<!--ART-->.*?<!--/ART-->', lambda _: '<!--ART-->' + block + '<!--/ART-->', html, flags=re.S)
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print(f'npcs atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB; index.html updated')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else P('image_f74215b1.jpeg'))
