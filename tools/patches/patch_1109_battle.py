# Petyr's patch report (2026-11-09), part 1: the 7 classes and the Dokapon-style battle system.
#   - JOBS: Battle Skill (with success chance), Passive, Level Up Bonus and bag size for all 7 classes [locked by Petyr]
#   - Characters are looks only: everyone starts HP 100, ATK/DEF/INT/SPD 2; the old character perks are gone [§2.4]
#   - Battles alternate: the attacker picks Attack / Strike / Magic / Escape (class skill under Attack, proposal A),
#     the defender picks Defend / Counter / Magic Def / Give Up [§3]
#   - Critical check: faster cursor for everyone (+40%), Bowman's box 1.5x wider (Keen Eye) [§4]
#   - Auto-Recovery before damage over time; a failed Battle Skill loses the turn; no Toll-paying skills in battle
# Every value the report leaves open is in BATTLE / CRIT_CHECK / USE_LIMITS, labelled "pending Petyr".
import re
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'PATCH_1109' in s:
    raise SystemExit('already applied')

def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:90])
    s = s.replace(a, b)

def cut(start, end):
    i = s.index(start); j = s.index(end, i)
    return i, j

# ---------------------------------------------------------------- 1. classes
i, j = cut('const JOBS = {', 'const FIRST_JOBS')
s = s[:i] + r'''// PATCH_1109 · classes from Petyr's patch report (2026-11-09) [locked]. Skills roll their success chance; a failure loses the turn.
const JOBS = {
  wanderer: { name: 'Dream Wanderer', th: 'นักผจญฝัน', color: '#d9d2ec', weapon: 'Bare hands', text: 'The starting class. Fights bare-handed.', bag: 15, lvUp: ['hp', 'rand'],
    skill: { id: 'secondwind', name: 'Second Wind', chance: 0.8, text: 'Heal 25% of max HP.' },
    passive: { id: 'hope', name: 'Hope', text: 'Change class at Job Lv 10.' } },
  gladiator: { name: 'Gladiator', color: '#e0806a', text: 'Physical front line.', bag: 20, lvUp: ['atk', 'rand'],
    skill: { id: 'powercharge', name: 'Power Charge', chance: 0.8, text: 'ATK ×1.5 on your next Attack or Strike. Stacks.' },
    passive: { id: 'battlerhythm', name: 'Battle Rhythm', text: 'On the map, use 1 item and 1 field spell in the same turn. (Working title.)' } },
  duelist: { name: 'Duelist', color: '#e7c35a', text: 'Fast fighter.', bag: 20, lvUp: ['spd', 'rand'],
    skill: { id: 'featherfoot', name: 'Feather Foot', chance: 0.8, text: 'SPD ×1.5 (harder to hit) until you attack or the fight ends. Stacks.' },
    passive: { id: 'frenzy', name: 'Frenzy', text: 'Below 20% HP, ATK, DEF, INT and SPD are ×1.5.' } },
  bowman: { name: 'Bowman', color: '#8fd48a', text: 'Ranged fighter.', bag: 20, lvUp: ['atk', 'spd'],
    skill: { id: 'slipaway', name: 'Slip Away', chance: 0.8, text: 'Escape from the fight, with no Toll cost.' },
    passive: { id: 'keeneye', name: 'Keen Eye', text: 'The Critical box is 1.5× wider.' } },
  caster: { name: 'Caster', color: '#8fb6ff', text: 'Magic.', bag: 20, lvUp: ['int', 'spd'],
    skill: { id: 'mindconc', name: 'Mind Concentration', chance: 1, text: 'MAG ×1.5 on your next Magic. Stacks.' },
    passive: { id: 'multicast', name: 'Multi-cast', text: 'On the map, cast 2 field spells in one turn.' } },
  conjurer: { name: 'Conjurer', color: '#f2a5c8', weapon: 'One-handed magic staff', text: 'Healer.', bag: 20, lvUp: ['atk', 'spd'],
    skill: { id: 'rejuvenation', name: 'Rejuvenation', chance: 0.75, text: 'Heal all HP.' },
    passive: { id: 'autorecovery', name: 'Auto-Recovery', text: 'Recover 2 × Base Lv HP at the start of every turn, before damage over time.' } },
  tinker: { name: 'Tinker', color: '#c6a07a', weapon: 'Hammer', text: 'Devices.', bag: 25, lvUp: ['atk', 'int'],
    skill: { id: 'electric', name: 'Electric Current', chance: 0.5, text: 'The foe loses half its current HP at the start of its next 3 turns. Can\'t be cured.' },
    passive: { id: 'tinkerer', name: 'Tinkerer', text: 'On the map, use 2 items in one turn.' } },
};
const invCap = (p) => (p && JOBS[p.job] && JOBS[p.job].bag) || 15;
// map-turn limits for items and field spells (Gladiator / Caster / Tinker passives); everyone else: one use a turn [pending Petyr: the base limit]
const USE_LIMITS = { gladiator: { item: 1, spell: 1, total: 2 }, caster: { item: 1, spell: 2, total: 2 }, tinker: { item: 2, spell: 1, total: 2 } };
const useLimit = (p) => USE_LIMITS[p.job] || { item: 1, spell: 1, total: 1 };
function canUse(p, kind) { const L = useLimit(p), u = p.turnUse || { item: 0, spell: 0 }; return u[kind] < L[kind] && u.item + u.spell < L.total; }
function markUse(p, kind) { p.turnUse ||= { item: 0, spell: 0 }; p.turnUse[kind]++; }
// level-up bonus: the class's two stats on top of the 3 free points [pending Petyr: added or instead; "HP +1" read as one HP point = +10 HP]
function lvBonus(p) {
  const got = []; let first = null;
  for (let st of (JOBS[p.job] && JOBS[p.job].lvUp) || []) {
    if (st === 'rand') { const opts = ['atk', 'def', 'int', 'spd'].filter((k) => k !== first && p[k] < CONFIRMED.firstClassCap); if (!opts.length) continue; st = pick(opts); }
    first ||= st;
    if (st === 'hp') { p.maxHp += CONFIRMED.hpPerPoint; p.hp += CONFIRMED.hpPerPoint; got.push(`HP +${CONFIRMED.hpPerPoint}`); }
    else if (p[st] < CONFIRMED.firstClassCap) { p[st]++; got.push(`${st.toUpperCase()} +1`); }
  }
  if (got.length) log(`<b>${esc(p.name)}</b>'s ${JOBS[p.job].name} bonus: ${got.join(', ')}.`);
}
''' + s[j:]

