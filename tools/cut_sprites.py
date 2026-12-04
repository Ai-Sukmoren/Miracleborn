"""Cut the art sheets into transparent sprites, pack them into WebP atlases and embed them in index.html.

usage: python tools/cut_sprites.py
Reads   elements/*.jpg (buildings, stalls, nature), the character sticker sheet, assets/hero-sheet.png
Writes  assets/atlas-*.webp, assets/atlas.json, and the ART block in index.html (between the ART markers)
"""
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
P = lambda *a: os.path.join(ROOT, *a)

SHEETS = {
    'buildings': ('elements/40231c89322d11dd2842d866c062ef0f.jpg', 'white'),
    'stalls': ('elements/50483ede4a1f9d7975445aa507599c9e.jpg', 'white'),
    'nature': ('elements/650c3a942ee23dcdfbbf6122a1fb0c4c.jpg', 'white'),
    'chars': ('bebb056ca4254c98d1faa0c166f2b7f1.jpg', 'paper'),
    'logs': ('cc5ac61d90851e70e3a8b934b3f34c74.jpg', 'checker'),
    # the villains' animation frames (wraith, ghoul, antlered beast)
    'vanims': ('download (4).jpg', 'white'),
    # one villain per picture: the whole figure (with its ground shadow) becomes one sprite
    'villains': (['villian/101f641d13bc24e25ffb74d049f5b286.jpg', 'villian/436d7e9e35c567bb72a5d179ca720116.jpg', 'villian/ee8111ec8b5cb30a55487b9d1c8e8f2f.jpg'], 'single'),
}


def background(im, kind):
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    mx, mn = im.max(-1), im.min(-1)
    sat = mx - mn
    if kind == 'white':
        # white paper plus the soft lavender-grey drop shadows
        cand = (mn > 228) | ((sat < 30) & (mn > 188) & (B >= R - 6))
    elif kind == 'checker':
        # a baked-in transparency checkerboard: white and light grey squares
        cand = (sat < 22) & (mn > 165)
    else:
        # grid paper; the stickers' white border (brighter) stops the fill
        cand = (mx < 243) & (sat < 26) & (mn > 150)
    lab, _ = ndimage.label(cand)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    return np.isin(lab, edge[edge > 0])


def strip_sticker(img):
    """Remove a sticker's white border: whitish pixels connected to the outside. The dark pixel outline keeps the
    white details inside the character (eyes, beards, light robes) safe."""
    a = np.asarray(img).copy()
    rgb = a[..., :3].astype(int)
    solid = a[..., 3] > 0
    whitish = solid & (rgb.min(-1) > 170) & (rgb.max(-1) - rgb.min(-1) < 45)
    outside = ndimage.binary_dilation(~solid, iterations=1)
    lab, n = ndimage.label(whitish)
    edge = np.unique(lab[outside & whitish])
    border = np.isin(lab, edge[edge > 0])
    # the soft grey fringe the JPG left between the white border and the outline
    fringe = ndimage.binary_dilation(border, iterations=1) & solid & (rgb.min(-1) > 120) & (rgb.max(-1) - rgb.min(-1) < 40) & ~border
    a[..., 3] = np.where(border | fringe, 0, a[..., 3])
    return Image.fromarray(a)


def cut_single(paths):
    out = []
    for path in paths:
        im = np.asarray(Image.open(P(path)).convert('RGB')).astype(int)
        bg = background(im, 'white')
        fg = ndimage.binary_opening(~bg, iterations=1)
        lab, n = ndimage.label(fg)
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 60])
        ys, xs = np.where(fg)
        sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        rgba = np.zeros(fg[sl].shape + (4,), np.uint8)
        rgba[..., :3] = im[sl]; rgba[..., 3] = np.where(fg[sl], 255, 0)
        out.append({'img': Image.fromarray(rgba)})
    return out, [len(out)]


def cut_vanims(path):
    # rows 1-2 (wraith, ghoul) separate cleanly; the antlered beasts in row 3 touch, so split them into five columns
    sprites, _ = cut(path, 'white')
    top = [s for s in sprites if s['cy'] < 720]
    im = np.asarray(Image.open(P(path)).convert('RGB')).astype(int)
    fg = ~background(im, 'white')
    xs = [0, 250, 440, 632, 815, im.shape[1]]
    for a, b in zip(xs, xs[1:]):
        m = fg[720:, a:b].copy()
        lab, n = ndimage.label(m)
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 0.08 * sizes.max()])  # drop slivers of the neighbours
        ys, xx = np.where(m)
        sl = (slice(ys.min(), ys.max() + 1), slice(xx.min(), xx.max() + 1))
        rgba = np.zeros(m[sl].shape + (4,), np.uint8)
        rgba[..., :3] = im[720:, a:b][sl]; rgba[..., 3] = np.where(m[sl], 255, 0)
        top.append({'img': Image.fromarray(rgba)})
    # white paper trapped between legs and under bodies is not part of the creature
    for s in top:
        a = np.asarray(s['img']).copy()
        rgb = a[..., :3].astype(int)
        white = (rgb.min(-1) > 225) & (rgb.max(-1) - rgb.min(-1) < 22)
        a[..., 3] = np.where(white, 0, a[..., 3])
        s['img'] = Image.fromarray(a)
    return top, [6, 7, 5]


