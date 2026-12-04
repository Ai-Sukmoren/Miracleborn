"""Swap the Gladiator's idle loop (and standing sprite) for the frames of an animated GIF.

The new frames are scaled so the knight stands as tall as the old idle frames, then placed on the same canvas with
the feet on the bottom edge and the body centred where the old idle body was, so idle -> walk/attack swaps in place.
One scale and offset for all frames, so the GIF's own motion is kept. Other animations and heroes are untouched.

usage: python tools/swap_gladiator_idle.py [gif]   (default heroes/knight-idle.gif)
Writes assets/atlas-anims.webp, assets/atlas-chars.webp and both entries of the ART block in index.html
"""
import base64, io, json, re, sys
import numpy as np
from PIL import Image, ImageSequence
from cut_sprites import P, pack

HERO = 0


def from_atlas(uri, rects):
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert('RGBA')
    return [im.crop((x, y, x + w, y + h)) for x, y, w, h in rects]


def bbox_union(ims):
    bs = [i.getchannel('A').point(lambda a: 255 if a > 32 else 0).getbbox() for i in ims]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


def encode(atlas, name):
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90, method=6, exact=True)
    atlas.save(P('assets', f'atlas-{name}.webp'), 'WEBP', quality=90, method=6, exact=True)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()


def main():
    gif = sys.argv[1] if len(sys.argv) > 1 else P('heroes', 'knight-idle.gif')
    new = [f.convert('RGBA') for f in ImageSequence.Iterator(Image.open(gif))]
    html_path = P('index.html')
    html = open(html_path, encoding='utf-8', newline='').read()
    m = re.search(r'const ART = (\{.*?\});(?=\r?\n)', html)
    art = json.loads(m.group(1))
    meta = art['meta']['anims']
    old = from_atlas(art['uri']['anims'], meta['rects'])
    hero = meta['chars'][HERO]
    idle = hero['sets']['idle']
    cw, ch = old[idle[0]].size
    ox0, oy0, ox1, oy1 = bbox_union([old[i] for i in idle])
    nx0, ny0, nx1, ny1 = bbox_union(new)
    s = (oy1 - oy0) / (ny1 - ny0)
    if (nx1 - nx0) * s > cw: s = cw / (nx1 - nx0)
    # horizontal anchor: centre of the old idle body vs centre of the new one
    ocx, ncx = (ox0 + ox1) / 2, (nx0 + nx1) / 2
    frames = []
    for f in new:
        sf = f.resize((max(1, round(f.width * s)), max(1, round(f.height * s))), Image.LANCZOS)
        c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        dx = round(ocx - ncx * s); dy = round(oy1 - ny1 * s)
        c.alpha_composite(sf, (dx, dy)) if dx >= 0 and dy >= 0 else c.paste(sf, (dx, dy), sf)
        a = np.asarray(c).copy(); a[..., 3] = np.where(a[..., 3] > 32, 255, 0)  # crisp edges like the other frames
        frames.append(Image.fromarray(a))
    print(f'{len(new)} frames, scale {s:.3f}, canvas {cw}x{ch}')

    # replace the idle frames in place (same count -> same indices; otherwise append)
    if len(frames) == len(idle):
        for i, fr in zip(idle, frames): old[i] = fr
    else:
        start = len(old); old.extend(frames)
        hero['sets']['idle'] = list(range(start, start + len(frames))); hero['rows'][0] = hero['sets']['idle']
    atlas, rects = pack(old)
    art['uri']['anims'] = encode(atlas, 'anims')
    art['meta']['anims'] = {**meta, 'rects': rects}
    print(f'anims atlas {atlas.size}')

    cm = art['meta']['chars']
    stands = from_atlas(art['uri']['chars'], cm['rects'])
    stands[HERO] = frames[0].crop(frames[0].getbbox())
    atlas, rects = pack(stands)
    art['uri']['chars'] = encode(atlas, 'chars')
    art['meta']['chars'] = {**cm, 'rects': rects}

    html = html[:m.start()] + 'const ART = ' + json.dumps(art, separators=(',', ':')) + ';' + html[m.end():]
    open(html_path, 'w', encoding='utf-8', newline='').write(html)
    print('index.html updated')


if __name__ == '__main__':
    main()
