import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---------------------------------------------------------------- where the new places go on the map
rep("""const SPACE_CYCLE = ['battle', 'event', 'battle', 'chest', 'battle', 'trap', 'battle', 'stage', 'battle', 'chest', 'event', 'battle'];""",
    """const SPACE_CYCLE = ['battle', 'event', 'battle', 'chest', 'roulette', 'battle', 'trap', 'battle', 'chaos', 'stage', 'battle', 'item'];""")
rep("""  const INNER = ['battle', 'event', 'battle', 'chest', 'battle', 'trap'];""", """  const INNER = ['battle', 'item', 'event', 'magic', 'battle', 'chest', 'equip', 'battle', 'roulette', 'hotel', 'chaos', 'battle'];""")
rep("""    inner.push(add({ type: INNER[j % INNER.length],""", """    inner.push(add({ type: INNER[j],""")

# ---------------------------------------------------------------- board styles and icons for the new places
rep("""  stage: { fill: '#3a1d33', stroke: '#e892b6', icon: 'stage' },
};""", """  stage: { fill: '#3a1d33', stroke: '#e892b6', icon: 'stage' },
  item: { fill: '#1d3a2a', stroke: '#8fd48a', icon: 'bag' },
  equip: { fill: '#2a3140', stroke: '#c9d3e6', icon: 'shield' },
  magic: { fill: '#2c1f4a', stroke: '#b59cff', icon: 'wand' },
  hotel: { fill: '#3d2616', stroke: '#f0b155', icon: 'bed' },
  chaos: { fill: '#2a0f1c', stroke: '#ff5d73', icon: 'chaos' },
  roulette: { fill: '#3a2c0c', stroke: '#ffd76e', icon: 'wheel' },
};
const ICONS = {
  sword: 'M5 19 19 5M15 5h4v4M7 14l3 3M4 20l2-2', star: 'M12 4l2.2 5 5.3.4-4 3.5 1.3 5.1L12 15.3 7.2 18l1.3-5.1-4-3.5 5.3-.4z', chest: 'M4 10h16v9H4zM4 10a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4M11 13h2',
  spike: 'M4 19l4-9 4 9 4-9 4 9', stage: 'M4 18h16M6 18V9l6-4 6 4v9M10 18v-4h4v4', bell: 'M7 16V11a5 5 0 0 1 10 0v5l2 2H5zM10.5 20h3M12 4v2', castle: 'M5 20V9l2 1V7l2 1V5l3 2 3-2v3l2-1v3l2-1v11zM10 20v-4h4v4',
  bag: 'M7 9h10l1 11H6zM9 9V7a3 3 0 0 1 6 0v2', shield: 'M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6zM12 7v10', wand: 'M5 19 15 9M16 4v3M20 8h-3M18.5 5.5 17 7M12 5l.8 1.6M19 13l-1.6-.8',
  bed: 'M3 18V8M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-7v5M7 11h.01', chaos: 'M4 10h16v9H4zM4 10a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4M10.5 13.2a1.6 1.6 0 1 1 2.2 1.5c-.5.2-.7.6-.7 1M12 18h.01', wheel: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4',
};""")
rep("""  const p = (d, extra = {}) => el('path',""", """  if (ICONS[kind]) return el('path', { d: ICONS[kind], fill: 'none', stroke: color, 'stroke-width': 2.4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', transform: `translate(${x - s} ${y - s}) scale(${s / 12})` }, g);
  const p = (d, extra = {}) => el('path',""")
rep("""    const PATH = { sword: 'M5 19 19 5M15 5h4v4M7 14l3 3M4 20l2-2', star: 'M12 4l2.2 5 5.3.4-4 3.5 1.3 5.1L12 15.3 7.2 18l1.3-5.1-4-3.5 5.3-.4z', chest: 'M4 10h16v9H4zM4 10a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4M11 13h2', spike: 'M4 19l4-9 4 9 4-9 4 9', stage: 'M4 18h16M6 18V9l6-4 6 4v9M10 18v-4h4v4' }[st.icon];""",
    """    const PATH = ICONS[st.icon];""")