def cut(path, kind, min_area=500, grow=2):
    im = np.asarray(Image.open(P(path)).convert('RGB')).astype(int)
    bg = background(im, kind)
    fg = ndimage.binary_opening(~bg, iterations=1)
    groups, n = ndimage.label(ndimage.binary_dilation(fg, iterations=grow))
    out = []
    for i, sl in enumerate(ndimage.find_objects(groups)):
        m = (groups[sl] == i + 1) & fg[sl]
        if m.sum() < min_area:
            continue
        rgba = np.zeros(m.shape + (4,), np.uint8)
        rgba[..., :3] = im[sl]
        rgba[..., 3] = np.where(m, 255, 0)
        ys, xs = sl
        out.append({'img': Image.fromarray(rgba), 'cy': (ys.start + ys.stop) / 2, 'cx': (xs.start + xs.stop) / 2, 'h': ys.stop - ys.start})
    # reading order: rows (centres within a third of a sprite height), then left to right
    out.sort(key=lambda s: s['cy'])
    rows, cur = [], []
    for s in out:
        if cur and s['cy'] - np.mean([c['cy'] for c in cur]) > 0.45 * np.median([c['h'] for c in cur]):
            rows.append(cur); cur = []
        cur.append(s)
    rows.append(cur)
    ordered = [s for r in rows for s in sorted(r, key=lambda s: s['cx'])]
    return ordered, [len(r) for r in rows]


def bleed(img):
    """Give every transparent pixel the colour of its nearest visible pixel. Otherwise the hidden paper colour
    (near white) blends into the edges when the board scales a sprite down, and shows as a thin white line."""
    a = np.asarray(img).copy()
    clear = a[..., 3] == 0
    if clear.any() and (~clear).any():
        _, (iy, ix) = ndimage.distance_transform_edt(clear, return_indices=True)
        a[..., :3] = a[iy, ix, :3]
    return Image.fromarray(a)


def pack(sprites, width=1024, pad=2):
    x = y = rowh = 0
    rects = []
    for s in sprites:
        w, h = s.size
        if x + w + pad > width:
            x, y, rowh = 0, y + rowh + pad, 0
        rects.append((x, y, w, h))
        x += w + pad; rowh = max(rowh, h)
    atlas = Image.new('RGBA', (width, y + rowh), (0, 0, 0, 0))
    for s, (x, y, w, h) in zip(sprites, rects):
        atlas.paste(s, (x, y))
    return bleed(atlas), rects


def main():
    meta, uris = {}, {}
    for name, (path, kind) in SHEETS.items():
        sprites, rows = cut_vanims(path) if name == 'vanims' else cut_single(path) if kind == 'single' else cut(path, kind, min_area=150 if name == 'nature' else 500)
        if kind == 'paper':
            for s in sprites: s['img'] = strip_sticker(s['img'])  # the character stickers lose their white border
        imgs = [s['img'] for s in sprites]
        atlas, rects = pack(imgs)
        buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
        atlas.save(P('assets', f'atlas-{name}.webp'), 'WEBP', quality=90, method=6, exact=True)
        uris[name] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
        meta[name] = {'rows': rows, 'rects': rects}
        print(f'{name}: {len(rects)} sprites in rows {rows}, atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')
    with open(P('assets', 'atlas.json'), 'w') as f:
        json.dump(meta, f)
    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    # keep atlases made by other tools (the character animations from tools/cut_anims.py)
    old = re.search(r'const ART = (.*?);</script><!--/ART-->', html, re.S)
    if old:
        prev = json.loads(old.group(1))
        for k in prev['uri']:
            if k not in uris: uris[k] = prev['uri'][k]; meta[k] = prev['meta'][k]
    block = '<script>/* ART: sprite atlases cut by tools/cut_sprites.py and tools/cut_anims.py */const ART = ' + json.dumps({'uri': uris, 'meta': meta}, separators=(',', ':')) + ';</script>'
    start, end = '<!--ART-->', '<!--/ART-->'
    if start in html:
        html = re.sub(re.escape(start) + '.*?' + re.escape(end), lambda m: start + block + end, html, flags=re.S)
    else:
        anchor = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
        html = html.replace(anchor, anchor + '\n' + start + block + end, 1)
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