# characters are looks only now
i, j = cut('const CLASSES = {', 'const classOf = ')
s = s[:i] + r'''// PATCH_1109 §2.4: every new player starts HP 100, ATK/DEF/INT/SPD 2. Characters are looks; abilities come from the class.
const CLASSES = Object.fromEntries([0, 1, 2, 3, 4, 5].map((k) => [k, { role: 'Dreamer', hp: 100, atk: 2, def: 2, int: 2, spd: 2, perk: null, perkName: 'Dreamer', perkText: 'Everyone starts as a Dreamer (HP 100, ATK/DEF/INT/SPD 2) and picks a class at Job Lv 10.' }]));
''' + s[j:]
s = s.replace('};const classOf = ', 'const classOf = ', 1)

# Frenzy, and stats
rep("  if (p.forge && p.forge[stat]) v += p.forge[stat]; // Brannoc's tempering\n",
    "  if (p.forge && p.forge[stat]) v += p.forge[stat]; // Brannoc's tempering\n  if (p.job === 'duelist' && p.maxHp && p.hp > 0 && p.hp < p.maxHp * 0.2) v = Math.floor(v * 1.5); // Frenzy\n")
# bag size
s = s.replace("a.items = s.items.map(String).slice(0, PROVISIONAL.inventoryCap)", "a.items = s.items.map(String).slice(0, invCap(a))")
s = s.replace("PROVISIONAL.inventoryCap", "invCap(p)").replace("  invCap(p): 8,", "  inventoryCap: 15, // now per class: invCap(p)")
# level-up bonus
rep("p.lv++; p.points += CONFIRMED.pointsPerLevel;", "p.lv++; p.points += CONFIRMED.pointsPerLevel; lvBonus(p);")
# the sheet shows the class passive
rep("${classOf(p) ? `<div class=\"perkline\">✦ <b>${classOf(p).perkName}</b> · ${classOf(p).perkText}</div>` : ''}",
    "${JOBS[p.job] && JOBS[p.job].passive ? `<div class=\"perkline\">✦ <b>${JOBS[p.job].passive.name}</b> · ${JOBS[p.job].passive.text}</div>` : ''}")
# the class change dialog lists skill and passive
rep("choices: FIRST_JOBS.map((j) => ({ label: JOBS[j].name, sub: `${JOBS[j].text} Skill: ${JOBS[j].skill.name} — ${JOBS[j].skill.text}`, value: j })),",
    "choices: FIRST_JOBS.map((j) => ({ label: JOBS[j].name, sub: `Skill: ${JOBS[j].skill.name} (${Math.round(JOBS[j].skill.chance * 100)}%): ${JOBS[j].skill.text} · Passive: ${JOBS[j].passive.name}: ${JOBS[j].passive.text} · Bag ${JOBS[j].bag}`, value: j })),")
rep("ok('Every character class has a role perk, and magic classes have a spell', Object.values(CLASSES).every((c) => c.perk && c.perkText && (!c.magic || c.spell)));",
    "ok('Every class has a Battle Skill, a Passive, a level-up bonus and a bag (patch 2026-11-09)', Object.values(JOBS).every((j) => j.skill && j.skill.chance > 0 && j.passive && j.lvUp && j.bag));")

# start of a map turn: Auto-Recovery, and reset the item/spell uses
rep("function beginTurnEffects(p) {\n", "function beginTurnEffects(p) {\n  p.turnUse = { item: 0, spell: 0 };\n  if (p.job === 'conjurer' && p.hp < p.maxHp) { const h = heal(p, 2 * (p.lv || 1)); if (h) log(`<b>${esc(p.name)}</b>'s Auto-Recovery restores ${h} HP.`); }\n")

# ---------------------------------------------------------------- 2. the critical check
rep("function timingBar(host, foe) {", "// PATCH_1109 §4 [locked: faster cursor, wider box for Bowman; amounts are starting values]\nconst CRIT_CHECK = { speedMult: 1.4, box: 13, keenEye: 1.5 };\nfunction timingBar(host, foe, who = null) {")
rep("    const zone = 13, gStart = rand(18, 87 - zone); // green zone, % of the bar\n    const speed = foe.kind === 'monster' ? 115 : foe.kind === 'pvp' ? 130 : 150; // % per second",
    "    const zone = CRIT_CHECK.box * (who && who.job === 'bowman' ? CRIT_CHECK.keenEye : 1), gStart = rand(18, 87 - zone); // the box, % of the bar\n    const speed = (foe.kind === 'monster' ? 115 : foe.kind === 'pvp' ? 130 : 150) * CRIT_CHECK.speedMult; // % per second")