# ---------------------------------------------------------------- gear and magic data (provisional)
rep("""// ---------------------------------------------------------------- coins
const coins = {""", """// ---------------------------------------------------------------- equipment and magic (all PROVISIONAL: the Anvil and
// Magika Atelier prices and effects are not settled; spell names come from the proposed list in the handoff)
const GEAR = [
  { id: 'bronzeblade', slot: 'weapon', name: 'Bronze Blade', price: 150, atk: 1 },
  { id: 'knuckles', slot: 'weapon', name: 'Brass Knuckles', price: 260, atk: 1, spd: 1 },
  { id: 'oakstaff', slot: 'weapon', name: 'Oak Staff', price: 280, int: 2 },
  { id: 'ironsword', slot: 'weapon', name: 'Iron Sword', price: 320, atk: 2 },
  { id: 'crossbow', slot: 'weapon', name: 'Light Crossbow', price: 380, atk: 2, spd: 1 },
  { id: 'paddedcoat', slot: 'armor', name: 'Padded Coat', price: 140, def: 1 },
  { id: 'chainvest', slot: 'armor', name: 'Chain Vest', price: 300, def: 2 },
  { id: 'towershield', slot: 'armor', name: 'Tower Shield', price: 420, def: 3, spd: -1 },
  { id: 'swiftcharm', slot: 'acc', name: 'Swift Charm', price: 160, spd: 1 },
  { id: 'bellpendant', slot: 'acc', name: 'Bell Pendant', price: 160, int: 1 },
  { id: 'lotusring', slot: 'acc', name: 'Lotus Ring', price: 220, hp: 20 },
];
const SLOT_NAME = { weapon: 'Weapon', armor: 'Armor', acc: 'Accessory' };
const gearById = (id) => GEAR.find((g) => g.id === id);
const gearText = (g) => ['atk', 'def', 'int', 'spd', 'hp'].filter((k) => g[k]).map((k) => `${k.toUpperCase()} ${g[k] > 0 ? '+' : ''}${g[k]}`).join(' · ');
const SPELLS = {
  // battle magic: used in a fight, one charge each
  bellspark: { kind: 'battle', name: 'Bellspark', price: 120, text: 'A ringing bolt: INT hit that ignores half DEF.' },
  emberpetal: { kind: 'battle', name: 'Emberpetal', price: 180, text: 'A storm of burning petals: strong INT hit.' },
  rimebloom: { kind: 'battle', name: 'Rimebloom', price: 150, text: 'Frost flowers: INT hit and the foe slows down.' },
  mirrorchime: { kind: 'battle', name: 'Mirror Chime', price: 160, text: 'Turn the foe\\'s next attack or skill back on them.' },
  // field magic: used on the map
  lotussip: { kind: 'field', name: 'Lotus Sip', price: 120, text: 'Recover 40% HP and +6 Toll.' },
  galechime: { kind: 'field', name: 'Galechime', price: 100, text: 'Your next move is 3 spaces longer.' },
  veil: { kind: 'field', name: 'Veil', price: 90, text: 'Blocks the next trap or bad chest result.' },
  lightfingers: { kind: 'field', name: 'Light Fingers', price: 200, text: 'Try to lift 15% of a rival\\'s coins.' },
};
const SPELL_CAP = 4;

// ---------------------------------------------------------------- coins
const coins = {""")

# players carry gear and spells
rep("""    items: ['potion'], buffs: {}, status: {}, countdown: 0, fallen: false, ko: false, wins: 0,""",
    """    items: ['potion'], buffs: {}, status: {}, countdown: 0, fallen: false, ko: false, wins: 0, gear: { weapon: null, armor: null, acc: null }, spells: [], moveBonus: 0, veil: false,""")
rep("""function eff(p, stat) { return p[stat] + (p.buffs && p.buffs[stat] > 0 ? PROVISIONAL.buffAmount : 0); }""",
    """function eff(p, stat) {
  let v = p[stat] + (p.buffs && p.buffs[stat] > 0 ? PROVISIONAL.buffAmount : 0);
  if (p.gear) for (const id of Object.values(p.gear)) { const g = id && gearById(id); if (g && g[stat]) v += g[stat]; }
  return Math.max(0, v - (stat === 'spd' ? p.slow || 0 : 0));
}""")
rep("""    v: 2, nodes, players, turn: 0, round: 1,""", """    v: 3, nodes, players, turn: 0, round: 1,""")
rep("""return d && d.v === 2 ? d : null;""", """return d && d.v === 3 ? d : null;""")

# sheet: show gear and spells
rep("""    <div class="inv">${Object.keys(counts).length ?""", """    <div class="gear">${['weapon', 'armor', 'acc'].map((sl) => { const g = p.gear[sl] && gearById(p.gear[sl]); return `<span><small>${SLOT_NAME[sl]}</small>${g ? `${g.name}` : '—'}</span>`; }).join('')}</div>
    ${p.spells.length ? `<div class="inv spells">${p.spells.map((id, k) => `<button type="button" data-spell="${k}" class="${SPELLS[id].kind}">${SPELLS[id].kind === 'battle' ? '✦' : '❖'} ${SPELLS[id].name}</button>`).join('')}</div>` : ''}
    <div class="inv">${Object.keys(counts).length ?""")
rep("""  document.querySelectorAll('#sheet [data-item]').forEach((b) => b.addEventListener('click', () => useItemMenu(b.dataset.item)));""",
    """  document.querySelectorAll('#sheet [data-item]').forEach((b) => b.addEventListener('click', () => useItemMenu(b.dataset.item)));
  document.querySelectorAll('#sheet [data-spell]').forEach((b) => b.addEventListener('click', () => useFieldSpell(+b.dataset.spell)));""")
