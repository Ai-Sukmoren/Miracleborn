# Puts the pixel item icons (assets/item-icons.png, drawn by tools/item_icons.py) into the game: the bag, gear slots,
# spells, the three shops and the battle spell buttons. The sheet is embedded, so the icons work wherever the game runs.
import base64, json, re
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
idx = json.load(open('assets/item-icons.json'))
uri = 'data:image/png;base64,' + base64.b64encode(open('assets/item-icons.png', 'rb').read()).decode()
n = len(idx)
helper = (f"// pixel icons for items, gear and spells (tools/item_icons.py)\nconst ITEM_ICONS = {json.dumps(idx)};\n"
          f"const ITEM_SHEET = '{uri}';\n"
          "const icoHtml = (id, cls = '') => (ITEM_ICONS[id] == null ? '' : `<i class=\"itm ${cls}\" style=\"--i:${ITEM_ICONS[id]}\" aria-hidden=\"true\"></i>`);\n"
          f"document.head.insertAdjacentHTML('beforeend', `<style>.itm {{ display: inline-block; width: 24px; height: 24px; vertical-align: -6px; margin-right: 5px; background: url(${{ITEM_SHEET}}) calc(var(--i) * -24px) 0 / {n * 24}px 24px no-repeat; image-rendering: pixelated; flex: none; }}"
          f" .itm.big {{ width: 32px; height: 32px; vertical-align: -9px; background-position: calc(var(--i) * -32px) 0; background-size: {n * 32}px 32px; }}"
          " #sheet .gear .itm { float: left; margin: 2px 6px 0 0; } .modal .choices button .itm.big { float: left; margin: 2px 10px 4px 0; }</style>`);\n")
s = re.sub(r"// pixel icons for items, gear and spells \(tools/item_icons.py\)\n.*?</style>`\);\n", '', s, flags=re.S)
anchor = "const itemName = (id) =>"
assert s.count(anchor) == 1
s = s.replace(anchor, helper + anchor, 1)
R = [
    ('data-item="${id}">${itemName(id)}', 'data-item="${id}">${icoHtml(id)}${itemName(id)}'),
    ("return `<span><small>${SLOT_NAME[sl]}</small>${g ? `${g.name}` : '—'}</span>`", "return `<span>${g ? icoHtml(g.id) : ''}<small>${SLOT_NAME[sl]}</small>${g ? `${g.name}` : '—'}</span>`"),
    ("${SPELLS[id].kind === 'battle' ? '✦' : '❖'} ${SPELLS[id].name}", "${icoHtml(id)}${SPELLS[id].name}"),
    ("label: `${s.name} · ${coins.text(s.price)}`", "label: `${icoHtml(s.id, 'big')}${s.name} · ${coins.text(s.price)}`"),
    ("label: `${g.name} · ${coins.text(g.price)}", "label: `${icoHtml(g.id, 'big')}${g.name} · ${coins.text(g.price)}"),
    ("label: `${sp.kind === 'battle' ? '✦ Battle' : '❖ Field'} · ${sp.name}", "label: `${icoHtml(id, 'big')}${sp.kind === 'battle' ? '✦ Battle' : '❖ Field'} · ${sp.name}"),
    ('style="border-color:#4e3f86">✦ ${SPELLS[id].name}', 'style="border-color:#4e3f86">${icoHtml(id)}${SPELLS[id].name}'),
]
for a, b in R:
    if b in s or a not in s: continue  # already applied, or that screen has changed
    s = s.replace(a, b)
open(f, 'w', encoding='utf8', newline='').write(s)
print('item icons applied:', n)
