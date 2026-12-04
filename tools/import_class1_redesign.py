"""Pack the six transparent 4x4 redesign sheets into the game's embedded atlases.

Run: python tools/import_class1_redesign.py
Keeps monster frames and stable hero IDs. Source PNGs are never changed.
"""
import base64
import io
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image
from cut_sprites import pack

ROOT = Path(__file__).resolve().parents[1]
NAMES = ['gladiator', 'duelist', 'bowman', 'caster', 'conjurer', 'tinkerer']
STATES = ['idle', 'attack', 'hurt', 'death']
IDLE_HEIGHT = 132  # px in the 160 px game cell; the five other classes came out at 121-140 before this was fixed


def boundaries(counts):
    """Find transparent gutters close to quarter divisions (AI grids vary slightly)."""
    size = len(counts)
    cuts = [0]
    for k in range(1, 4):
        center = round(size * k / 4)
        radius = round(size / 4 * .13)
        candidates = range(center - radius, center + radius + 1)
        cuts.append(min(candidates, key=lambda i: (counts[i], abs(i - center))))
    return cuts + [size]


def frames(path):
    im = Image.open(path).convert('RGBA')
    # Generated cutouts contain almost-invisible matte residue; hard alpha suits
    # the game's pixel sprites and prevents colored fringes on bright terrain.
    rgba = np.asarray(im).copy()
    rgba[..., 3] = np.where(rgba[..., 3] >= 128, 255, 0)
    im = Image.fromarray(rgba)
    alpha = np.asarray(im.getchannel('A'))
    ys = boundaries((alpha > 32).sum(axis=1))
    extracted = []
    # Preserve a common pivot/scale; never scale individual poses to fill a cell.
    for row in range(4):
        xs = boundaries((alpha[ys[row]:ys[row + 1]] > 32).sum(axis=0))
        for col in range(4):
            cell = im.crop((xs[col], ys[row], xs[col + 1], ys[row + 1]))
            box = cell.getchannel('A').getbbox()
            if box is None:
                raise ValueError(f'Empty {path.name} frame {row},{col}')
            crop = cell.crop(box)
            pivot = im.width * (col + .5) / 4 - xs[col] - box[0]
            extracted.append((crop, pivot))
    # Every class stands the same height in game: scale so the first idle pose is IDLE_HEIGHT px tall.
    # (Fitting the widest pose instead made the Bowman, whose death pose lies flat, ~15% smaller than the rest.)
    # A pose that would still spill out of the 160 px cell (a wide fall, a long swing) is shrunk on its own.
    scale = IDLE_HEIGHT / extracted[0][0].height
    result = []
    for crop, pivot in extracted:
        s = min(scale, 78 / max(pivot, crop.width - pivot), 152 / crop.height)
        resized = crop.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))), Image.Resampling.NEAREST)
        pivot *= s / scale
        canvas = Image.new('RGBA', (160, 160))
        canvas.paste(resized, (round(80 - pivot * scale), 156 - resized.height))
        result.append(canvas)
    return result


def decode(art, name):
    im = Image.open(io.BytesIO(base64.b64decode(art['uri'][name].split(',', 1)[1]))).convert('RGBA')
    return [im.crop((x, y, x+w, y+h)) for x, y, w, h in art['meta'][name]['rects']]


def encode(art, name, sprites):
    atlas, rects = pack(sprites)
    buffer = io.BytesIO()
    atlas.save(buffer, 'WEBP', lossless=True, method=6, exact=True)
    (ROOT / 'assets' / f'atlas-{name}.webp').write_bytes(buffer.getvalue())
    art['uri'][name] = 'data:image/webp;base64,' + base64.b64encode(buffer.getvalue()).decode()
    art['meta'][name]['rects'] = rects
    print(f'{name}: {len(rects)} frames, {atlas.size}, {len(buffer.getvalue()) // 1024} KB')


def main():
    path = ROOT / 'index.html'
    html = path.read_bytes().decode('utf-8')
    match = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(match[1])
    previous = decode(art, 'anims')
    original_chars = art['meta']['anims']['chars']
    sprites, chars, stands = [], [], decode(art, 'chars')
    for ci, name in enumerate(NAMES):
        fs = frames(ROOT / 'assets' / 'class-1-animations' / f'{name}.png')
        base = len(sprites)
        sets = {state: list(range(base + row*4, base + row*4+4)) for row, state in enumerate(STATES)}
        # No separate walk/guard art was requested: idle is a neutral fallback.
        sets['walk'] = sets['idle']
        sets['guard'] = [sets['idle'][0]] * 4
        sets['skill'] = sets['attack']
        chars.append({'name': original_chars[ci].get('name', name.title()),
                      'rows': [sets['idle'], sets['attack']], 'sets': sets, 'fx': [],
                      'pixelArt': True})
        sprites.extend(fs)
        stands[ci] = fs[0]
    for char in original_chars[6:]:
        used = sorted({i for row in char['rows'] for i in row} | set(char.get('fx', [])) |
                      {i for seq in char.get('sets', {}).values() for i in seq})
        remap = {old: len(sprites) + j for j, old in enumerate(used)}
        sprites.extend(previous[i] for i in used)
        copy = {**char, 'rows': [[remap[i] for i in row] for row in char['rows']],
                'fx': [remap[i] for i in char.get('fx', [])]}
        if 'sets' in char:
            copy['sets'] = {key: [remap[i] for i in seq] for key, seq in char['sets'].items()}
        chars.append(copy)
    art['meta']['anims']['chars'] = chars
    encode(art, 'anims', sprites)
    encode(art, 'chars', stands)
    html = html[:match.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[match.end():]
    path.write_bytes(html.encode('utf-8'))
    print('Embedded redesign updated; monster identities preserved.')


if __name__ == '__main__':
    main()