rep(""".inv .none { color: var(--mute); font-size: 12.5px; }""", """.inv .none { color: var(--mute); font-size: 12.5px; }
.gear { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 4px; margin-top: 10px; font-size: 12px; }
.gear span { background: var(--panel-2); border-radius: 8px; padding: 4px 7px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.gear small { display: block; font-size: 9.5px; letter-spacing: .1em; text-transform: uppercase; color: var(--mute); }
.inv.spells button.battle { border-color: #4e3f86; color: #cbbcff; }
.inv.spells button.field { border-color: #2f5a66; color: #a8e4f2; }
/* the magic roulette */
.wheelwrap { position: relative; width: min(300px, 76vw); aspect-ratio: 1; margin: 12px auto 4px; }
.wheel { position: absolute; inset: 0; border-radius: 50%; border: 6px solid #d1a94e; box-shadow: 0 0 0 3px #3a2c0c, 0 20px 40px -14px #000, inset 0 0 30px rgba(0,0,0,.35); transition: transform 3.6s cubic-bezier(.12,.7,.15,1); }
.wheel span { position: absolute; left: 50%; top: 50%; width: 46%; transform-origin: 0 50%; font: 600 11.5px var(--body); color: #1b1408; text-align: right; padding-right: 10px; white-space: nowrap; }
.wheelpin { position: absolute; left: 50%; top: -12px; translate: -50% 0; width: 0; height: 0; border-left: 13px solid transparent; border-right: 13px solid transparent; border-top: 24px solid #f2ebdd; filter: drop-shadow(0 3px 3px #000); z-index: 2; }
.wheelhub { position: absolute; left: 50%; top: 50%; width: 46px; height: 46px; translate: -50% -50%; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #fff3c8, #d1a94e); border: 3px solid #3a2c0c; }
.chestfx { width: 120px; height: 100px; margin: 8px auto; display: block; }
.chestfx.shake { animation: chestshake .9s; }
@keyframes chestshake { 10%, 30%, 50%, 70% { transform: rotate(-6deg) translateY(-2px); } 20%, 40%, 60%, 80% { transform: rotate(6deg) translateY(-4px); } 100% { transform: scale(1.1); } }""")

# ---------------------------------------------------------------- what happens on the new spaces
rep("""  if (n.type === 'stage') return stage(p);""", """  if (n.type === 'stage') return stage(p);
  if (n.type === 'item') return p.human ? shop(p, 'Item Shop') : aiShop(p);
  if (n.type === 'equip') return equipShop(p);
  if (n.type === 'magic') return magicShop(p);
  if (n.type === 'hotel') return p.human ? tavern(p, 'Hotel') : (p.hp < p.maxHp * 0.7 && spend(p, PROVISIONAL.tavern[1].price) ? void (p.hp = p.maxHp) : undefined);
  if (n.type === 'chaos') return chaosChest(p);
  if (n.type === 'roulette') return roulette(p);""")
rep("""async function shop(p) {
  for (;;) {
    renderSheet();
    const v = await ask({ kicker: 'Merchant',""", """function aiShop(p) {
  while (p.items.filter((x) => x === 'potion').length < 2 && p.bronze > 200 && addItem(p, 'potion')) spend(p, 60);
}
async function shop(p, title = 'Merchant') {
  for (;;) {
    renderSheet();
    const v = await ask({ kicker: title,""")
rep("""async function tavern(p) {
  const v = await ask({ kicker: 'Tavern',""", """async function tavern(p, title = 'Tavern') {
  const v = await ask({ kicker: title,""")