rep("<p>Tap when the marker is in the <b>green</b> for a critical hit!</p>", "<p>Stop the marker in the <b>box</b> for a <b>Critical Strike</b>!</p>")
rep("bar.querySelector('p').innerHTML = crit ? '<b>CRITICAL HIT!</b>' : 'A normal hit.';", "bar.querySelector('p').innerHTML = crit ? '<b>CRITICAL STRIKE!</b>' : 'A normal hit.';")

# ---------------------------------------------------------------- 3. the battle engine
engine = r'''// ---------------------------------------------------------------- PATCH_1109 §3: Dokapon-style battle
// One exchange = one attacker, one defender; then the roles swap. Values marked "pending Petyr" are starting values.
const BATTLE = {
  strikeMult: 1.5,                       // pending Petyr: the Strike multiplier
  // damage taken by the defender for each pair; Strike vs Counter is handled separately (the striker takes it) [pending Petyr: 15 pairs]
  vs: { attack: { defend: 0.5, counter: 1, magicdef: 1 }, strike: { defend: 0.75, magicdef: 1 }, magic: { defend: 0.75, counter: 1, magicdef: 0.25 } },
  counterBack: 1,                        // a Counter returns the whole Strike
  dodgePerSpd: 0.05, dodgeMax: 0.3,      // SPD gives a chance to dodge Attack and Strike (Feather Foot counts)
  escape: { base: 0.5, perSpd: 0.06, min: 0.2, max: 0.85 }, // pending Petyr: Escape chance
  stackStep: 0.5, stackMax: 3,           // pending Petyr: Power Charge / Feather Foot / Mind Concentration add +0.5 per use, up to 3 uses (×2.5)
  ecTurns: 3, ecFloor: 1,                // pending Petyr: Electric Current works on bosses but can't take a foe below 1 HP; casting again refreshes it
  monsterMagicMult: 1.2,
  aiOffense: { attack: 0.55, strike: 0.3, magic: 0.15 }, aiDefense: { defend: 0.45, counter: 0.3, magicdef: 0.25 },
};
let SIM = false; // true while the odds are being simulated: no logs, sounds or Toll changes
const stackMult = (n) => 1 + BATTLE.stackStep * (n || 0);
function battleReset(x) { Object.assign(x, { cooldown: 0, shred: 0, slow: 0, crit: false, charge: 0, feather: 0, focus: 0, ec: 0, ecBy: null, mirror: false }); }
const battleSpells = (x) => [...new Set((x.spells || []).filter((id) => SPELLS[id] && SPELLS[id].kind === 'battle'))];
function firstAttacker(a, b) { return eff(a, 'spd') * stackMult(a.feather) >= eff(b, 'spd') * stackMult(b.feather) ? a : b; } // pending Petyr: who attacks first
const escapeChance = (x, y) => clamp(BATTLE.escape.base + BATTLE.escape.perSpd * (eff(x, 'spd') * stackMult(x.feather) - eff(y, 'spd')), BATTLE.escape.min, BATTLE.escape.max);
// the start of someone's turn: Auto-Recovery first, then damage over time [locked]
function startTurn(x, out) {
  FX = [];
  if (x.job === 'conjurer' && x.hp > 0 && x.hp < x.maxHp) { const h = heal(x, 2 * (x.lv || 1)); if (h) { FX.push({ to: x, heal: h }); out(`${x.name}'s Auto-Recovery: +${h} HP.`); } }
  if (x.ec > 0 && x.hp > BATTLE.ecFloor) { const before = x.hp; x.hp = Math.max(BATTLE.ecFloor, Math.ceil(x.hp / 2)); x.ec--; const d = before - x.hp; if (d) { FX.push({ from: x.ecBy || x, to: x, dmg: d, dot: true }); out(`⚡ Electric Current: ${x.name} loses ${d} HP.`); } }
  else if (x.ec > 0) x.ec--;
}
function useSkill(x, y, out) {
  const sk = JOBS[x.job] && JOBS[x.job].skill;
  if (!sk) return {};
  if (Math.random() >= sk.chance) { out(`${x.name}'s ${sk.name} fails! The turn is lost.`); FX.push({ to: x, note: `${sk.name} failed`, color: '#ff9c86' }); return {}; }
  const max = BATTLE.stackMax;
  if (sk.id === 'secondwind') { const h = heal(x, x.maxHp * 0.25); FX.push({ to: x, heal: h }); out(`${x.name} uses Second Wind: +${h} HP.`); }
  else if (sk.id === 'rejuvenation') { const h = heal(x, x.maxHp); FX.push({ to: x, heal: h, sk: 'mend' }); out(`${x.name} uses Rejuvenation: +${h} HP.`); }
  else if (sk.id === 'powercharge') { x.charge = Math.min(max, (x.charge || 0) + 1); FX.push({ to: x, note: `ATK ×${stackMult(x.charge)}`, color: '#f8c840', buff: true }); out(`${x.name} uses Power Charge: next blow ATK ×${stackMult(x.charge)}.`); }
  else if (sk.id === 'featherfoot') { x.feather = Math.min(max, (x.feather || 0) + 1); FX.push({ to: x, note: `SPD ×${stackMult(x.feather)}`, color: '#2ce8f5', buff: true }); out(`${x.name} uses Feather Foot: SPD ×${stackMult(x.feather)}.`); }
  else if (sk.id === 'mindconc') { x.focus = Math.min(max, (x.focus || 0) + 1); FX.push({ to: x, note: `MAG ×${stackMult(x.focus)}`, color: '#b55088', buff: true }); out(`${x.name} uses Mind Concentration: next Magic ×${stackMult(x.focus)}.`); }
  else if (sk.id === 'electric') { y.ec = BATTLE.ecTurns; y.ecBy = x; FX.push({ to: y, note: '⚡ Electric Current', color: '#fee761', buff: true }); out(`${x.name}'s Electric Current crackles through ${y.name} for ${BATTLE.ecTurns} turns!`); }
  else if (sk.id === 'slipaway') { out(`${x.name} slips away!`); return { end: 'escaped', who: x, slip: true }; }
  return {};
}
// one exchange: x attacks with xa (attack | strike | magic[:spell] | skill | escape), y defends with ya (defend | counter | magicdef | giveup)
function exchange(x, xa, y, ya, out) {
  FX = [];
  if (ya === 'giveup') { out(`<b>${y.name} gives up!</b>`); return { end: 'gaveup', loser: y }; }
  if (xa === 'escape') {
    if (Math.random() < escapeChance(x, y)) { out(`<b>${x.name} escapes!</b>`); return { end: 'escaped', who: x }; }
    out(`${x.name} tries to run, but ${y.name} blocks the way!`); FX.push({ to: x, note: 'Blocked!', color: '#c0cbdc' }); return {};
  }
  if (xa === 'skill') return useSkill(x, y, out);
  const kind = xa.startsWith('magic') ? 'magic' : xa === 'strike' ? 'strike' : 'attack';
  let dmg = 0, text = '';
  if (kind === 'magic') {
    const id = xa.split(':')[1] || null, int = eff(x, 'int') * stackMult(x.focus), def = eff(y, 'def');
    x.focus = 0;
    if (id === 'mirrorchime') { x.mirror = true; FX.push({ to: x, note: 'Mirror Chime', color: '#2ce8f5', buff: true }); out(`${x.name} casts Mirror Chime: the next blow rings back.`); return {}; }
    if (id === 'bellspark') { dmg = PROVISIONAL.damage(int + 1, Math.floor(def / 2)) * 1.5; text = `${x.name} casts Bellspark`; }
    else if (id === 'emberpetal') { dmg = PROVISIONAL.damage(int + 2, def) * 1.8; text = `${x.name} casts Emberpetal`; }
    else if (id === 'rimebloom') { dmg = PROVISIONAL.damage(int + 1, def) * 1.1; y.slow = (y.slow || 0) + 2; text = `${x.name} casts Rimebloom (SPD −2)`; }
    else if (x.kind === 'cadenza' || x.kind === 'emperor') {
      const mask = Math.random() < 0.5, t = mask ? 6 : 10;
      if (!SIM && y.toll != null) changeToll(y, -t);
      if (!SIM) Bell.dissonance();
      dmg = PROVISIONAL.damage(int, def) * 0.6; text = mask ? `${x.name}'s smiling mask whispers a sweet offer (Toll −${t})` : `${x.name}'s weeping mask tells a cold truth (Toll −${t})`;
    } else { dmg = PROVISIONAL.damage(int, def) * BATTLE.monsterMagicMult; text = `${x.name} casts a spell`; }
    dmg *= rand(0.9, 1.1);
  } else {
    dmg = PROVISIONAL.damage(eff(x, 'atk') * stackMult(x.charge), eff(y, 'def') - (y.shred || 0)) * rand(0.9, 1.1);
    x.charge = 0; x.feather = 0; // a Power Charge is spent on the blow; Feather Foot ends when you attack
    if (kind === 'strike') { dmg *= BATTLE.strikeMult; text = `${x.name} uses Strike`; }
    else { text = `${x.name} attacks`; if (x.crit) { dmg *= CRIT_MULT; text = `<b>Critical Strike!</b> ${text}`; } }
    if (Math.random() < clamp((eff(y, 'spd') * stackMult(y.feather) - eff(x, 'spd')) * BATTLE.dodgePerSpd, 0, BATTLE.dodgeMax)) {
      out(`${y.name} dodges ${kind === 'strike' ? 'the Strike' : 'the attack'}!`); FX.push({ to: y, note: 'Miss!', color: '#c0cbdc' }); return {};
    }
    if (kind === 'strike' && ya === 'counter') {
      const back = Math.round(dmg * BATTLE.counterBack);
      x.hp = Math.max(0, x.hp - back);
      FX.push({ from: y, to: x, dmg: back, counter: true });
      out(`${y.name} counters the Strike! ${x.name} takes ${back}.`);
      return {};
    }
  }
  const m = BATTLE.vs[kind][ya] ?? 1;
  dmg = Math.round(dmg * m);
  if (y.mirror) { y.mirror = false; x.hp = Math.max(0, x.hp - dmg); FX.push({ from: y, to: x, dmg, counter: true, mirror: true }); out(`${y.name}'s Mirror Chime rings! ${x.name} takes their own ${dmg}.`); return {}; }
  y.hp = Math.max(0, y.hp - dmg);
  FX.push({ from: x, to: y, dmg, defended: m < 1, crit: kind === 'attack' && !!x.crit, act: kind });
  out(`${text}: ${dmg} damage${m < 1 ? (ya === 'magicdef' ? ' (magic defense)' : ' (defended)') : ''}.`);
  return {};
}
const wpick = (w) => { let r = Math.random() * Object.values(w).reduce((a, b) => a + b, 0); for (const [k, v] of Object.entries(w)) { if ((r -= v) < 0) return k; } return Object.keys(w)[0]; };
// how the computer attacks: AI players use their class skill and spells; monsters can cast a basic spell
function aiOffense(e, t) {
  const sp = battleSpells(e).filter((id) => id !== 'mirrorchime');
  if (e.job && JOBS[e.job]) {
    const want = { wanderer: e.hp < e.maxHp * 0.5, conjurer: e.hp < e.maxHp * 0.45, gladiator: (e.charge || 0) < 2 && Math.random() < 0.35, duelist: !e.feather && Math.random() < 0.2,
      caster: sp.length > 0 && !e.focus && Math.random() < 0.4, tinker: !(t.ec > 0) && Math.random() < 0.4, bowman: false }[e.job];
    if (want) return 'skill';
    if (sp.length && Math.random() < 0.3) return `magic:${pick(sp)}`;
    return wpick({ attack: BATTLE.aiOffense.attack, strike: BATTLE.aiOffense.strike });
  }
  return wpick(BATTLE.aiOffense);
}
const aiDefense = () => wpick(BATTLE.aiDefense);
// the computer playing a whole fight (an AI player's battle)
function aiBattle(p, foe, onRound, allies) {
  let att = firstAttacker(p, foe), n = 0;
  while (p.hp > 0 && foe.hp > 0 && n < 40) {
    n++;
    const def = att === p ? foe : p;
    startTurn(att, () => {});
    const r = exchange(att, aiOffense(att, def), def, aiDefense(def, att), () => {});
    if (att === p && allies.length) allyRound(allies, foe, () => {});
    if (r.end === 'gaveup') return r.loser === p ? 'lose' : 'win';
    if (r.end === 'escaped') return 'win';
    if (onRound && onRound(Math.ceil(n / 2))) break;
    att = def;
  }
  return p.hp > 0 && (foe.hp <= 0 || (onRound && onRound(-1))) ? 'win' : 'lose';
}
'''
# the old intent-tell block is replaced by tells about the foe's attack
i, j = cut('// ---------------------------------------------------------------- foe intent tells', 'const intentHtml = ')
s = s[:i] + engine + r'''// ---------------------------------------------------------------- foe intent tells: when the foe attacks, it shows what it is about to do
const INTENT_TELL = { monster: 0.7, other: 0.6 }; // posture B starting values: how often the shown stance is the real move
const INTENT_TEXT = {
  attack: { icon: '⚔️', en: (n) => `${n} readies an attack.`, th: (n) => `${n} ตั้งท่าจะโจมตี` },
  strike: { icon: '💥', en: (n) => `${n} winds up a heavy Strike!`, th: (n) => `${n} เงื้อจะฟาดอย่างแรง!` },
  magic: { icon: '✦', en: (n) => `${n} gathers magic…`, th: (n) => `${n} กำลังรวบรวมเวท…` },
  skill: { icon: '✨', en: (n) => `${n} focuses its power.`, th: (n) => `${n} รวบรวมพลัง` },
};
const intentKey = (a) => (a.startsWith('magic') ? 'magic' : a);
function foePlan(foe, p) {
  const real = aiOffense(foe, p), k = intentKey(real);
  const blur = (tollState(p) || { blur: 0 }).blur;
  const honest = Math.random() < (foe.kind === 'monster' ? INTENT_TELL.monster : INTENT_TELL.other) - blur;
  return { real, shown: honest ? k : pick(['attack', 'strike', 'magic'].filter((a) => a !== k)) };
}
''' + s[j:]
rep(".bcap .intent-skill { border-color: #b55088; }", ".bcap .intent-skill { border-color: #b55088; } .bcap .intent-strike { border-color: #f77622; } .bcap .intent-magic { border-color: #b55088; }")

