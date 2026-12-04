# Pixel-art icons for every item, piece of equipment and spell: 16×16, ENDESGA-32 colours, 1 px ink outline.
# Writes assets/item-icons.png (a sheet, 30 icons in a row of 16 px cells), assets/item-icons-preview.png (×6) and
# assets/item-icons.json (id -> index). Run: python tools/item_icons.py, then python tools/patches/apply_item_icons.py
from PIL import Image
import json, math, os
P = {'k': '#181425', 'w': '#ffffff', 's': '#c0cbdc', 'g': '#8b9bb4', 'd': '#5a6988', 'D': '#3a4466', 'y': '#fee761', 'o': '#feae34', 'O': '#f77622',
     'b': '#b86f50', 'B': '#733e39', 'r': '#e43b44', 'R': '#a22633', 'p': '#f6757a', 'c': '#2ce8f5', 'u': '#0099db', 'n': '#124e89', 'G': '#63c74d',
     'm': '#3e8948', 'e': '#265c42', 'v': '#68386c', 'V': '#b55088', 't': '#e4a672', 'C': '#ead4aa', 'q': '#c28569'}
S = 16
class Ic:
    def __init__(s): s.g = [[None] * S for _ in range(S)]
    def px(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < S and 0 <= y < S: s.g[y][x] = c
    def rect(s, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w): s.px(i, j, c)
    def disc(s, cx, cy, r, c, edge=None, hl=None):
        for y in range(S):
            for x in range(S):
                d = math.hypot(x - cx, y - cy)
                if d <= r: s.px(x, y, edge if edge and d > r - 1 else c)
        if hl: s.px(cx - r * .45, cy - r * .45, hl)
    def line(s, x0, y0, x1, y1, c, w=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for a in range(w):
                for b in range(w): s.px(x + a - w // 2, y + b - w // 2, c)
    def rows(s, x0, y0, rows):  # draw from a small ASCII block
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': s.px(x0 + i, y0 + j, ch)
    def done(s):
        out = [row[:] for row in s.g]
        for y in range(S):
            for x in range(S):
                if s.g[y][x] is None and any(0 <= x + dx < S and 0 <= y + dy < S and s.g[y + dy][x + dx] not in (None, 'k') for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[y][x] = 'k'
        return out
I = {}
def icon(name):
    def deco(f):
        c = Ic(); f(c); I[name] = c.done(); return f
    return deco
# ---- shop items
@icon('potion')
def _(c): c.disc(8, 10, 5, 'r', None, None); c.rect(4, 10, 9, 1, 'p'); c.rect(6, 3, 4, 3, 'C'); c.rect(6, 2, 4, 1, 'b'); c.px(5, 8, 'w'); c.px(6, 8, 'w'); c.disc(8, 11, 3, 'R'); c.px(6, 12, 'p')
@icon('holy')
def _(c): c.disc(8, 10, 5, 'u'); c.disc(8, 11, 3, 'c'); c.rect(6, 3, 4, 3, 's'); c.rect(6, 2, 4, 1, 'o'); c.rect(7, 8, 2, 6, 'w'); c.rect(5, 10, 6, 2, 'w'); c.px(5, 8, 'w')
@icon('spinner')
def _(c): c.rows(1, 3, ['wwwww', 'wkwwk', 'wwwww', 'wkwwk', 'wwwww']); c.rows(9, 7, ['wwwww', 'wwkww', 'wwwww', 'wkwkw', 'wwwww']); c.line(5, 11, 9, 4, 'o'); c.px(9, 3, 'y'); c.px(5, 12, 'y')
@icon('crystal')
def _(c):
    for y in range(2, 15):
        w = (y - 1) if y < 8 else (15 - y)
        for x in range(8 - w // 1 // 2 - 1, 8 + w // 2 + 1): c.px(x, y, 'c' if x < 8 else 'u')
    c.line(8, 2, 8, 14, 'w'); c.px(6, 6, 'w'); c.rows(6, 7, ['.kkk.', '...k.', '..k..', '.k...']) if False else None; c.px(8, 8, 'n'); c.px(9, 8, 'n'); c.px(8, 9, 'n')
@icon('thyme')
def _(c):
    c.line(5, 15, 10, 2, 'B')
    for k in range(5):
        x, y = 5.5 + k * 1.0, 13 - k * 2.6
        c.disc(x - 2.2, y - .5, 1.5, 'G'); c.disc(x + 2.2, y - 1.5, 1.5, 'm'); c.px(x - 2.6, y - 1, 'w') if k % 2 == 0 else None
    c.disc(10, 2, 1.3, 'G')
@icon('rosemary')
def _(c): c.line(8, 15, 8, 1, 'e'); [c.line(8, 13 - k * 2, 4 + (k % 2) * 0, 11 - k * 2, 'm') for k in range(5)]; [c.line(8, 13 - k * 2, 12, 11 - k * 2, 'm') for k in range(5)]; c.px(8, 1, 'v'); c.px(4, 4, 'V')
@icon('pixie')
def _(c): c.disc(8, 9, 3, 'C'); c.disc(8, 6, 2, 't'); c.px(7, 6, 'k'); c.px(9, 6, 'k'); c.rect(7, 3, 3, 2, 'G'); c.disc(4, 7, 3, 'c'); c.disc(12, 7, 3, 'c'); c.px(3, 6, 'w'); c.px(13, 6, 'w'); c.px(2, 13, 'y'); c.px(13, 13, 'y'); c.px(14, 2, 'y')
@icon('lockpick')
def _(c): c.disc(5, 5, 3.5, 'o', None); c.disc(5, 5, 1.5, None) if False else None; c.px(5, 5, None); c.px(4, 5, None); c.px(5, 4, None); c.px(4, 4, None); c.line(7, 7, 13, 13, 's', 2); c.rect(11, 13, 2, 2, 's'); c.rect(13, 11, 2, 2, 's'); c.px(3, 3, 'y')
# ---- weapons
@icon('bronzeblade')
def _(c): c.line(4, 12, 13, 3, 'O', 2); c.line(5, 12, 13, 4, 'o'); c.line(3, 9, 7, 13, 'B', 2); c.line(1, 15, 4, 12, 'b', 2); c.px(13, 2, 'y')
@icon('ironsword')
def _(c): c.line(4, 12, 14, 2, 's', 2); c.line(5, 12, 14, 3, 'w'); c.line(2, 9, 7, 14, 'o', 2); c.line(0, 16, 3, 13, 'B', 2); c.px(1, 15, 'o')
@icon('knuckles')
def _(c): c.rect(2, 6, 12, 5, 'o'); [c.disc(3.5 + k * 3, 7.5, 1.2, 'k') for k in range(4)]; c.rect(4, 11, 8, 3, 'O'); c.px(3, 6, 'y'); c.px(7, 6, 'y')
@icon('oakstaff')
def _(c): c.line(3, 15, 11, 4, 'b', 2); c.line(4, 15, 11, 5, 'B'); c.disc(12, 3, 2.6, 'c', None, 'w'); c.px(12, 3, 'u'); c.px(9, 7, 'G'); c.px(10, 6, 'G')
@icon('crossbow')
def _(c):
    for x in range(1, 16):
        y = 3 + ((x - 8) / 7) ** 2 * 4
        c.px(x, y, 'o'); c.px(x, y + 1, 'O')
    c.line(1, 8, 8, 12, 's'); c.line(15, 8, 8, 12, 's')
    c.line(8, 1, 8, 15, 'b', 2); c.rect(7, 13, 3, 3, 'B'); c.rows(7, 0, ['.w.', 'sss'])
@icon('bellbreaker')
def _(c): c.line(3, 14, 10, 4, 'B', 2); c.rect(8, 1, 7, 5, 'g'); c.rect(8, 1, 7, 1, 's'); c.rect(9, 6, 5, 1, 'd'); c.px(14, 3, 'o'); c.px(8, 3, 'o')
# ---- armour
@icon('paddedcoat')
def _(c): c.rect(3, 3, 10, 11, 'q'); c.rect(1, 4, 3, 7, 'q'); c.rect(12, 4, 3, 7, 'q'); [c.rect(3, 5 + k * 3, 10, 1, 'b') for k in range(3)]; c.rect(7, 3, 2, 11, 'B'); c.rect(6, 2, 4, 1, 'C')
@icon('chainvest')
def _(c):
    c.rect(3, 3, 10, 11, 'g'); c.rect(1, 4, 3, 6, 'g'); c.rect(12, 4, 3, 6, 'g')
    for y in range(3, 14):
        for x in range(1, 15):
            if c.g[y][x] and (x + y) % 2 == 0: c.px(x, y, 's')
    c.rect(6, 2, 4, 2, None) if False else None; c.rect(7, 2, 2, 3, 'D')
@icon('towershield')
def _(c): c.rect(3, 1, 10, 11, 'n'); c.rect(3, 1, 10, 1, 'o'); [c.rect(3 + k, 12 + k, 10 - 2 * k, 1, 'n') for k in range(4)]; c.rect(7, 2, 2, 12, 'o'); c.rect(4, 6, 8, 2, 'o'); c.px(4, 2, 'u')
@icon('aegis')
def _(c): c.disc(8, 8, 6.5, 'o', 'O'); c.disc(8, 8, 4, 'u'); c.disc(8, 8, 2, 'y'); c.px(6, 6, 'w'); c.px(3, 8, 'y'); c.px(13, 8, 'y'); c.px(8, 2, 'y'); c.px(8, 14, 'y')
# ---- accessories
@icon('swiftcharm')
def _(c): c.line(8, 1, 8, 4, 'k'); c.disc(8, 9, 5, 'G', 'm'); c.line(5, 11, 11, 7, 'w', 1); c.line(6, 12, 12, 8, 'y'); c.line(4, 9, 8, 6, 'w'); c.px(6, 7, 'w')
@icon('bellpendant')
def _(c): c.line(4, 1, 8, 4, 'o'); c.line(12, 1, 8, 4, 'o'); c.rows(4, 5, ['..ooo...', '.ooyoo..', '.ooyoo..', '.ooooo..', 'ooooooo.', 'OOOOOOO.']); c.rect(7, 11, 2, 2, 'O'); c.px(6, 6, 'y')
@icon('lotusring')
def _(c): c.disc(8, 10, 4.5, 'o'); c.disc(8, 10, 2.5, None) if False else None; [c.px(8 + dx, 10 + dy, None) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]; c.disc(8, 4, 2.5, 'p'); c.disc(6, 5, 1.5, 'V'); c.disc(10, 5, 1.5, 'V'); c.px(8, 4, 'y')
@icon('tollcharm')
def _(c): c.disc(8, 8, 6, 'v', 'V'); c.disc(8, 8, 3.5, 'c'); c.px(8, 8, 'w'); c.line(8, 3, 8, 5, 'y'); c.line(8, 11, 8, 13, 'y'); c.line(3, 8, 5, 8, 'y'); c.line(11, 8, 13, 8, 'y')
# ---- spells
@icon('bellspark')
def _(c): c.rows(3, 3, ['..oooo...', '.ooyyoo..', '.oyyooo..', '.ooooo...', 'ooooooo..', 'OOOOOOO..']); c.line(10, 10, 14, 5, 'y'); c.line(14, 5, 12, 5, 'y'); c.line(12, 5, 15, 1, 'y'); c.px(7, 10, 'B'); c.px(1, 13, 'c')
@icon('emberpetal')
def _(c): [c.disc(8 + 4 * math.cos(a), 8 + 4 * math.sin(a), 2.6, 'O') for a in [k * math.pi * 2 / 5 for k in range(5)]]; c.disc(8, 8, 2.4, 'y'); c.px(8, 8, 'w'); c.px(3, 2, 'r'); c.px(13, 13, 'r')
@icon('rimebloom')
def _(c): [c.line(8, 8, 8 + 6 * math.cos(a), 8 + 6 * math.sin(a), 'c') for a in [k * math.pi / 3 for k in range(6)]]; [c.px(8 + 4 * math.cos(a + .5), 8 + 4 * math.sin(a + .5), 'u') for a in [k * math.pi / 3 for k in range(6)]]; c.disc(8, 8, 1.6, 'w')
@icon('mirrorchime')
def _(c): c.disc(8, 7, 5.5, 'g', 's'); c.disc(8, 7, 4, 'c'); c.line(6, 5, 9, 8, 'w'); c.px(7, 4, 'w'); c.rect(7, 12, 2, 3, 'B'); c.rect(5, 14, 6, 1, 'b')
@icon('lotussip')
def _(c): c.rect(3, 11, 10, 3, 'u'); c.rect(4, 14, 8, 1, 'n'); [c.disc(8 + dx, 8 - abs(dx) * .3, 2, col) for dx, col in ((-3, 'V'), (3, 'V'), (0, 'p'))]; c.px(8, 6, 'w'); c.px(8, 9, 'y')
@icon('galechime')
def _(c): [c.line(1, 4 + k * 4, 11 - k * 2, 4 + k * 4, 's') for k in range(3)]; c.disc(12, 4, 2, 'w'); c.disc(10, 8, 2, 'w'); c.disc(8, 12, 2, 'w'); c.px(14, 9, 'c'); c.px(13, 13, 'c')
@icon('veil')
def _(c):
    for y in range(2, 15):
        for x in range(2, 14):
            if (x + y) % 3 != 0: c.px(x + math.sin(y * .8) * .8, y, 'V' if (x + y) % 3 == 1 else 'v')
    c.rect(2, 2, 12, 1, 'o')
@icon('lightfingers')
def _(c): c.rows(2, 3, ['....s....', '...ss.s..', '.s.ss.ss.', '.ssssssss', '.ssssssss', '.sssssss.', '..ssssss.', '..sssss..']); c.disc(11, 12, 3, 'o', 'O'); c.px(11, 12, 'y'); c.px(3, 2, 'y'); c.px(14, 6, 'y')

# ---- materials (Gather & Craft, patch 2026-11-09)
@icon('log')
def _(c): c.rect(2, 6, 12, 6, 'b'); c.rect(2, 6, 12, 1, 'q'); c.disc(13, 9, 3, 't', 'B'); c.px(13, 9, 'b'); c.disc(3, 9, 3, 'B'); c.px(7, 8, 'B'); c.px(10, 10, 'B')
@icon('lumber')
def _(c): [c.rect(2, 4 + k * 3, 12, 2, 't' if k % 2 else 'q') for k in range(3)]; [c.px(2 + x, 5 + k * 3, 'b') for k in range(3) for x in (3, 8)]
@icon('heartwood')
def _(c): c.rect(2, 6, 12, 6, 'B'); c.disc(13, 9, 3, 'r', 'R'); c.px(13, 9, 'y'); c.px(6, 8, 'R'); c.px(14, 5, 'y')
@icon('cotton')
def _(c): c.line(8, 15, 8, 9, 'm'); c.disc(8, 6, 4, 'w', 's'); c.disc(5, 8, 2.5, 'w'); c.disc(11, 8, 2.5, 'w'); c.px(7, 5, 'C')
@icon('cloth')
def _(c): c.rect(2, 4, 12, 9, 'C'); [c.rect(2, 5 + k * 2, 12, 1, 't') for k in range(4)]; c.rect(10, 4, 4, 9, 'q'); c.px(13, 12, 'b')
@icon('silk')
def _(c): c.disc(8, 8, 5, 'V'); c.disc(8, 8, 3, 'p'); c.line(4, 4, 12, 12, 'w'); c.px(13, 3, 'w')
@icon('herb')
def _(c): c.line(8, 15, 8, 6, 'm'); c.disc(5, 7, 2.5, 'G'); c.disc(11, 6, 2.5, 'G'); c.disc(8, 3, 2.2, 'G'); c.px(5, 6, 'w'); c.disc(6, 11, 2, 'm')
@icon('sap')
def _(c): c.disc(8, 10, 4.5, 'o', 'O'); c.rows(6, 2, ['.o.', 'ooo', 'ooo']); c.px(6, 8, 'y'); c.px(7, 9, 'y')
@icon('moonleaf')
def _(c): c.line(8, 15, 8, 8, 'e'); c.disc(8, 6, 4, 'c', 'u'); c.px(7, 4, 'w'); c.px(13, 2, 'y'); c.px(3, 3, 'y')
@icon('hide')
def _(c): c.rows(2, 3, ['..bb..bb..', '.bbbbbbbb.', 'bbqqqqqqbb', '.bqqqqqqb.', '.bqqqqqqb.', '.bqqqqqqb.', 'bbqqqqqqbb', '.bbbbbbbb.', '..b....b..'])
@icon('leather')
def _(c): c.rect(2, 4, 12, 8, 'B'); c.rect(2, 4, 12, 1, 'b'); [c.px(3 + k * 2, 11, 'o') for k in range(6)]; c.rect(9, 6, 3, 3, 'b')
@icon('bone')
def _(c): c.line(4, 12, 12, 4, 'C', 2); c.disc(3, 12, 1.6, 'C'); c.disc(5, 14, 1.6, 'C'); c.disc(11, 2, 1.6, 'C'); c.disc(13, 4, 1.6, 'C'); c.px(8, 8, 'w')
@icon('fang')
def _(c): c.rows(5, 2, ['wwwwww', 'wwwwws', '.wwwws', '.wwwws', '..wwss', '..wws.', '...ws.', '...s..', '...s..']); c.rect(4, 2, 8, 1, 'C')
@icon('venom')
def _(c): c.disc(8, 9, 5, 'G', 'm'); c.disc(8, 10, 3, 'e'); c.px(6, 7, 'w'); c.rows(6, 2, ['.G.', 'GGG']); c.px(13, 13, 'G')

ORDER = ['potion', 'holy', 'spinner', 'crystal', 'thyme', 'rosemary', 'pixie', 'lockpick', 'bronzeblade', 'ironsword', 'knuckles', 'oakstaff', 'crossbow', 'bellbreaker', 'paddedcoat', 'chainvest', 'towershield', 'aegis', 'swiftcharm', 'bellpendant', 'lotusring', 'tollcharm', 'bellspark', 'emberpetal', 'rimebloom', 'mirrorchime', 'lotussip', 'galechime', 'veil', 'lightfingers', 'log', 'lumber', 'heartwood', 'cotton', 'cloth', 'silk', 'herb', 'sap', 'moonleaf', 'hide', 'leather', 'bone', 'fang', 'venom']
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
sheet = Image.new('RGBA', (S * len(ORDER), S), (0, 0, 0, 0))
for k, name in enumerate(ORDER):
    for y in range(S):
        for x in range(S):
            ch = I[name][y][x]
            if ch: sheet.putpixel((k * S + x, y), hexrgb(P[ch]))
root = os.path.join(os.path.dirname(__file__), '..', 'assets')
sheet.save(os.path.join(root, 'item-icons.png'))
json.dump({n: i for i, n in enumerate(ORDER)}, open(os.path.join(root, 'item-icons.json'), 'w'))
# preview: 6 per row, ×6, on navy
cols = 6; rows = math.ceil(len(ORDER) / cols); prev = Image.new('RGBA', (cols * 120, rows * 120), (12, 20, 58, 255))
for k, name in enumerate(ORDER):
    t = sheet.crop((k * S, 0, k * S + S, S)).resize((96, 96), Image.Resampling.NEAREST); prev.paste(t, ((k % cols) * 120 + 12, (k // cols) * 120 + 12), t)
prev.save(os.path.join(root, 'item-icons-preview.png'))
print(len(ORDER), 'icons')