rep("""// ---------------------------------------------------------------- items outside battle""", """async function equipShop(p) {
  if (!p.human) {
    const best = GEAR.filter((g) => p.bronze >= g.price + 120 && (!p.gear[g.slot] || gearById(p.gear[g.slot]).price < g.price)).sort((a, b) => b.price - a.price)[0];
    if (best) { spend(p, best.price); equip(p, best); log(`<b>${esc(p.name)}</b> buys ${best.name}.`); }
    return;
  }
  for (;;) {
    renderSheet();
    const v = await ask({ kicker: 'Equipment Shop', title: `You have ${coins.text(p.bronze)}`, wide: true,
      body: `<p class="hint">One weapon, one armor, one accessory. Your old piece sells back for half. <span class="tag prov">prices provisional</span></p>`,
      choices: [...GEAR.map((g) => { const cur = p.gear[g.slot] && gearById(p.gear[g.slot]); const owned = cur && cur.id === g.id; const cost = g.price - (cur && !owned ? Math.floor(cur.price / 2) : 0); return { label: `${g.name} · ${coins.text(g.price)}${owned ? ' · equipped' : ''}`, sub: `${SLOT_NAME[g.slot]} · ${gearText(g)}${cur && !owned ? ` · trade in ${cur.name} (pay ${coins.text(cost)})` : ''}`, value: g.id, disabled: owned || p.bronze < cost }; }), { label: 'Done', value: null }] });
    if (!v) return;
    const g = gearById(v);
    const cur = p.gear[g.slot] && gearById(p.gear[g.slot]);
    const cost = g.price - (cur ? Math.floor(cur.price / 2) : 0);
    if (spend(p, cost)) { equip(p, g); Bell.coin(); log(`<b>${esc(p.name)}</b> equips ${g.name}.`); levelUp(g.name); }
  }
}
function equip(p, g) {
  const cur = p.gear[g.slot] && gearById(p.gear[g.slot]);
  if (cur && cur.hp) { p.maxHp -= cur.hp; p.hp = Math.min(p.hp, p.maxHp); }
  p.gear[g.slot] = g.id;
  if (g.hp) { p.maxHp += g.hp; p.hp += g.hp; }
}
async function magicShop(p) {
  if (!p.human) {
    if (p.spells.length < 2 && p.bronze > 320) { const id = pick(['bellspark', 'rimebloom', 'lotussip']); spend(p, SPELLS[id].price); p.spells.push(id); log(`<b>${esc(p.name)}</b> learns ${SPELLS[id].name}.`); }
    return;
  }
  for (;;) {
    renderSheet();
    const v = await ask({ kicker: 'Magic Shop', title: `You have ${coins.text(p.bronze)}`, wide: true,
      body: `<p class="hint">Battle magic is cast in a fight; field magic on the map. Each is one charge. Spell slots ${p.spells.length}/${SPELL_CAP}. <span class="tag prov">proposed names · provisional</span></p>`,
      choices: [...Object.entries(SPELLS).map(([id, sp]) => ({ label: `${sp.kind === 'battle' ? '✦ Battle' : '❖ Field'} · ${sp.name} · ${coins.text(sp.price)}`, sub: sp.text, value: id, disabled: p.bronze < sp.price || p.spells.length >= SPELL_CAP })), { label: 'Done', value: null }] });
    if (!v) return;
    if (spend(p, SPELLS[v].price)) { p.spells.push(v); Bell.release(); log(`<b>${esc(p.name)}</b> learns ${SPELLS[v].name}.`); }
  }
}
async function useFieldSpell(k) {
  const p = me();
  if (S.turn !== 0 || busy || S.chapter.over) return;
  const id = p.spells[k];
  const sp = SPELLS[id];
  if (sp.kind === 'battle') return tell(sp.name, 'This is battle magic. Cast it during a fight with the Magic buttons.');
  if (id === 'lotussip') { p.spells.splice(k, 1); const h = heal(p, p.maxHp * 0.4); changeToll(p, 6, 'Lotus Sip'); log(`You cast Lotus Sip (+${h} HP).`); Bell.release(); }
  if (id === 'galechime') { p.spells.splice(k, 1); p.moveBonus = 3; log('You cast Galechime. Your next move goes 3 further.'); }
  if (id === 'veil') { p.spells.splice(k, 1); p.veil = true; log('You cast Veil. The next bad surprise will miss you.'); }
  if (id === 'lightfingers') {
    const targets = S.players.slice(1).filter((r) => r.bronze > 0);
    const t = await ask({ kicker: 'Light Fingers', title: 'Whose purse?', choices: [...targets.map((r) => ({ label: r.name, sub: coins.text(r.bronze), value: r })), { label: 'Never mind', value: null }] });
    if (!t) return;
    p.spells.splice(k, 1);
    if (t.veil) { t.veil = false; log(`<b>${esc(t.name)}</b>'s Veil turns the spell aside.`); }
    else if (Math.random() < 0.6) { const n = Math.floor(t.bronze * 0.15); t.bronze -= n; gainBronze(p, n, `Light Fingers on ${t.name}`); }
    else log(`Light Fingers slips. <b>${esc(t.name)}</b> keeps their coins.`);
  }
  renderAll(); save();
}
const CHAOS = [
  { w: 22, good: true, run: (p) => { const n = ri(150, 320); gainBronze(p, n, 'Chaos Chest'); return `A rush of coins: ${coins.text(n)}.`; } },
  { w: 5, good: true, run: (p) => { gainBronze(p, 10000, 'Chaos Chest'); return 'A whole Gold coin glitters inside!'; } },
  { w: 14, good: true, run: (p) => { const id = pick(Object.keys(SPELLS)); if (p.spells.length < SPELL_CAP) { p.spells.push(id); return `A spell page: ${SPELLS[id].name}.`; } gainBronze(p, 100, 'Chaos Chest'); return 'A spell page, but your book is full. You sell it.'; } },
  { w: 10, good: true, run: (p) => { const g = pick(GEAR.filter((x) => x.price <= 320)); const cur = p.gear[g.slot] && gearById(p.gear[g.slot]); if (!cur || cur.price < g.price) { equip(p, g); return `A ${g.name}, and it fits. Equipped.`; } gainBronze(p, Math.floor(g.price / 2), 'Chaos Chest'); return `A ${g.name}. You already have better, so you sell it.`; } },
  { w: 18, good: false, ambush: true, run: () => 'The lid bites. Something climbs out!' },
  { w: 16, good: false, run: (p) => { changeToll(p, -12, 'Chaos Chest'); return 'A wrong note rings out of the box. Toll −12.'; } },
  { w: 10, good: false, run: (p) => { const n = Math.floor(p.bronze * 0.25); gainBronze(p, -n, 'Chaos Chest'); return `The chest eats a quarter of your coins (${coins.text(n)}).`; } },
];
async function chaosChest(p) {
  let roll = Math.random() * CHAOS.reduce((a, c) => a + c.w, 0), c = CHAOS[0];
  for (const x of CHAOS) { if ((roll -= x.w) < 0) { c = x; break; } }
  if (!c.good && p.veil) { p.veil = false; log(`<b>${esc(p.name)}</b>'s Veil keeps the Chaos Chest shut.`); if (p.human) await tell('Chaos Chest', 'Your Veil shimmers and the chest stays shut. Nothing happens.', 'Chaos Chest'); return; }
  if (p.human) {
    const go = await ask({ kicker: 'Chaos Chest', title: 'A chest that hums the wrong note', body: `<svg class="chestfx" viewBox="0 0 120 100"><rect x="18" y="44" width="84" height="46" rx="6" fill="#2a0f1c" stroke="#ff5d73" stroke-width="3"/><path d="M18 50a20 18 0 0 1 20-18h44a20 18 0 0 1 20 18" fill="#3a1424" stroke="#ff5d73" stroke-width="3"/><circle cx="60" cy="62" r="7" fill="#ff5d73"/></svg><p>Anything could be inside. Good or bad.</p>`, choices: [{ label: 'Open it', value: true, primary: true }, { label: 'Leave it shut', value: false }] });
    if (!go) return;
    const v = document.createElement('div');
    v.className = 'veil';
    v.innerHTML = `<div class="modal"><p class="kicker">Chaos Chest</p><svg class="chestfx shake" viewBox="0 0 120 100"><rect x="18" y="44" width="84" height="46" rx="6" fill="#2a0f1c" stroke="#ff5d73" stroke-width="3"/><path d="M18 50a20 18 0 0 1 20-18h44a20 18 0 0 1 20 18" fill="#3a1424" stroke="#ff5d73" stroke-width="3"/><circle cx="60" cy="62" r="7" fill="#ff5d73"/></svg></div>`;
    layer.appendChild(v);
    Bell.rattle(9);
    await sleep(REDUCED ? 100 : 950);
    v.remove();
  }
  ripple(p.node, c.good ? '#ffd76e' : '#ff5d73', true);
  if (c.ambush) {
    const foe = monsterFor(1, nodeOf(p).region || 'heart');
    foe.name = `Chest Mimic (${foe.name})`;
    if (p.human) await tell('Chaos Chest', c.run(p), 'Chaos Chest');
    const r = await battle(p, foe);
    if (r === 'win') await afterVictory(p, foe); else knockout(p);
    return;
  }
  const text = c.run(p);
  if (c.good) Bell.win(); else Bell.dissonance();
  log(`<b>${esc(p.name)}</b> opens a Chaos Chest: ${text}`);
  if (p.human) await tell(c.good ? 'Lucky!' : 'Unlucky…', text, 'Chaos Chest');
}
const WHEEL = [
  { label: '+100B', color: '#ffd76e', run: (p) => (gainBronze(p, 100, 'Magic Roulette'), `You win ${coins.text(100)}.`) },
  { label: 'Full heal', color: '#8fd48a', run: (p) => { p.hp = p.maxHp; return 'Your HP is full.'; } },
  { label: 'ATK up', color: '#ff9f80', run: (p) => { p.buffs.atk = PROVISIONAL.buffTurns; return 'ATK up for a few turns.'; } },
  { label: 'Free spell', color: '#b59cff', run: (p) => { const id = pick(Object.keys(SPELLS)); if (p.spells.length < SPELL_CAP) { p.spells.push(id); return `You learn ${SPELLS[id].name}.`; } return 'A spell, but your book is full.'; } },
  { label: 'Warp', color: '#8fd6ea', run: (p) => { const opts = S.nodes.filter((n) => n.type !== 'town' && n.type !== 'capital'); p.node = pick(opts).id; p.prev = -1; drawBoard(); ripple(p.node, '#8fd6ea', true); return 'The wheel flings you somewhere else on the map.'; } },
  { label: '−50B', color: '#e0645a', run: (p) => { const n = Math.min(p.bronze, 50); gainBronze(p, -n, 'Magic Roulette'); return `You lose ${coins.text(n)}.`; } },
  { label: 'Toll +10', color: '#a8e4f2', run: (p) => (changeToll(p, 10, 'Magic Roulette'), 'A clear bell. Toll +10.') },
  { label: 'Toll −8', color: '#f0b155', run: (p) => (changeToll(p, -8, 'Magic Roulette'), 'A sour note. Toll −8.') },
];
async function roulette(p) {
  const k = ri(0, WHEEL.length - 1);
  const seg = WHEEL[k];
  if (!p.human) { const text = seg.run(p); const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, seg.label, seg.color); log(`<b>${esc(p.name)}</b> spins the Magic Roulette: ${text}`); return; }
  const go = await ask({ kicker: 'Magic Roulette', title: 'Spin the wheel?', body: '<p>Eight chances. Most of them are kind.</p>', choices: [{ label: 'Spin', value: true, primary: true }, { label: 'Walk on', value: false }] });
  if (!go) return;
  const n = WHEEL.length, step = 360 / n;
  const grad = WHEEL.map((w, i) => `${w.color} ${i * step}deg ${(i + 1) * step}deg`).join(',');
  const v = document.createElement('div');
  v.className = 'veil';
  v.innerHTML = `<div class="modal" style="text-align:center"><p class="kicker">Magic Roulette</p><h3>Round and round…</h3>
    <div class="wheelwrap"><div class="wheelpin"></div><div class="wheel" style="background:conic-gradient(${grad})">${WHEEL.map((w, i) => `<span style="transform:rotate(${i * step + step / 2 - 90}deg)">${w.label}</span>`).join('')}</div><div class="wheelhub"></div></div>
    <p class="hint" id="wheelres">&nbsp;</p><div class="choices"><button type="button" class="primary" disabled id="wheelok">Continue</button></div></div>`;
  layer.appendChild(v);
  const wheel = v.querySelector('.wheel');
  Bell.rattle(14);
  await sleep(50);
  const turn = 360 * 5 + (360 - (k * step + step / 2)) + rand(-step * 0.3, step * 0.3);
  wheel.style.transform = `rotate(${turn}deg)`;
  await sleep(REDUCED ? 100 : 3700);
  const text = seg.run(p);
  Bell.win();
  v.querySelector('#wheelres').innerHTML = `<b style="color:${seg.color}">${seg.label}</b> · ${text}`;
  log(`You spin the Magic Roulette: ${text}`);
  renderSheet();
  const ok = v.querySelector('#wheelok');
  ok.disabled = false;
  await new Promise((r) => ok.addEventListener('click', r, { once: true }));
  v.remove();
}

// ---------------------------------------------------------------- items outside battle""")