# the odds shown in battle: simulated with the real rules (you Attack when attacking and Defend when defending)
i, j = cut('function fightOdds(p, foe, allies = []) {', '// ---- boss fights as a party')
s = s[:i] + r'''function fightOdds(p, foe) {
  const strip = (o) => JSON.parse(JSON.stringify(o, (k, v) => (k === 'ecBy' || k === 'remote' || k === 'party' ? undefined : v)));
  const N = 120; let wins = 0;
  SIM = true;
  try {
    for (let n = 0; n < N; n++) {
      const a = { ...strip(p), human: false }, b = { ...strip(foe), human: false };
      let att = firstAttacker(a, b), k = 0;
      while (a.hp > 0 && b.hp > 0 && k < 40) {
        k++; const def = att === a ? b : a;
        startTurn(att, () => {});
        a.crit = att === a && Math.random() < 0.3;
        exchange(att, att === a ? 'attack' : aiOffense(b, a), def, def === a ? 'defend' : aiDefense(b, a), () => {});
        a.crit = false; att = def;
      }
      if (b.hp <= 0 && a.hp > 0) wins++;
    }
  } finally { SIM = false; FX = []; }
  const hit = Math.round(PROVISIONAL.damage(eff(p, 'atk') * stackMult(p.charge), eff(foe, 'def'))), foeHit = Math.round(PROVISIONAL.damage(eff(foe, 'atk'), eff(p, 'def')));
  return { win: Math.round((wins / N) * 100), hit, crit: Math.round(hit * CRIT_MULT), strike: Math.round(hit * BATTLE.strikeMult), foeHit };
}
''' + s[j:]

