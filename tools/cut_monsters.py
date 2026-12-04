"""Make the ordinary battle monsters from the animated enemy GIF (hooded goblin, armoured orc, skeleton lich; six frames
each, in that order) and put them in the 'anims' atlas after the six heroes, as characters 6, 7 and 8.

usage: python tools/cut_monsters.py
Reads   heroes/monsters.gif
Writes  assets/atlas-anims.webp and the 'anims' entry of the ART block (the heroes' frames are kept as they are)
"""
import base64, io, json, re
from PIL import Image, ImageSequence
from cut_sprites import P, pack

GIF = 'heroes/monsters.gif'
NAMES = ['Goblin', 'Orc', 'Lich']
# each monster's six frames: the idle stance, and the attack swing
PLAN = {'idle': [0, 5], 'act': [1, 2, 3, 4]}


def main():
    gif = [f.convert('RGBA') for f in ImageSequence.Iterator(Image.open(P(GIF)))]
    assert len(gif) == 18, len(gif)
    crops = []
    for f in gif:
        bbox = f.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        crops.append(f.crop(bbox))

    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))
    meta = art['meta']['anims']
    sheet = Image.open(io.BytesIO(base64.b64decode(art['uri']['anims'].split(',', 1)[1]))).convert('RGBA')
    old = [sheet.crop((x, y, x + w, y + h)) for x, y, w, h in meta['rects']]

    sprites, chars = [], []
    for c in meta['chars'][:6]:  # the heroes, unchanged
        used = sorted({i for row in c['rows'] for i in row} | set(c.get('fx', [])))
        remap = {}
        for i in used:
            remap[i] = len(sprites); sprites.append(old[i])
        chars.append({**c, 'rows': [[remap[i] for i in row] for row in c['rows']], 'fx': [remap[i] for i in c.get('fx', [])]})
    for k, name in enumerate(NAMES):
        base = len(sprites)
        sprites.extend(crops[k * 6:(k + 1) * 6])
        chars.append({'name': name, 'rows': [[base + i for i in PLAN['idle']], [base + i for i in PLAN['act']]], 'fx': []})
    atlas, rects = pack(sprites)
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', 'atlas-anims.webp'), 'WEBP', quality=90, method=6, exact=True)
    art['uri']['anims'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    art['meta']['anims'] = {**meta, 'rects': rects, 'chars': chars}
    print(f'anims: {len(chars)} characters, {len(rects)} frames, atlas {atlas.size}, {len(buf.getvalue()) // 1024} KB')
    html = html[:m.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