# Veil blocks traps; Galechime adds to the move
rep("""  if (n.type === 'trap') {
    const t = pick(['blight', 'jinx', 'siren']);""", """  if (n.type === 'trap') {
    if (p.veil) { p.veil = false; log(`<b>${esc(p.name)}</b>'s Veil turns a trap aside.`); if (p.human) await tell('A trap', 'Your Veil shimmers. The trap misses you.', 'Trap'); return; }
    const t = pick(['blight', 'jinx', 'siren']);""")
rep("""  if (jinx) steps = Math.max(1, steps - jinx);""", """  if (jinx) steps = Math.max(1, steps - jinx);
  if (p.moveBonus) { steps += p.moveBonus; p.moveBonus = 0; }""")

# ---------------------------------------------------------------- battle magic in fights
rep("""          <button type="button" data-a="potion" ${ended || !p.items.includes('potion') ? 'disabled' : ''}>Potion<small>${p.items.filter((i) => i === 'potion').length} left · half max HP.</small></button>""",
    """          <button type="button" data-a="potion" ${ended || !p.items.includes('potion') ? 'disabled' : ''}>Potion<small>${p.items.filter((i) => i === 'potion').length} left · half max HP.</small></button>
          ${[...new Set(p.spells.filter((id) => SPELLS[id].kind === 'battle'))].map((id) => `<button type="button" data-a="spell:${id}" ${ended ? 'disabled' : ''} style="border-color:#4e3f86">✦ ${SPELLS[id].name}<small>${p.spells.filter((x) => x === id).length} charge(s) · ${SPELLS[id].text}</small></button>`).join('')}""")