# party helpers: during your attack, each helper attacks too (their own pick, or the computer's)
i, j = cut('async function partyRound(allies, foe, out, last) {', '// (older auto-help')
s = s[:i] + r'''async function partyRound(allies, foe, out, last) {
  const alive = allies.filter((a) => a.hp > 0);
  const picks = await Promise.all(alive.map((a) => Promise.race([duelAct(a, foe, { boss: true, last, phase: 'offense' }), sleep(30000).then(() => null)]).catch(() => null)));
  const fxs = [];
  alive.forEach((a, k) => {
    if (foe.hp <= 0 || a.hp <= 0) return;
    const act = (picks[k] && picks[k].act) || aiOffense(a, foe);
    a.crit = false;
    startTurn(a, (t) => out(`🤝 ${t}`)); for (const f of FX) fxs.push({ ...f, ally: true, hitsAlly: f.to === a });
    exchange(a, act, foe, aiDefense(foe, a), (t) => out(`🤝 ${t}`));
    for (const f of FX) fxs.push({ ...f, ally: true, hitsAlly: f.to === a });
    if (a.hp <= 0) out(`<b>${esc(a.name)} is knocked out of the fight!</b>`);
  });
  return fxs;
}
''' + s[j:]

# duels with another real player: they pick attack or defence moves for the current phase
i, j = cut('function duelOptions(v) {', '// runs on the host: ask the player in `seat` for a move')
s = s[:i] + r'''function duelOptions(v) {
  const sk = v.job && JOBS[v.job] ? JOBS[v.job].skill : null;
  if (v.phase === 'defense') return [
    { label: '🛡️ Defend', sub: 'Halves an Attack. Strike and Magic still get 75% through.', value: 'defend', primary: true },
    { label: '↩️ Counter', sub: 'Turns a Strike back on the striker. No help against Attack or Magic.', value: 'counter' },
    { label: '✨ Magic Def', sub: 'Cuts Magic to 25%.', value: 'magicdef' },
  ];
  return [
    { label: '⚔️ Attack', sub: 'A normal hit.', value: 'attack', primary: true },
    { label: '💥 Strike', sub: `A heavy hit ×${BATTLE.strikeMult}. A Counter turns it back on you.`, value: 'strike' },
    ...(sk ? [{ label: `★ ${sk.name} · ${Math.round(sk.chance * 100)}%`, sub: `${sk.text} Instead of attacking; a failure loses the turn.`, value: 'skill' }] : []),
  ];
}
''' + s[j:]
rep("  if (!a || !['attack', 'defend', 'counter', 'skill', 'potion'].includes(a)) return null;\n  if (foe.cooldown > 0 && a !== 'skill') foe.cooldown--;\n  if (a === 'potion') { const k = foe.items.indexOf('potion'); if (k < 0) return null; foe.items.splice(k, 1); return { act: 'none', line: `${foe.name} drinks a Potion (+${heal(foe, foe.maxHp / 2)} HP).` }; }\n  return { act: a };",
    "  const ok = extra.phase === 'defense' ? ['defend', 'counter', 'magicdef'] : ['attack', 'strike', 'skill'];\n  if (!a || !ok.includes(a)) return null;\n  return { act: a };")
