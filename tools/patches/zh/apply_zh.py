"""Adds (or refreshes) the Chinese language layer in index.html.

    python tools/patches/zh/apply_zh.py

Reads the English text lists (*.json, th_missing.txt) and the translations (zh*.tsv) in this folder,
builds the ZH tables and puts them, with zh_runtime.js, into index.html. Safe to run again after
editing a .tsv file: the old block is replaced. To add a missing line, append to zh_extra.tsv:
    P<TAB>English text (use {0}, {1} for changing parts)<TAB>中文
"""
import io, json, os, re, sys, time, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
INDEX = os.path.join(ROOT, 'index.html')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return json.load(f)


src = {}
for i, c in enumerate(load('chunks_frozen.json')):
    src[str(i)] = c['text']
for i, c in enumerate(load('new1.json')):
    src['N%d' % i] = c['text']
for i, c in enumerate(load('new2.json')):
    src['M%d' % i] = c['text']
with open(os.path.join(HERE, 'th_missing.txt'), encoding='utf-8') as f:
    for line in f.read().split('\n'):
        if '\t' in line:
            k, v = line.split('\t', 1)
            src[k] = v

exact, pats = {}, {}
bad = 0
for fn in sorted(os.listdir(HERE)):
    if not (fn.startswith('zh') and fn.endswith('.tsv')):
        continue
    with open(os.path.join(HERE, fn), encoding='utf-8') as f:
        for ln, line in enumerate(f.read().split('\n'), 1):
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split('\t')
            if parts[0] == 'P' and len(parts) == 3:
                en, zh = parts[1], parts[2]
            elif len(parts) == 2 and parts[0] in src:
                en, zh = src[parts[0]], parts[1]
            else:
                print('skipped', fn, ln, line[:60]); bad += 1; continue
            ph_en = sorted(set(re.findall(r'\{\d+\}', en)))
            for p in re.findall(r'\{\d+\}', zh):
                if p not in ph_en:
                    print('placeholder not in English', fn, ln, en, '=>', zh); bad += 1
            (pats if ph_en else exact)[en] = zh
print('exact', len(exact), 'patterns', len(pats), 'problems', bad)

js = open(os.path.join(HERE, 'zh_runtime.js'), encoding='utf-8').read()
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
js = js.replace('/*ZH_DICT*/{}', dump(exact)).replace('/*ZH_PAT*/[]', dump([[k, v] for k, v in pats.items()]))
css = open(os.path.join(HERE, 'zh.css'), encoding='utf-8').read()

html = open(INDEX, encoding='utf-8', newline='').read()
first = '/*ZH-BEGIN*/' not in html
if first:
    bk = os.path.join(ROOT, 'backups', 'index-before-zh-%d.html' % int(time.time()))
    shutil.copyfile(INDEX, bk)
    print('backup:', bk)


def once(a, b, why):
    global html
    if b in html and a not in html.replace(b, ''):
        return  # already applied
    if html.count(a) != 1:
        raise SystemExit('anchor not found exactly once (%s): %d' % (why, html.count(a)))
    html = html.replace(a, b)


# 1. the language: stored choice, or ?lang=zh in the link, or a Chinese browser on a first visit
once("const LANG = (() => { try { return localStorage.getItem('mb-lang') || 'en'; } catch { return 'en'; } })();",
     "const LANG = (() => { try { const q = new URLSearchParams(location.search).get('lang'); if (q === 'zh' || q === 'th' || q === 'en') { localStorage.setItem('mb-lang', q); return q; } return localStorage.getItem('mb-lang') || (/^zh/i.test(navigator.language || '') ? 'zh' : 'en'); } catch { return 'en'; } })();",
     'LANG')
# 2. the runtime + tables, just before setLang
if '/*ZH-BEGIN*/' in html:
    a, b = html.index('/*ZH-BEGIN*/'), html.index('/*ZH-END*/') + len('/*ZH-END*/')
    html = html[:a] + js.strip() + html[b:]
else:
    once("function setLang(l) {", js.strip() + "\nfunction setLang(l) {", 'setLang')
