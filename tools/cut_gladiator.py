"""Cut the Gladiator's full animation sheet and make it hero 0's art.

The sheet has labelled strips (idle, walk, run, attack, skill, take damage, death, jump, land, guard, recover) on a
baked-in transparency checkerboard. Each label (a dark brown box) starts a strip; the strip runs right to the next label
in the same row, and down from the label to the next row of labels.

Every frame goes on one canvas size with the feet on the bottom edge and the body centred, so poses swap in place.
The 'anims' atlas gets the frames as hero 0 (with named sets for each animation); the 'chars' atlas gets the first idle
frame as the Gladiator's standing sprite. The other characters' frames are kept as they are.

usage: python tools/cut_gladiator.py
Reads   heroes/gladiator.png
Writes  assets/atlas-anims.webp, assets/atlas-chars.webp and both entries of the ART block in index.html
"""
import base64, io, json, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from cut_sprites import P, background, pack

SHEET = 'heroes/gladiator.png'
HERO = 0
# the strips in reading order (row by row, left to right) and how many frames each one really holds
# (the sheet's labels say walk 8, skill 12, death 8, but it draws 9, 11 and 7)
STRIPS = [('idle', 8), ('walk', 9), ('run', 8), ('attack', 12), ('skill', 11), ('hurt', 6), ('death', 7),
          ('jump', 6), ('land', 4), ('guard', 4), ('recover', 6)]


def labels(im):
    """The dark label boxes: (x0, y0, x1, y1), sorted into rows then left to right."""
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    dark = (im.max(-1) < 90) & (R >= B)
    lab, n = ndimage.label(ndimage.binary_closing(dark, iterations=2))
    boxes = []
    for sl in ndimage.find_objects(lab):
        ys, xs = sl
        w, h = xs.stop - xs.start, ys.stop - ys.start
        if w > 120 and 18 < h < 60 and w > 3 * h:
            boxes.append((xs.start, ys.start, xs.stop, ys.stop))
    boxes.sort(key=lambda b: b[1])
    rows = []
    for b in boxes:
        if rows and abs(rows[-1][0][1] - b[1]) < 40: rows[-1].append(b)
        else: rows.append([b])
    return [sorted(r) for r in rows]


def split(prof, k):
    """Cut a strip's column profile into k frames: at the empty gaps, then fix the count."""
    on = prof > 0
    segs, x = [], 0
    while x < len(on):
        if on[x]:
            s = x
            while x < len(on) and on[x]: x += 1
            segs.append([s, x])
        x += 1
    # little bits (sparks, dust) join their neighbour
    merged = True
    while merged and len(segs) > 1:
        merged = False
        for i, (a, b) in enumerate(segs):
            if b - a < 22:
                j = i - 1 if i == len(segs) - 1 or (i > 0 and a - segs[i - 1][1] < segs[i + 1][0] - b) else i + 1
                lo, hi = min(i, j), max(i, j)
                segs[lo] = [segs[lo][0], segs[hi][1]]; del segs[hi]; merged = True; break
    while len(segs) > k:  # two frames' effects touching: join the closest pair
        i = min(range(len(segs) - 1), key=lambda i: segs[i + 1][0] - segs[i][1])
        segs[i] = [segs[i][0], segs[i + 1][1]]; del segs[i + 1]
    while len(segs) < k:  # frames touching: split the widest at its thinnest column
        i = max(range(len(segs)), key=lambda i: segs[i][1] - segs[i][0])
        a, b = segs[i]; w = b - a
        c = a + int(w * 0.25) + int(np.argmin(prof[a + int(w * 0.25): a + int(w * 0.75)]))
        segs[i:i + 1] = [[a, c], [c, b]]
    return segs


def grid(prof, k):
    """The frames sit on an even grid: cut near each expected boundary, at the emptiest column."""
    xs = np.where(prof > 0)[0]; lo, hi = int(xs.min()), int(xs.max()) + 1
    step = (hi - lo) / k
    cuts = [lo]
    for j in range(1, k):
        g = lo + step * j; a, b = int(g - step * 0.3), int(g + step * 0.3)
        cuts.append(a + int(np.argmin(prof[a:b])))
    cuts.append(hi)
    return [[cuts[j], cuts[j + 1]] for j in range(k)]


def bodies(band, rgb, k):
    """Find each frame's body by its warm colours (cape, armour trim, skin, hair), then cut between neighbours at the
    emptiest column. Effects (blue, purple, white, dust) don't count as bodies, so they can't merge or split frames."""
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    warm = band & (R - np.maximum(G, B) > 35)
    lab, n = ndimage.label(ndimage.binary_dilation(warm, iterations=4))
    sizes = ndimage.sum(warm, lab, range(1, n + 1))
    cs = []
    for i, sz in enumerate(sizes):
        if sz < 120: continue
        xs = np.where((lab == i + 1).any(0))[0]
        cs.append([float((xs.min() + xs.max()) / 2), float(sz)])
    cs.sort()
    while len(cs) > k:  # two warm blobs of one frame (a sword arm, a cape tip): join the closest pair
        i = min(range(len(cs) - 1), key=lambda i: cs[i + 1][0] - cs[i][0])
        a, b = cs[i], cs[i + 1]; cs[i] = [(a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1]]; del cs[i + 1]
    while len(cs) < k:  # a body hidden under an effect's colour (the purple flash): it sits in the widest gap
        i = max(range(len(cs) - 1), key=lambda i: cs[i + 1][0] - cs[i][0])
        cs.insert(i + 1, [(cs[i][0] + cs[i + 1][0]) / 2, 1.0])
    prof = band.sum(0)
    xs = np.where(prof > 0)[0]
    cuts = [int(xs.min())]
    for i in range(k - 1):
        a, b = cs[i][0], cs[i + 1][0]; g = (b - a) * 0.3
        lo, hi = int((a + b) / 2 - g), int((a + b) / 2 + g)
        cuts.append(lo + int(np.argmin(prof[lo:hi])))
    cuts.append(int(xs.max()) + 1)
    return [[cuts[j], cuts[j + 1]] for j in range(k)]