rep("  const v = { hp: foe.hp, maxHp: foe.maxHp, cooldown: foe.cooldown || 0, job: foe.job, potions: (foe.items || []).filter((i) => i === 'potion').length, vs: p.name, vsHp: p.hp, vsMax: p.maxHp, ...extra };",
    "  const v = { hp: foe.hp, maxHp: foe.maxHp, job: foe.job, vs: p.name, vsHp: p.hp, vsMax: p.maxHp, phase: 'offense', ...extra };")

# ---------------------------------------------------------------- 4. the battle screen
i, j = cut('async function battle(p, foe, { intro', '  if (remoteOf(p)) {')
s = s[:i] + r'''async function battle(p, foe, { intro = '', canFlee = null, onRound = null, allies = [] } = {}) {
  const fleeOK = canFlee ?? !onRound; // the palace raid (and anything else that counts rounds) can't be left
  for (const x of [p, foe, ...allies]) battleReset(x);
  if (!p.human) return aiBattle(p, foe, onRound, allies);
''' + s[j:]
rep("    let round = 0;\n    const tells = !(foe.kind === 'pvp' && foe.seat != null);\n    let plan = tells ? foePlan(foe, p) : null;\n    let ended = false, first = true;",
    "    let round = 0;\n    const duel = foe.kind === 'pvp' && foe.seat != null;\n    const tells = !duel;\n    let att = firstAttacker(p, foe), plan = null, magicMenu = false;\n    let ended = false, first = true;")