# 3. the shared helpers hand over to Chinese
once("function trText(k) { if (TH[k]) return TH[k];", "function trText(k) { if (LANG === 'zh') return zhText(k); if (TH[k]) return TH[k];", 'trText')
once("  if (LANG !== 'th' || !root) return;", "  if (LANG === 'zh') return zhTree(root);\n  if (LANG !== 'th' || !root) return;", 'trTree')
# 4. tutorial tips and intro cards
once("const t = TIPS[key] && LANG === 'th' && TIPS_TH[key] ? [TIPS_TH[key][0], TIPS_TH[key][1], TIPS[key][2]] : TIPS[key];",
     "const t = TIPS[key] && LANG === 'zh' && TIPS_ZH[key] ? [TIPS_ZH[key][0], TIPS_ZH[key][1], TIPS[key][2]] : TIPS[key] && LANG === 'th' && TIPS_TH[key] ? [TIPS_TH[key][0], TIPS_TH[key][1], TIPS[key][2]] : TIPS[key];",
     'tip')
ZH_INTRO = """  if (LANG === 'zh') return scene([
    { html: `<img src="logo-badge.webp" alt="" style="width:min(220px,50vw);height:auto"><p class="big">玩法说明</p><p>一款关于六角格、战斗和钱币的棋盘游戏。每回合掷骰，向任意方向走满相应的格数，停下的格子会触发效果。</p>` },
    { html: `<div>${AVATARS.map((a) => av(a.id)).join('')}</div><p class="big">选择角色</p><p>每个角色都有自己的属性和特长。坦克更能扛，盗贼更会赚钱，魔法职业用智力攻击。</p>` },
    { html: `<p class="big">重要的数值</p><p><b>生命</b>让你在战斗中活下来。<b>理智</b>代表你的神志，失去太多就会成为堕落者。<b>钱币</b>用来购买道具。<b>⭐ 声望</b>决定胜负：英勇事迹可以获得声望，每 1,000 钱币再加 1 点。</p>` },
    { html: `<div>${[0, 1, 2].map(vil).join('')}</div><p class="big">看清地形</p><p>恶徒在地图上游荡，停在它所在的格子上就必须战斗。空地会触发遭遇，地形也有影响：毒沼让你中毒，熔岩让你灼伤，雪地让你变慢。城镇是安全的。</p>` },
    { html: `<p class="big">生活职业</p><p>在大地上采集材料，在城镇的工坊里制作，在公会大厅取得公会执照。制作的货物可以卖钱。</p>` },
    { html: `<p class="big">本章流程</p><p>攻入王冠堡的皇宫。然后解放城镇，击败卡登扎四次，并通关迷宫。第一次遇到新事物时会弹出提示。</p>` },
  ], { local: true });
"""
once("  if (LANG === 'th') return scene([\n    { html: `<img src=\"logo-badge.webp\"", ZH_INTRO + "  if (LANG === 'th') return scene([\n    { html: `<img src=\"logo-badge.webp\"", 'intro')
# 5. the language button: a picker with all three
once("""<button type="button" id="langbtn">${LANG === 'th' ? '🌐 English' : '🌐 ภาษาไทย (Thai)'}</button>""",
     """<button type="button" id="langbtn" data-nozh>🌐 Language · 语言 · ภาษา<small>${LANG === 'zh' ? '中文' : LANG === 'th' ? 'ภาษาไทย' : 'English'}</small></button>""", 'langbtn')
once("""v.querySelector('#langbtn')?.addEventListener('click', () => setLang(LANG === 'th' ? 'en' : 'th'));""",
     """v.querySelector('#langbtn')?.addEventListener('click', async () => { v.style.display = 'none'; const l = await ask({ local: true, kicker: '🌐', title: '<span data-nozh>Language · 语言 · ภาษา</span>', choices: [{ label: '<span data-nozh>English</span>', value: 'en', primary: LANG === 'en' }, { label: '<span data-nozh>中文（简体）</span>', value: 'zh', primary: LANG === 'zh' }, { label: '<span data-nozh>ภาษาไทย</span>', value: 'th', primary: LANG === 'th' }, { label: LANG === 'zh' ? '返回' : LANG === 'th' ? 'กลับ' : 'Back', value: null }] }); v.style.display = ''; if (l && l !== LANG) setLang(l); });""",
     'langbtn handler')
# 6. the look: readable Chinese in the pixel theme (after every other style layer)
css_block = '<style id="mb-zh">\n' + css.strip() + '\n</style>'
if '<style id="mb-zh">' in html:
    a = html.index('<style id="mb-zh">'); b = html.index('</style>', a) + len('</style>')
    html = html[:a] + css_block + html[b:]
else:
    i = html.rindex('</body>') if '</body>' in html else len(html)
    html = html[:i] + css_block + '\n' + html[i:]

open(INDEX, 'w', encoding='utf-8', newline='').write(html)
print('index.html updated:', len(html), 'chars')