rep("""      if (a === 'bargain') changeToll(p, -PROVISIONAL.bargainToll, 'Bargain');""", """      if (a === 'bargain') changeToll(p, -PROVISIONAL.bargainToll, 'Bargain');
      if (a.startsWith('spell:')) { const id = a.slice(6); p.spells.splice(p.spells.indexOf(id), 1); lines.push(`You cast ${SPELLS[id].name}!`); Bell.release(); }""")
rep("""    if (xa === 'defend' || xa === 'counter') continue;""", """    if (xa === 'defend' || xa === 'counter' || xa === 'spell:mirrorchime' || xa === 'none') continue;""")
rep("""    if (xa === 'attack' || xa === 'bargain') {""", """    if (xa.startsWith('spell:')) {
      const id = xa.slice(6);
      const int = eff(x, 'int');
      if (id === 'bellspark') { dmg = PROVISIONAL.damage(int + 1, Math.floor(def / 2)) * 1.5; text = `${x.name} casts Bellspark`; }
      if (id === 'emberpetal') { dmg = PROVISIONAL.damage(int + 2, def) * 1.8; text = `${x.name} casts Emberpetal`; }
      if (id === 'rimebloom') { dmg = PROVISIONAL.damage(int + 1, def) * 1.1; y.slow = (y.slow || 0) + 2; text = `${x.name} casts Rimebloom (SPD −2)`; }
    } else if (xa === 'attack' || xa === 'bargain') {""")
