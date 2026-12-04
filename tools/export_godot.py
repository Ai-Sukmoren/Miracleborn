"""Export the game's art from index.html's ART block into the Godot project as plain PNG files,
with a frames.json per animated character (animation name -> frame files, speed, loop).

usage: python tools/export_godot.py
Writes  godot/assets/...
"""
import base64, io, json, os, re, shutil
from PIL import Image
from cut_sprites import P

OUT = P('godot', 'assets')
LOOP = {'idle', 'walk', 'run'}
FPS = {'idle': 8, 'walk': 10, 'run': 14, 'attack': 16, 'skill': 14, 'hurt': 12, 'death': 9, 'jump': 14, 'land': 12, 'guard': 12, 'recover': 10}


def atlas(art, name):
    im = Image.open(io.BytesIO(base64.b64decode(art['uri'][name].split(',', 1)[1]))).convert('RGBA')
    return [im.crop((x, y, x + w, y + h)) for x, y, w, h in art['meta'][name]['rects']]


def write_char(folder, frames, sets):
    d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True)
    manifest = {}
    # one canvas size for every frame, feet on the bottom edge, so poses swap without jumping
    used = [i for ids in sets.values() for i in ids]
    cw, ch = max(frames[i].size[0] for i in used), max(frames[i].size[1] for i in used)
    frames = dict(frames) if isinstance(frames, dict) else {i: f for i, f in enumerate(frames)}
    for i in used:
        if frames[i].size != (cw, ch):
            c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); c.paste(frames[i], ((cw - frames[i].size[0]) // 2, ch - frames[i].size[1])); frames[i] = c
    for name, ids in sets.items():
        files = []
        for k, i in enumerate(ids):
            fn = f'{name}_{k:02d}.png'; frames[i].save(os.path.join(d, fn)); files.append(fn)
        manifest[name] = {'files': files, 'fps': FPS.get(name, 10), 'loop': name in LOOP}
    json.dump(manifest, open(os.path.join(d, 'frames.json'), 'w'), indent=1)
    print(folder, {k: len(v['files']) for k, v in manifest.items()})


def main():
    html = open(P('index.html'), encoding='utf-8').read()
    art = json.loads(re.search(r'const ART = (\{.*?\});(?=\r?\n)', html).group(1))
    # clear only what this script writes (fonts, map.json and anything else in assets stay)
    for sub in ('heroes', 'monsters', 'bosses', 'villains', 'portraits', 'scenery', 'ui'):
        if os.path.isdir(os.path.join(OUT, sub)): shutil.rmtree(os.path.join(OUT, sub))
    os.makedirs(OUT, exist_ok=True)

    anims = atlas(art, 'anims'); chars = art['meta']['anims']['chars']
    # the six heroes: the Gladiator has a full sheet; the others have idle, attack and (for casters) a spell effect
    for ci, c in enumerate(chars[:6]):
        sets = dict(c['sets']) if c.get('sets') else {'idle': c['rows'][0], 'attack': [i for row in c['rows'][1:] for i in row if i not in c.get('fx', [])]}
        if c.get('fx') and not c.get('sets'): sets['fx'] = c['fx']
        write_char('heroes/%s' % c['name'].lower(), anims, sets)
    for ci, key in [(6, 'goblin'), (7, 'orc'), (8, 'lich')]:
        c = chars[ci]
        write_char('monsters/' + key, anims, {'idle': c['rows'][0], 'attack': [i for row in c['rows'][1:] for i in row]})
    cactus = atlas(art, 'cactus')
    write_char('bosses/cactus_king', cactus, art['meta']['cactus']['groups'])
    tb = atlas(art, 'tboss')
    for key, ids in art['meta']['tboss']['groups'].items():
        write_char('bosses/' + key, tb, {'idle': ids})
    va = atlas(art, 'vanims'); rows = art['meta']['vanims']['rows']; k = 0
    for i, n in enumerate(rows):
        write_char('villains/roamer_%d' % i, va, {'idle': list(range(k, k + n))}); k += n
    # standing portraits of the heroes
    stand = atlas(art, 'chars')
    d = os.path.join(OUT, 'portraits'); os.makedirs(d)
    for i, c in enumerate(chars[:6]): stand[i].save(os.path.join(d, c['name'].lower() + '.png'))

    # scenery: every tree, bush, rock and flower, every building and stall, the logs and fences
    nat = atlas(art, 'nature')
    d = os.path.join(OUT, 'scenery'); os.makedirs(d)
    for i, im in enumerate(nat): im.save(os.path.join(d, f'nature_{i:02d}.png'))
    for sheet in ('buildings', 'stalls', 'logs'):
        for i, im in enumerate(atlas(art, sheet)): im.save(os.path.join(d, f'{sheet}_{i:02d}.png'))
    nat_src = re.search(r'const NAT = (\{[^}]*\})', html).group(1)
    groups = {k: [int(x) for x in v.split(',') if x.strip()] for k, v in re.findall(r'(\w+): \[([^\]]*)\]', nat_src)}
    json.dump({'nature': groups, 'counts': {s: len(art['meta'][s]['rects']) for s in ('nature', 'buildings', 'stalls', 'logs')}}, open(os.path.join(d, 'scenery.json'), 'w'))
    print('scenery groups', {k: len(v) for k, v in groups.items()})

    ui = os.path.join(OUT, 'ui'); os.makedirs(ui)
    Image.open(P('logo-badge.webp')).convert('RGBA').save(os.path.join(ui, 'logo.png'))
    Image.open(P('logo-badge.webp')).convert('RGBA').resize((256, 256), Image.LANCZOS).save(os.path.join(ui, 'icon.png'))
    print('done ->', OUT)


if __name__ == '__main__':
    main()
