# Petyr's patch report (2026-11-09), part 2: Gather & Craft for Season 0 (Botanist).
#   [locked] Botanist gathers from resource nodes on the map; some materials drop from monsters, some come from nodes;
#            no player houses, guild halls, farm plots, ore or fishing yet.
#   [proposal, used here] nodes show their material before you gather and have limited uses; gather for Quantity (more)
#            or Fine (a rare material); hunt monsters for hide, bone, fang, venom; process and craft in town; a limited
#            number of paid commissions; Botanist EXP is separate from Base and Job levels; any class can craft.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'GATHER_KINDS' in s:
    raise SystemExit('already applied')
def rep(a, b, count=1):
    global s
    n = s.count(a); assert n == count, (n, a[:90]); s = s.replace(a, b)

block = r'''// ---------------------------------------------------------------- PATCH_1109 §5: Gather & Craft (Season 0 · Botanist)
const MATS = {
  log: { name: 'Log', th: 'ท่อนไม้', fam: 'wood' }, lumber: { name: 'Lumber', th: 'ไม้แปรรูป', fam: 'wood' }, heartwood: { name: 'Heartwood', th: 'แก่นไม้', fam: 'wood', rare: true },
  cotton: { name: 'Cotton', th: 'ฝ้าย', fam: 'fiber' }, cloth: { name: 'Cloth', th: 'ผ้า', fam: 'fiber' }, silk: { name: 'Silk', th: 'ไหม', fam: 'fiber', rare: true },
  herb: { name: 'Herb', th: 'สมุนไพร', fam: 'reagent' }, sap: { name: 'Sap', th: 'ยางไม้', fam: 'reagent' }, moonleaf: { name: 'Moonleaf', th: 'ใบจันทรา', fam: 'reagent', rare: true },
  hide: { name: 'Raw Hide', th: 'หนังดิบ', fam: 'leather' }, leather: { name: 'Leather', th: 'หนังฟอก', fam: 'leather' },
  bone: { name: 'Bone', th: 'กระดูก', fam: 'bone' }, fang: { name: 'Fang', th: 'เขี้ยว', fam: 'bone' }, venom: { name: 'Venom', th: 'พิษ', fam: 'reagent' },
};
// node kinds: Quantity gives common materials, Fine gives one rare one
const GATHER_KINDS = { wood: { icon: 'log', common: ['log', 'log', 'sap'], fine: 'heartwood', name: 'Timber' }, fiber: { icon: 'cotton', common: ['cotton'], fine: 'silk', name: 'Cotton field' }, herb: { icon: 'herb', common: ['herb', 'herb', 'sap'], fine: 'moonleaf', name: 'Herb patch' } };
const GATHER = { nodes: 12, uses: 3, regrow: 4, botanyPerLv: 30 }; // starting values
const PROCESS = [{ out: 'lumber', need: { log: 2 } }, { out: 'cloth', need: { cotton: 2 } }, { out: 'leather', need: { hide: 2 } }];
const RECIPES = [
  { out: 'potion', type: 'item', need: { herb: 2, sap: 1 } },
  { out: 'holy', type: 'item', need: { moonleaf: 1, herb: 1 } },
  { out: 'thyme', type: 'item', need: { herb: 1, venom: 1 } },
  { out: 'lockpick', type: 'item', need: { bone: 1, fang: 1 } },
  { out: 'paddedcoat', type: 'gear', need: { cloth: 2, leather: 1 } },
  { out: 'oakstaff', type: 'gear', need: { lumber: 2, sap: 1 } },
  { out: 'swiftcharm', type: 'gear', need: { fang: 2, silk: 1 } },
  { out: 'bellpendant', type: 'gear', need: { bone: 2, heartwood: 1 } },
];
const COMMISSION = { pay: [80, 140], perGame: 3 }; // paid work is limited so materials can't be farmed into coins
const matName = (id) => (LANG === 'th' && MATS[id]?.th) || MATS[id]?.name || id;
const outName = (r) => (r.type === 'gear' ? gearById(r.out).name : itemName(r.out));
const needText = (need) => Object.entries(need).map(([k, n]) => `${icoHtml(k)}${n} ${matName(k)}`).join(' + ');
const hasMats = (p, need) => Object.entries(need).every(([k, n]) => ((p.mats || {})[k] || 0) >= n);
function addMat(p, id, n = 1) { p.mats ||= {}; p.mats[id] = (p.mats[id] || 0) + n; }
function takeMats(p, need) { for (const [k, n] of Object.entries(need)) p.mats[k] -= n; }
function botanyExp(p, n) {
  p.botany ||= { lv: 1, exp: 0 }; p.botany.exp += n;
  while (p.botany.exp >= GATHER.botanyPerLv * p.botany.lv) { p.botany.exp -= GATHER.botanyPerLv * p.botany.lv; p.botany.lv++; if (isMe(p)) levelUp(`Botanist Lv ${p.botany.lv}`); log(`<b>${esc(p.name)}</b> reaches Botanist Lv ${p.botany.lv}.`); }
}
// resource nodes: plain spaces in the wilds, the material decided by the region
function placeGather() {
  S.gather = {};
  const regionKind = { jungle: 'wood', mountains: 'wood', coast: 'fiber', heart: 'herb', moor: 'herb' };
  const opts = S.nodes.filter((n) => ['battle', 'event', 'chest', 'item'].includes(n.type)).sort(() => Math.random() - 0.5);
  const used = [];
  for (const n of opts) {
    if (used.length >= GATHER.nodes) break;
    if (used.some((u) => bfs(S.nodes, u)[n.id] < 3)) continue;
    used.push(n.id);
    let kind = regionKind[n.region] || 'herb'; if (Math.random() < 0.25) kind = pick(Object.keys(GATHER_KINDS));
    S.gather[n.id] = { kind, left: GATHER.uses, wait: 0 };
  }
}
function regrowGather() { for (const g of Object.values(S.gather || {})) if (g.left <= 0 && --g.wait <= 0) { g.left = GATHER.uses; g.wait = 0; } }
async function gatherAt(p) {
  const g = S.gather && S.gather[p.node]; if (!g || g.left <= 0) return;
  const K = GATHER_KINDS[g.kind], lv = (p.botany && p.botany.lv) || 1, qty = 2 + (lv >= 3 ? 1 : 0);
  let how = 'skip';
  if (!p.human) how = Math.random() < 0.6 ? 'qty' : Math.random() < 0.5 ? 'fine' : 'skip';
  else how = await ask({ kicker: `Botanist · Lv ${lv}`, title: `${icoHtml(K.icon, 'big')}${K.name}`,
    body: `<p>Gather here? ${g.left} use${g.left > 1 ? 's' : ''} left.</p>`,
    choices: [{ label: `Quantity · ${qty} common`, sub: K.common.map((k) => matName(k)).filter((v, i, a) => a.indexOf(v) === i).join(' or '), value: 'qty', primary: true },
      { label: `Fine · 1 ${matName(K.fine)}`, sub: 'One rare material, for the better recipes.', value: 'fine' }, { label: 'Keep walking', value: 'skip' }] });
  if (how === 'skip') return;
  const got = how === 'fine' ? [K.fine] : Array.from({ length: qty }, () => pick(K.common));
  got.forEach((m) => addMat(p, m));
  g.left--; if (g.left <= 0) g.wait = GATHER.regrow;
  botanyExp(p, how === 'fine' ? 8 : 6);
  log(`<b>${esc(p.name)}</b> gathers ${got.map(matName).join(', ')}.`);
  if (isMe(p)) { Bell.coin(); const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, `+${got.length} ${matName(got[0])}`, '#8fe0a0'); }
  drawBoard(); renderSheet();
}
// monster drops: hide and bone from most monsters, fangs and venom from the wilds
function monsterDrops(p, foe) {
  if (foe.kind !== 'monster' && foe.kind !== 'roamer') return;
  const got = [];
  if (Math.random() < 0.6) got.push('hide');
  if (Math.random() < 0.4) got.push('bone');
  if (['jungle', 'moor', 'mountains'].includes(foe.region) && Math.random() < 0.35) got.push('fang');
  if (['jungle', 'moor'].includes(foe.region) && Math.random() < 0.25) got.push('venom');
  got.forEach((m) => addMat(p, m));
  if (got.length) log(`<b>${esc(p.name)}</b> collects ${got.map(matName).join(', ')}.`);
}
// the workshop (Crownhold and every town that isn't occupied): process, craft, take a commission
async function workshop(p) {
  if (!p.human) { // AI players turn herbs into potions
    while (hasMats(p, RECIPES[0].need) && p.items.length < invCap(p)) { takeMats(p, RECIPES[0].need); addItem(p, 'potion'); }
    return;
  }
  S.commissions ||= {};
  for (;;) {
    renderSheet();
    const pi = S.players.indexOf(p), done = (S.commissions[pi] || 0);
    const job = p.commission || (p.commission = (() => { const k = pick(['leather', 'cloth', 'lumber', 'herb', 'bone']); return { mat: k, n: k === 'herb' || k === 'bone' ? 3 : 2, pay: ri(COMMISSION.pay[0], COMMISSION.pay[1]) }; })());
    const v = await ask({ kicker: 'Workshop', title: '🛠️ Process and craft', wide: true,
      body: `<p class="hint">Your materials: ${Object.entries(p.mats || {}).filter(([, n]) => n > 0).map(([k, n]) => `${icoHtml(k)}${n}`).join(' ') || 'none yet. Gather on the map and hunt monsters.'}</p>`,
      choices: [
        ...PROCESS.map((r) => ({ label: `${icoHtml(r.out, 'big')}Process ${matName(r.out)}`, sub: needText(r.need), value: { r, proc: true }, disabled: !hasMats(p, r.need) })),
        ...RECIPES.map((r) => ({ label: `${icoHtml(r.out, 'big')}Craft ${outName(r)}`, sub: needText(r.need), value: { r }, disabled: !hasMats(p, r.need) || (r.type === 'item' && p.items.length >= invCap(p)) })),
        { label: `📜 Commission: ${job.n} ${matName(job.mat)} for ${coins.text(job.pay)}`, sub: done >= COMMISSION.perGame ? 'The town has no more paid work for you this game.' : `Paid work left this game: ${COMMISSION.perGame - done}.`, value: { com: true }, disabled: done >= COMMISSION.perGame || !hasMats(p, { [job.mat]: job.n }) },
        { label: 'Done', value: null }] });
    if (!v) return;
    if (v.com) { takeMats(p, { [job.mat]: job.n }); gainBronze(p, job.pay, 'a commission'); S.commissions[pi] = done + 1; p.commission = null; botanyExp(p, 10); continue; }
    takeMats(p, v.r.need);
    if (v.proc) addMat(p, v.r.out, 1);
    else if (v.r.type === 'gear') { const g = gearById(v.r.out); equip(p, g); log(`<b>${esc(p.name)}</b> crafts and equips ${g.name}.`); levelUp(g.name); }
    else { addItem(p, v.r.out); log(`<b>${esc(p.name)}</b> crafts a ${itemName(v.r.out)}.`); }
    botanyExp(p, v.proc ? 3 : 8); Bell.coin();
  }
}
'''
rep("async function stage(p) {", block + "async function stage(p) {")