rep("""    if (ya === 'counter' && (xa === 'attack' || xa === 'bargain')) {""", """    if (ya === 'spell:mirrorchime' && xa !== 'defend') {
      const back = Math.round(dmg);
      x.hp = Math.max(0, x.hp - back);
      FX.push({ from: y, to: x, dmg: back, counter: true });
      out(`${y.name}'s Mirror Chime rings! ${x.name} takes their own ${back}.`);
      continue;
    }
    if (ya === 'counter' && (xa === 'attack' || xa === 'bargain')) {""")
rep("""  foe.cooldown = 0; p.cooldown = 0; p.shred = 0; foe.shred = 0;""", """  foe.cooldown = 0; p.cooldown = 0; p.shred = 0; foe.shred = 0; p.slow = 0; foe.slow = 0;""")
# AI casts its battle magic sometimes
rep("""      let act = p.cooldown <= 0 && Math.random() < 0.35 ? 'skill' : Math.random() < 0.15 ? 'defend' : 'attack';""", """      let act = p.cooldown <= 0 && Math.random() < 0.35 ? 'skill' : Math.random() < 0.15 ? 'defend' : 'attack';
      const bs = p.spells.find((id) => SPELLS[id].kind === 'battle' && id !== 'mirrorchime');
      if (bs && Math.random() < 0.3) { p.spells.splice(p.spells.indexOf(bs), 1); act = `spell:${bs}`; }""")

# ---------------------------------------------------------------- 3D props for the new places
rep("""        g.traverse((o) => (o.userData.nodeId = n.id));
        root.add(g);
        tiles[n.id] = { mesh: g, tile, top: p.y + 9 };""", """        const prop = makeProp(n.type);
        if (prop) { prop.position.set(0, 9, -11); g.add(prop); props.push({ prop, type: n.type }); }
        g.traverse((o) => (o.userData.nodeId = n.id));
        root.add(g);
        tiles[n.id] = { mesh: g, tile, top: p.y + 9 };""")