def keep_near(m):
    """Drop stray specks: keep the body and anything big, or close to the body (dust, sparks, effects)."""
    lab, n = ndimage.label(m)
    if n <= 1: return m
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    main = int(np.argmax(sizes)) + 1
    near = ndimage.binary_dilation(lab == main, iterations=28)
    keep = [i + 1 for i, sz in enumerate(sizes) if sz >= 220 or (near & (lab == i + 1)).any()]
    return np.isin(lab, keep)


def cut():
    im = np.asarray(Image.open(P(SHEET)).convert('RGB')).astype(int)
    H, W = im.shape[:2]
    fg = ndimage.binary_opening(~background(im, 'checker'), iterations=1)
    lab, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 25])
    rows = labels(im)
    flat = [(r, b) for r, row in enumerate(rows) for b in row]
    if len(flat) != len(STRIPS):
        sys.exit(f'found {len(flat)} labels, expected {len(STRIPS)}: {rows}')
    frames = {}
    for (name, k), (r, (lx0, ly0, lx1, ly1)) in zip(STRIPS, flat):
        row = rows[r]
        x1 = next((b[0] for b in row if b[0] > lx0), W)
        y0 = ly1 + 2
        y1 = rows[r + 1][0][1] - 2 if r + 1 < len(rows) else H
        # the label's own row can hold the tops of tall frames, so the strip starts just under the label
        band = fg[y0:y1, lx0 - 12 if lx0 > 12 else 0:x1 - 6]
        bx0 = lx0 - 12 if lx0 > 12 else 0
        segs = bodies(band, im[y0:y1, bx0:x1 - 6], k)
        out = []
        for a, b in segs:
            m = keep_near(band[:, a:b])
            ys, xs = np.where(m)
            rgb = im[y0:y1, bx0 + a:bx0 + b]
            crop = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            mm = m[crop]
            mx, mn = rgb[crop].max(-1), rgb[crop].min(-1)
            mm = mm & ~(((mx - mn) < 18) & (mn > 215))  # checkerboard caught between limbs
            rgba = np.zeros(mm.shape + (4,), np.uint8)
            rgba[..., :3] = rgb[crop]; rgba[..., 3] = np.where(mm, 255, 0)
            # the body's centre: weight the solid, saturated pixels (armour, cape, skin) over pale effects
            sat = (mx - mn) * mm
            cx = float((sat.sum(0) * np.arange(mm.shape[1])).sum() / max(1, sat.sum()))
            out.append((Image.fromarray(rgba), cx))
        frames[name] = out
        print(f'{name}: {len(out)} frames  (strip x {lx0}-{x1}, y {y0}-{y1})')
    # one canvas for all: body centre on the middle line, feet on the bottom edge
    left = max(cx for fs in frames.values() for _, cx in fs)
    right = max(s.size[0] - cx for fs in frames.values() for s, cx in fs)
    cw, ch = int(np.ceil(left + right)) + 2, max(s.size[1] for fs in frames.values() for s, _ in fs) + 1
    padded = {}
    for name, fs in frames.items():
        padded[name] = []
        for s, cx in fs:
            c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); c.paste(s, (int(round(left - cx)) + 1, ch - s.size[1])); padded[name].append(c)
    print(f'canvas {cw}x{ch}')
    stand = frames['idle'][0][0]
    return padded, stand


def from_atlas(uri, rects):
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGBA')
    return [im.crop((x, y, x + w, y + h)) for x, y, w, h in rects]


def main():
    sets, stand = cut()
    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))

    # ---- anims: hero 0 from the new sheet, everyone else as they were
    meta = art['meta']['anims']
    old = from_atlas(art['uri']['anims'], meta['rects'])
    sprites, chars = [], []
    for ci, c in enumerate(meta['chars']):
        if ci == HERO:
            named = {}
            for name, fs in sets.items():
                named[name] = list(range(len(sprites), len(sprites) + len(fs))); sprites.extend(fs)
            chars.append({'name': c.get('name', 'Gladiator'), 'rows': [named['idle'], named['attack']], 'fx': [], 'sets': named})
            continue
        used = sorted({i for row in c['rows'] for i in row} | set(c.get('fx', [])) | {i for v in c.get('sets', {}).values() for i in v})
        remap = {}
        for i in used:
            remap[i] = len(sprites); sprites.append(old[i])
        cc = {**c, 'rows': [[remap[i] for i in row] for row in c['rows']], 'fx': [remap[i] for i in c.get('fx', [])]}
        if 'sets' in c: cc['sets'] = {k: [remap[i] for i in v] for k, v in c['sets'].items()}
        chars.append(cc)
    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-anims.webp'), 'WEBP', quality=90, method=6, exact=True)
    art['uri']['anims'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['anims'] = {**meta, 'rects': rects, 'chars': chars}
    print(f'anims: {len(rects)} frames, atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')

    # ---- chars: the standing sprite
    cm = art['meta']['chars']
    stands = from_atlas(art['uri']['chars'], cm['rects'])
    stands[HERO] = stand
    atlas, rects = pack(stands)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-chars.webp'), 'WEBP', quality=90, method=6, exact=True)
    art['uri']['chars'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['chars'] = {**cm, 'rects': rects}

    html = html[:m.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