# gathering while you walk (passing or landing)
rep("    const here = nodeOf(p);\n", "    const here = nodeOf(p);\n    if (S.gather && S.gather[p.node] && S.gather[p.node].left > 0) { await gatherAt(p); if (p.human && !remoteOf(p)) setActions('<p class=\"hint\">Moving…</p>'); }\n")
# nodes exist in every game; they regrow each round
rep("  if (!S.vault) placeVault(); // new games and older saves\n", "  if (!S.vault) placeVault(); // new games and older saves\n  if (!S.gather) placeGather();\n")
rep("    S.round++;\n", "    S.round++;\n    regrowGather();\n")
# monster drops
rep("  if (Math.random() < 0.15 && foe.kind === 'monster') { const it = pick(", "  monsterDrops(p, foe);\n  if (Math.random() < 0.15 && foe.kind === 'monster') { const it = pick(")
# the workshop in Crownhold
rep("    opts.push({ label: 'Merchant', sub: 'Potions, sprigs, spinners and more.', value: 'shop' });", "    opts.push({ label: 'Merchant', sub: 'Potions, sprigs, spinners and more.', value: 'shop' });\n    opts.push({ label: '🛠️ Workshop', sub: 'Process materials, craft items and gear, take a paid commission.', value: 'workshop' });")
rep("    if (v === 'shop') await shop(p);", "    if (v === 'shop') await shop(p);\n    if (v === 'workshop') await workshop(p);")
rep("    if (c.labyrinthOpen && !c.labyrinthDone && p.lv >= 6 && p.hp > p.maxHp * 0.8) await labyrinth(p);", "    await workshop(p);\n    if (c.labyrinthOpen && !c.labyrinthDone && p.lv >= 6 && p.hp > p.maxHp * 0.8) await labyrinth(p);")
# the sheet: materials and Botanist level
i = s.index("'<span class=\"none\">No items</span>'}</div>`;")
s = s[:i] + "'<span class=\"none\">No items</span>'}</div>${Object.values(p.mats || {}).some((n) => n > 0) || p.botany ? `<div class=\"inv mats\" title=\"Materials (Botanist Lv ${(p.botany && p.botany.lv) || 1})\"><span class=\"none\">🌿 Lv ${(p.botany && p.botany.lv) || 1}</span>${Object.entries(p.mats || {}).filter(([, n]) => n > 0).map(([k, n]) => `<span class=\"mat\">${icoHtml(k)}${n}</span>`).join('')}</div>` : ''}`;" + s[i + len("'<span class=\"none\">No items</span>'}</div>`;"):]
s = s.replace("const icoHtml = (id, cls = '') =>", "document.head.insertAdjacentHTML('beforeend', '<style>#sheet .inv.mats { gap: 6px 10px; align-items: center; } #sheet .inv.mats .mat { font-family: \"Press Start 2P\", monospace; font-size: 9px; color: #fff4dc; }</style>');\nconst icoHtml = (id, cls = '') =>", 1)