rep("""  // state built per map
  let built = null;""", """  // little buildings and objects standing on the special spaces
  const props = [];
  const wheelTex = tex(128, 128, (g) => { const cols = ['#ffd76e', '#8fd48a', '#ff9f80', '#b59cff', '#8fd6ea', '#e0645a', '#a8e4f2', '#f0b155']; cols.forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.moveTo(64, 64); g.arc(64, 64, 62, (i * Math.PI) / 4, ((i + 1) * Math.PI) / 4); g.fill(); }); g.fillStyle = '#3a2c0c'; g.beginPath(); g.arc(64, 64, 12, 0, 7); g.fill(); });
  function makeProp(type) {
    const g = new T.Group();
    const roof = (color, w) => { const r = new T.Mesh(new T.ConeGeometry(w, 9, 4), mat(color)); r.rotation.y = Math.PI / 4; return r; };
    if (type === 'item') { const b = new T.Mesh(new T.BoxGeometry(16, 10, 10), mat(0xe9dcc0)); b.position.y = 5; g.add(b); const r = roof(0x4f9a5a, 13); r.position.y = 14.5; g.add(r); const a = new T.Mesh(new T.BoxGeometry(18, 1.5, 6), mat(0x8fd48a)); a.position.set(0, 8, 6); g.add(a); }
    else if (type === 'equip') { const b = new T.Mesh(new T.BoxGeometry(14, 14, 12), mat(0x8a93a6, { metalness: 0.5 })); b.position.y = 7; g.add(b); const r = roof(0x4a5266, 12); r.position.y = 18.5; g.add(r); const sh = new T.Mesh(new T.CylinderGeometry(5, 5, 1.5, 16), mat(0xd1a94e, { metalness: 0.7 })); sh.rotation.x = Math.PI / 2; sh.position.set(0, 8, 6.5); g.add(sh); }
    else if (type === 'magic') { const t = new T.Mesh(new T.CylinderGeometry(5, 7, 18, 8), mat(0x3a2c66)); t.position.y = 9; g.add(t); const c = new T.Mesh(new T.ConeGeometry(8, 16, 8), mat(0x7b5ccc)); c.position.y = 26; g.add(c); const o = new T.Mesh(new T.OctahedronGeometry(4.5), new T.MeshStandardMaterial({ color: 0xcbbcff, emissive: 0x6a4ad0, roughness: 0.2 })); o.position.y = 40; o.userData.spin = true; g.add(o); const gl = glow(0xb59cff, 40, 0.7); gl.position.y = 40; g.add(gl); }
    else if (type === 'hotel') { const b = new T.Mesh(new T.BoxGeometry(18, 14, 12), mat(0xe8c9a0)); b.position.y = 7; g.add(b); const r = roof(0xa0522d, 14); r.position.y = 18.5; g.add(r); const w = glow(0xffc477, 22, 0.8); w.position.set(0, 7, 6.5); g.add(w); }
    else if (type === 'chest') { const b = new T.Mesh(new T.BoxGeometry(12, 7, 8), mat(0x8a5a2a)); b.position.y = 3.5; g.add(b); const l = new T.Mesh(new T.CylinderGeometry(4, 4, 12, 12, 1, false, 0, Math.PI), mat(0xd1a94e, { metalness: 0.6 })); l.rotation.z = Math.PI / 2; l.position.y = 7; g.add(l); }
    else if (type === 'chaos') { const b = new T.Mesh(new T.BoxGeometry(13, 8, 9), mat(0x2a0f1c)); b.position.y = 4; g.add(b); const l = new T.Mesh(new T.CylinderGeometry(4.5, 4.5, 13, 12, 1, false, 0, Math.PI), mat(0x5a1428, { emissive: 0x3a0612 })); l.rotation.z = Math.PI / 2; l.position.y = 8; l.userData.rattle = true; g.add(l); const gl = glow(0xff5d73, 46, 0.6); gl.position.y = 8; gl.userData.pulse = true; g.add(gl); }
    else if (type === 'roulette') { const post = new T.Mesh(new T.CylinderGeometry(1.5, 2, 18, 8), mat(0x5b4030)); post.position.y = 9; g.add(post); const w = new T.Mesh(new T.CylinderGeometry(11, 11, 2, 32), [mat(0xd1a94e, { metalness: 0.6 }), new T.MeshStandardMaterial({ map: wheelTex }), new T.MeshStandardMaterial({ map: wheelTex })]); w.rotation.x = Math.PI / 2; w.position.y = 22; w.userData.wheel = true; g.add(w); }
    else return null;
    return shadowy(g);
  }
  // state built per map
  let built = null;""")
rep("""      arrows.forEach((a, i) => { a.position.y = a.userData.base""", """      for (const { prop } of props) prop.children.forEach((o) => { if (o.userData.spin) { o.rotation.y = time * 1.5; o.position.y = 40 + Math.sin(time * 2) * 2; } if (o.userData.wheel) o.rotation.y = time * 0.8; if (o.userData.rattle) o.rotation.x = Math.sin(time * 9) * 0.06; if (o.userData.pulse) o.material.opacity = 0.4 + Math.sin(time * 3) * 0.25; });
      arrows.forEach((a, i) => { a.position.y = a.userData.base""")
rep("""    if (built) { scene.remove(built.root); }""", """    if (built) { scene.remove(built.root); }
    props.length = 0;""")

# ---------------------------------------------------------------- calmer terrain colours
rep("""moor: C3(0x7d6c54), heather: C3(0x6c5476), rock: C3(0x6f6a78), snow: C3(0xeef2f8), cliff: C3(0x545062) };""", """moor: C3(0x6a6040), heather: C3(0x5a4a52), rock: C3(0x5f5a66), snow: C3(0xdfe5ee), cliff: C3(0x46424f) };""")
rep("""    if (h > 118) c.lerp(PAL.snow, ss(118, 150, h));""", """    if (h > 135) c.lerp(PAL.snow, ss(135, 175, h));""")

# notes
rep("""      <li>Town management: rebuild""", """      <li>Places on the map: Item Shop, Equipment Shop (weapon, armor, accessory; sellback 50%), Magic Shop (battle and field magic, one charge each), Hotel, Treasure Chest, Chaos Chest (good or bad) and Magic Roulette. Their prices and effects are stand-ins.</li>
      <li>Town management: rebuild""")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
