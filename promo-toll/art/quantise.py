"""Downscale the game's own art and map it onto the film's ENDESGA-32 palette (Lab distance), with a 1 px ink outline.
Writes art/sprites.json (index strings, '.' = transparent) and enlarged previews. Run from the project folder."""
from PIL import Image, ImageEnhance
import numpy as np, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.join(HERE, '..', '..')
PAL = ['#be4a2f','#d77643','#ead4aa','#e4a672','#b86f50','#733e39','#3e2731','#a22633','#e43b44','#f77622','#feae34','#fee761','#63c74d','#3e8948','#265c42','#193c3e','#124e89','#0099db','#2ce8f5','#ffffff','#c0cbdc','#8b9bb4','#5a6988','#3a4466','#262b44','#181425','#ff0044','#68386c','#b55088','#f6757a','#e8b796','#c28569']
P = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for c in PAL], float)
def lab(rgb):
    c = rgb / 255.; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    xyz = c @ M.T / np.array([.9505, 1, 1.089])
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
PLAB = lab(P)
USE = [i for i in range(32) if i != 26]  # skip the neon red
def quant(path, h, sat=1.25, frame=None):
    im = Image.open(path)
    if frame is not None: im.seek(frame)
    im = im.convert('RGBA')
    bb = im.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox(); im = im.crop(bb)
    w = max(1, round(im.width * h / im.height))
    sm = im.resize((w, h), Image.Resampling.LANCZOS)
    rgbim = ImageEnhance.Contrast(ImageEnhance.Color(sm.convert('RGB')).enhance(sat)).enhance(1.1)
    rgb = np.array(rgbim).astype(float); al = np.array(sm)[..., 3]
    L = lab(rgb); d = ((L[..., None, :] - PLAB[None, None, USE]) ** 2).sum(-1)
    idx = np.array(USE)[d.argmin(-1)]; idx[al < 110] = -1
    H, W = idx.shape; out = np.full((H + 2, W + 2), -1); out[1:-1, 1:-1] = idx
    mm = out >= 0; ring = np.zeros_like(mm)
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]: ring |= np.roll(np.roll(mm, dy, 0), dx, 1)
    out[ring & ~mm] = 25
    return {'w': W + 2, 'h': H + 2, 'px': ''.join('.' if v < 0 else chr(48 + v) for v in out.flatten())}
g = lambda *p: os.path.join(GAME, *p)
A = {'hero_b': quant(g('charater', '1_knight.png'), 42), 'hero_o': quant(g('charater', '1_knight.png'), 22),
     'hero_s': quant(g('charater', '1_knight.png'), 30), 'rival1': quant(g('charater', '4_mage.png'), 30),
     'rival2': quant(g('charater', '3_ranger.png'), 30), 'rival1_o': quant(g('charater', '4_mage.png'), 20), 'rival2_o': quant(g('charater', '3_ranger.png'), 20), 'goblin': quant(g('heroes', 'monsters.gif'), 48, frame=0),
     'logo': quant(g('logo-badge.webp'), 92, sat=1.1)}
json.dump(A, open(os.path.join(HERE, 'sprites.json'), 'w'))
os.makedirs(os.path.join(HERE, 'preview'), exist_ok=True)
for k, v in A.items():
    im = Image.new('RGBA', (v['w'], v['h'])); im.putdata([(0, 0, 0, 0) if c == '.' else tuple(P[ord(c) - 48].astype(int)) + (255,) for c in v['px']])
    im.resize((v['w'] * 6, v['h'] * 6), Image.Resampling.NEAREST).save(os.path.join(HERE, 'preview', k + '.png'))
print({k: (v['w'], v['h']) for k, v in A.items()})