# 3D board: a floating material icon over each node that still has uses
rep("        vo.beam.position.set(n.x - 500, y + 130, n.y - 500); vo.glow.position.set(n.x - 500, y + 16, n.y - 500);\n      }\n    }\n",
    """        vo.beam.position.set(n.x - 500, y + 130, n.y - 500); vo.glow.position.set(n.x - 500, y + 16, n.y - 500);
      }
    }
    // Gather & Craft: an icon floats over every resource node that still has uses
    if (S.gather && typeof ITEM_SHEET === 'string') {
      built.gmarks ||= {};
      for (const [id, g] of Object.entries(S.gather)) {
        let m = built.gmarks[id];
        if (!m || m.userData.kind !== g.kind) {
          if (m) built.root.remove(m);
          const cv = document.createElement('canvas'); cv.width = cv.height = 64; const tex = new T.CanvasTexture(cv);
          const im = new Image(); im.onload = () => { const c = cv.getContext('2d'); c.fillStyle = 'rgba(12,20,58,.85)'; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill(); c.strokeStyle = '#8fe0a0'; c.lineWidth = 4; c.stroke(); c.imageSmoothingEnabled = false; c.drawImage(im, ITEM_ICONS[GATHER_KINDS[g.kind].icon] * 16, 0, 16, 16, 12, 12, 40, 40); tex.needsUpdate = true; }; im.src = ITEM_SHEET;
          m = new T.Sprite(new T.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })); m.scale.set(30, 30, 1); m.userData.kind = g.kind;
          built.root.add(m); built.gmarks[id] = m;
        }
        const n = S.nodes[id], t = built.tiles[n.id];
        m.visible = g.left > 0; m.position.set(n.x - 500, (t ? t.top : 9 + HN(n)) + 30, n.y - 500);
      }
    }
""")
open(f, 'w', encoding='utf8', newline='').write(s)
print('patch 2026-11-09 part 2 applied')
