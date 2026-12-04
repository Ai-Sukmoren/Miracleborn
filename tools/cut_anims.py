"""Cut the 3x3 character animation sheet into frames and add them to index.html's ART block as the 'anims' atlas.

usage: python tools/cut_anims.py "download (3).jpg"
Each panel (Knight, Torchbearer, Ranger, Brawler, Witch, Sage, Dwarf, Elder, Goblin) has a title line and up to
three rows of frames. Row 1 becomes the idle loop, rows 2-3 the action. Effects (fireballs, magic circle, shield)
are kept as 'fx' frames.
"""
import json, sys, os
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
import cut_sprites as cs

src = sys.argv[1]
im = np.asarray(Image.open(src).convert('RGB')).astype(int)
H, W = im.shape[:2]
mx, mn = im.max(-1), im.min(-1)
# grid paper and panel lines are low-saturation and not as bright as the stickers' white border
paper = (mx < 244) & ((mx - mn) < 26) & (mn > 120)

# panel boundaries: the dark divider lines (darker, low saturation, long)
dark = (mx < 120) & ((mx - mn) < 30)
colsum, rowsum = dark.sum(0), dark.sum(1)
vx = [x for x in range(W) if colsum[x] > H * 0.6]
hy = [y for y in range(H) if rowsum[y] > W * 0.6]
def groups(v, n):
    out, cur = [], []
    for x in v:
        if cur and x - cur[-1] > 3: out.append(int(np.mean(cur))); cur = []
        cur.append(x)
    if cur: out.append(int(np.mean(cur)))
    return out
vx, hy = groups(vx, W), groups(hy, H)
print('dividers x', vx, 'y', hy)
xs = [0] + vx + [W]; ys = [0] + hy + [H]
xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 50]
ys = [y for i, y in enumerate(ys) if i == 0 or y - ys[i - 1] > 50]
assert len(xs) == 4 and len(ys) == 4, (xs, ys)

frames, meta = [], []
for r in range(3):
    for c in range(3):
        x0, x1, y0, y1 = xs[c] + 4, xs[c + 1] - 4, ys[r] + 44, ys[r + 1] - 4  # skip the title line
        sub = im[y0:y1, x0:x1]
        p = paper[y0:y1, x0:x1]
        lab, _ = ndimage.label(p)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        bg = np.isin(lab, edge[edge > 0])
        fg = ndimage.binary_opening(~bg, iterations=1)
        g, n = ndimage.label(ndimage.binary_dilation(fg, iterations=1))
        items = []
        for i, sl in enumerate(ndimage.find_objects(g)):
            m = (g[sl] == i + 1) & fg[sl]
            if m.sum() < 300: continue
            rgba = np.zeros(m.shape + (4,), np.uint8); rgba[..., :3] = sub[sl]; rgba[..., 3] = np.where(m, 255, 0)
            items.append({'img': Image.fromarray(rgba), 'cy': (sl[0].start + sl[0].stop) / 2, 'cx': (sl[1].start + sl[1].stop) / 2, 'h': sl[0].stop - sl[0].start})
        # rows of frames: sort by height on the page; a jump of more than 45px starts a new row
        items.sort(key=lambda s: s['cy'])
        rows, cur = [], []
        for s in items:
            if cur and s['cy'] - cur[-1]['cy'] > 45: rows.append(cur); cur = []
            cur.append(s)
        rows.append(cur)
        print('  cys', [round(s['cy']) for s in items])
        hmax = max(s['h'] for s in items)
        prow = []
        for row in rows:
            ids = []
            for s in sorted(row, key=lambda s: s['cx']):
                ids.append(len(frames)); frames.append(s['img'])
                s['fx'] = s['h'] < hmax * 0.6
            prow.append(ids)
        fx = [len(frames) - len(items) + k for k, s in enumerate([s for row in rows for s in sorted(row, key=lambda s: s['cx'])]) if s['fx']]
        meta.append({'rows': prow, 'fx': fx})
        print(f'panel {r * 3 + c}: rows {[len(x) for x in prow]} fx {fx}')

frames = [cs.strip_sticker(f) for f in frames]  # no white sticker borders
atlas, rects = cs.pack(frames)
import io, base64, re
buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
atlas.save(cs.P('assets', 'atlas-anims.webp'), 'WEBP', quality=90, method=6, exact=True)
print('atlas', atlas.size, len(buf.getvalue()) // 1024, 'KB')
html_path = cs.P('index.html')
html = open(html_path, encoding='utf-8', newline='').read()
m = re.search(r'<!--ART--><script>/\* ART: [^*]*\*/const ART = (.*?);</script><!--/ART-->', html, re.S)
art = json.loads(m.group(1))
art['uri']['anims'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
art['meta']['anims'] = {'rects': rects, 'chars': meta}
block = '<!--ART--><script>/* ART: sprite atlases cut by tools/cut_sprites.py and tools/cut_anims.py */const ART = ' + json.dumps(art, separators=(',', ':')) + ';</script><!--/ART-->'
html = html[:m.start()] + block + html[m.end():]
open(html_path, 'w', encoding='utf-8', newline='').write(html)
print('index.html updated')