# draw(): the caption and the buttons follow the phase
i, j = cut("        <div class=\"bcap\"><p class=\"now\">", "      first = false;\n")
s = s[:i] + r'''        <div class="bcap"><p class="now">${news[0] || (att === p ? (LANG === 'th' ? 'ตาคุณโจมตี!' : 'Your turn to attack!') : (LANG === 'th' ? 'ศัตรูกำลังจะโจมตี เลือกวิธีป้องกัน' : 'Your foe attacks. Choose how to defend.'))}</p>${!ended && att === foe && plan ? intentHtml(plan, foe, p) : ''}${news[1] ? `<p class="prev">${news[1]}</p>` : ''}${od ? `<p class="odds"><span class="oddwin ${od.win >= 65 ? 'good' : od.win >= 35 ? 'mid' : 'bad'}">Chance to win: <b>${od.win}%</b></span><span>Your hit ≈${od.hit}</span><span>Their hit ≈${od.foeHit}</span></p>` : ''}<p class="phase">${ended ? '' : att === p ? '⚔️ ' + (LANG === 'th' ? 'ฝ่ายโจมตี' : 'ATTACKING') : '🛡️ ' + (LANG === 'th' ? 'ฝ่ายป้องกัน' : 'DEFENDING')}</p></div>
        <div class="acts${ended ? ' over' : ''}">
          ${ended ? '' : att === p ? (magicMenu ? `${battleSpells(p).map((id) => `<button type="button" data-a="magic:${id}" style="border-color:#b55088">${icoHtml(id)}${SPELLS[id].name}<small>${p.spells.filter((x) => x === id).length} charge(s) · ${SPELLS[id].text}${p.focus ? ` · MAG ×${stackMult(p.focus)}` : ''}</small></button>`).join('')}<button type="button" data-a="back">← Back<small>Choose another command.</small></button>` : `
          <button type="button" data-a="attack">⚔️ Attack<small>≈${od ? od.hit : '?'} damage${p.charge ? ` (ATK ×${stackMult(p.charge)})` : ''}. Stop the bar in the box: Critical Strike ≈${od ? od.crit : '?'}${p.job === 'bowman' ? ' · Keen Eye: wider box' : ''}.</small></button>
          <button type="button" data-a="skill" class="subact">★ ${sk.name} · ${Math.round(sk.chance * 100)}%<small>${sk.text} Instead of attacking; a failure loses the turn.</small></button>
          <button type="button" data-a="strike">💥 Strike<small>A heavy hit ×${BATTLE.strikeMult} (≈${od ? od.strike : '?'}). A Counter turns it back on you.</small></button>
          <button type="button" data-a="magic" ${battleSpells(p).length ? '' : 'disabled'}>✦ Magic<small>${battleSpells(p).length ? `${battleSpells(p).length} spell(s)${p.focus ? ` · MAG ×${stackMult(p.focus)}` : ''}` : 'No battle spells. Buy them at a Magic Shop.'}</small></button>
          <button type="button" data-a="escape" ${fleeOK ? '' : 'disabled'}>🏃 Escape<small>${fleeOK ? `${Math.round(escapeChance(p, foe) * 100)}% chance. Toll −${FLEE_TOLL} if you get away.` : 'No escape from this fight.'}</small></button>`) : `
          <button type="button" data-a="defend">🛡️ Defend<small>Halves an Attack. Strike and Magic still get 75% through.</small></button>
          <button type="button" data-a="counter">↩️ Counter<small>Turns a Strike back on the striker. No help against Attack or Magic.</small></button>
          <button type="button" data-a="magicdef">✨ Magic Def<small>Cuts Magic to 25%.</small></button>
          <button type="button" data-a="giveup">🏳️ Give Up<small>Lose the fight now (counts as knocked out).</small></button>`}
          ${ended ? `<button type="button" data-a="close" class="primary bcontinue">Continue</button>` : ''}
        </div>`;
''' + s[j:]
rep("    const draw = () => {\n      const sk = JOBS[p.job].skill;", "    const draw = () => {\n      const sk = (JOBS[p.job] || JOBS.wanderer).skill;")
rep("      const od = ended ? null : fightOdds(p, foe, allies);", "      const od = ended ? null : fightOdds(p, foe);")
# play(): skill notes and buffs
rep("      for (const f of fx) {\n        if (f.ally && f.heal != null) {",
    "      for (const f of fx) {\n        if (f.note) { const el = f.ally ? v.querySelector(`.pmate[data-name=\"${CSS.escape(esc(f.to.name))}\"]`) || side(p) : side(f.to); if (f.buff && !REDUCED) SFVFX.powerUp(el); charPlay(el, 'skill'); floatOver(el, f.note, f.color || '#c0cbdc'); await sleep(520); continue; }\n        if (f.ally && f.heal != null) {")
# act(): one exchange at a time
i, j = cut("    const act = async (a) => {\n      Bell.unlock();", "    layer.appendChild(v); draw();")
s = s[:i] + r'''    // the start of a turn (Auto-Recovery, Electric Current), then the foe decides its attack and shows a tell
    const beginPhase = async () => {
      startTurn(att, (t) => lines.push(t));
      const fx0 = FX.slice();
      if (fx0.length) { draw(); await play(fx0); }
      if (foe.hp <= 0) { draw(); return finish('win'); }
      if (p.hp <= 0) { draw(); return finish('lose'); }
      plan = att === foe && tells ? foePlan(foe, p) : null;
      magicMenu = false;
      draw();
      if (v.classList.contains('danger')) Bell.heartbeat();
    };
    const leave = async (slip) => {
      ended = true;
      if (!slip) changeToll(p, -FLEE_TOLL, 'ran from a battle');
      if (allies.length) partyView([], 'fled', [`${p.name} leads the party away.`]); else duelView([], 'fled', [`${p.name} runs from the fight.`]);
      lines.push(`<b>You get away</b> from the ${esc(foe.name)}.${slip ? '' : ` Toll −${FLEE_TOLL}.`}`);
      log(`<b>${esc(p.name)}</b> ${slip ? 'slips away from' : 'runs from'} the ${esc(foe.name)}.`);
      setTimeout(() => sendSpec('fled'), 0);
      if (!REDUCED) { SFVFX.blink(v.querySelector('#fa')); stamp('ESCAPED', 'lose'); await sleep(700); }
      draw();
      v.querySelector('[data-a="close"]').addEventListener('click', () => { v.remove(); document.body.classList.remove('inbattle'); SFVFX.clear(); Music.play('map'); res('fled'); });
    };
    const act = async (a) => {
      Bell.unlock();
      if (ended || busy) return;
      if (a === 'magic') { magicMenu = true; draw(); return; }
      if (a === 'back') { magicMenu = false; draw(); return; }
      if (a === 'escape' && !fleeOK) return;
      if (a === 'skill' && JOBS[p.job]?.skill.id === 'slipaway' && !fleeOK) { lines.push('There is no slipping away from this fight.'); draw(); return; }
      let x, xa, y, ya;
      busy = true;
      if (att === p) {
        x = p; y = foe; xa = a;
        if (a === 'attack') { const hit = await timingBar(v.querySelector('.acts'), foe, p); p.crit = hit === 'crit'; if (p.crit && isMe(p)) accQuiet('result', { kind: 'crit' }); }
        if (a.startsWith('magic:')) { const id = a.slice(6); p.spells.splice(p.spells.indexOf(id), 1); Bell.release(); }
        if (duel) {
          v.querySelectorAll('[data-a]').forEach((b) => (b.disabled = true));
          const acts = v.querySelector('.acts'); if (acts) acts.insertAdjacentHTML('afterbegin', `<p class="hint duelwait" style="grid-column:1/-1">Waiting for ${esc(foe.name)} to defend…</p>`);
          const d = await duelAct(foe, p, { phase: 'defense' }); v.querySelector('.duelwait')?.remove();
          ya = (d && d.act) || aiDefense(foe, p);
        } else ya = aiDefense(foe, p);
      } else {
        x = foe; y = p; ya = a;
        if (duel) {
          v.querySelectorAll('[data-a]').forEach((b) => (b.disabled = true));
          const acts = v.querySelector('.acts'); if (acts) acts.insertAdjacentHTML('afterbegin', `<p class="hint duelwait" style="grid-column:1/-1">Waiting for ${esc(foe.name)} to attack…</p>`);
          const d = await duelAct(foe, p, { phase: 'offense' }); v.querySelector('.duelwait')?.remove();
          xa = (d && d.act) || aiOffense(foe, p);
        } else {
          xa = plan ? plan.real : aiOffense(foe, p);
          if (plan && plan.shown !== intentKey(xa)) lines.push(LANG === 'th' ? `<b>หลอกล่อ!</b> ${esc(foe.name)} แค่แกล้งทำ` : `<b>A feint!</b> The ${esc(foe.name)} was bluffing.`);
        }
      }
      round++;
      const r = exchange(x, xa, y, ya, (t) => lines.push(t));
      p.crit = false;
      const leadFx = FX.slice();
      let partyFx = [];
      if (att === p && !r.end && allies.some((q) => q.hp > 0) && foe.hp > 0 && p.hp > 0) {
        v.querySelectorAll('[data-a]').forEach((b) => (b.disabled = true));
        const acts = v.querySelector('.acts'); if (acts) acts.insertAdjacentHTML('afterbegin', `<p class="hint duelwait" style="grid-column:1/-1">Waiting for ${allies.filter((q) => q.hp > 0).map((q) => esc(q.name)).join(', ')} to choose…</p>`);
        partyFx = await partyRound(allies, foe, (t) => lines.push(t), lines.slice(-3).join(' '));
        v.querySelector('.duelwait')?.remove();
      }
      const fx = leadFx.concat(partyFx);
      { const nl = lines.slice(lineMark); lineMark = lines.length; duelView(fx, null, nl); }
      v.querySelectorAll('[data-a]').forEach((b) => (b.disabled = true));
      await play(fx);
      busy = false;
      sendSpec();
      if (r.end === 'gaveup') { draw(); return finish(r.loser === p ? 'lose' : 'win'); }
      if (r.end === 'escaped') { if (r.who === p) return leave(!!r.slip); draw(); return finish('win'); }
      if (onRound && onRound(Math.ceil(round / 2))) { draw(); return finish('win'); }
      if (foe.hp <= 0) { draw(); return finish('win'); }
      if (p.hp <= 0) { draw(); return finish('lose'); }
      att = att === p ? foe : p;
      await beginPhase();
    };
''' + s[j:]
rep("    layer.appendChild(v); draw(); SFVFX.clipTo(", "    layer.appendChild(v); beginPhase(); SFVFX.clipTo(")
s = s.replace(".battleveil .acts .bcontinue {", ".battleveil .acts .subact { border-style: dashed !important; } .bcap .phase { margin: 4px 0 0; font: 400 11px \"Press Start 2P\", monospace; color: #f8c840; letter-spacing: .1em; }\n.battleveil .acts .bcontinue {", 1)

# the battle tip
s = re.sub(r"  battle: \['Battle', '.*?'\],\n", "  battle: ['Battle', 'Battles take turns: one side <b>attacks</b>, the other <b>defends</b>, then you swap.<br>Attacking: <b>Attack</b> (stop the bar in the box for a <b>Critical Strike</b>), <b>Strike</b> (a heavy hit that a Counter turns back), <b>Magic</b> (your battle spells) or <b>Escape</b>. Your class <b>skill</b> sits under Attack; it can fail, and then the turn is lost.<br>Defending: <b>read your foe</b> first. <b>Defend</b> halves an Attack, <b>Counter</b> turns a Strike back, <b>Magic Def</b> stops magic, <b>Give Up</b> ends the fight as a loss. Potions and field spells are for the map.'],\n", s, count=1, flags=re.S)
s = re.sub(r"  battle: \['การต่อสู้', '.*?'\],\n", "  battle: ['การต่อสู้', 'ผลัดกันเป็นฝ่าย<b>โจมตี</b>และ<b>ป้องกัน</b><br>ฝ่ายโจมตี: <b>โจมตี</b> (หยุดแถบในกรอบเพื่อ <b>Critical Strike</b>) <b>Strike</b> (ตีหนัก แต่โดน Counter ได้) <b>เวท</b> หรือ <b>หนี</b> สกิลคลาสอยู่ใต้ปุ่มโจมตี ถ้าล้มเหลวจะเสียเทิร์น<br>ฝ่ายป้องกัน: <b>อ่านท่าทีศัตรู</b>ก่อน <b>ป้องกัน</b> ลดการโจมตีครึ่งหนึ่ง <b>สวนกลับ</b> สะท้อน Strike <b>กันเวท</b> ลดเวท <b>ยอมแพ้</b> จบการต่อสู้แบบแพ้ ยาและเวทสนามใช้บนแผนที่'],\n", s, count=1, flags=re.S)

open(f, 'w', encoding='utf8', newline='').write(s)
print('patch 2026-11-09 part 1 applied')
