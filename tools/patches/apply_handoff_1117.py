# Project Handoff, Detailed Edition (Season 0, Nov 2026): Miracleborn_Project_Handoff_Detailed.pdf
#   - Classes: Dreamer + 13 combat classes with the handoff's Battle Skills and Passives. Alpha: the first seven are
#     playable (PLAYABLE_JOBS); the other six show as "later patch". Renames: Dream Wanderer -> Dreamer,
#     Caster -> Wizard, Conjurer -> Cleric (older saves are migrated by migrateJobs).
#   - Class change at Job Lv 10 is free but needs a short trial: win one battle.
#   - Encounter table on Wilds (battle) spaces: Monster 45 / Event-NPC 35 / Trap 15 / Nothing 5.
#     Event spaces use the Event/NPC sub-table (Positive 40 / Neutral 30 / NPC 20 / Negative 10).
#     Trap spaces use the handoff's eight traps; each region has a trap it is known for.
#   - Monster roles (Bruiser, Tank, Mage, Skirmisher, Balanced).
#   - Towns: owners get 5% off in every shop; other players can challenge an owner for the town; a captured town is
#     protected for 3-5 rounds.
# Run from the project folder: python tools/patches/apply_handoff_1117.py
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'HANDOFF_1117' in s:
    raise SystemExit('already applied')


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)


def cut(start, end):
    i = s.index(start)
    j = s.index(end, i)
    return i, j


# ---------------------------------------------------------------- 1. classes
i, j = cut('// ---------------------------------------------------------------- jobs (first-job lines', '// map-turn limits for items')
s = s[:i] + r'''// ---------------------------------------------------------------- classes
// HANDOFF_1117 · Project Handoff, Detailed Edition (Season 0). Dreamer is the starting class; at Job Lv 10 a Dreamer takes a
// short class trial (free) and becomes one of 13 classes. Skills roll their success chance; a failure loses the turn.
// Skills never cost Toll. Bag sizes and level-up stats of the six new classes are starting values.
const JOBS = {
  dreamer: { name: 'Dreamer', th: 'นักฝัน', color: '#d9d2ec', weapon: 'Bare hands', text: 'The starting class. Fights bare-handed.', bag: 15, lvUp: ['hp', 'rand'],
    skill: { id: 'secondwind', name: 'Second Wind', chance: 0.8, text: 'Heal 25% of max HP.' },
    passive: { id: 'hope', name: 'Hope', text: 'Once per battle, when HP falls below 30%: ATK, DEF, INT and SPD +10% until the end of your next turn.' } },
  brawler: { name: 'Brawler', color: '#e8a25a', weapon: 'Fists', text: 'Close-quarters fighter.', bag: 20, lvUp: ['atk', 'spd'],
    skill: { id: 'slipaway', name: 'Slip Away', chance: 0.8, text: 'Escape from the fight, with no Toll cost. You are Surrendered (no one can challenge you) until your next turn.' },
    passive: { id: 'counterinstinct', name: 'Counter Instinct', text: 'After a successful Counter, SPD +20% until the end of your next turn.' } },
  gladiator: { name: 'Gladiator', color: '#e0806a', text: 'Physical front line.', bag: 20, lvUp: ['atk', 'rand'],
    skill: { id: 'powercharge', name: 'Power Charge', chance: 0.8, text: 'ATK ×1.5 until you attack or the fight ends. Stacks.' },
    passive: { id: 'battleready', name: 'Battle Ready', text: 'On the map, use 1 item and 1 field spell in the same turn.' } },
  duelist: { name: 'Duelist', color: '#e7c35a', text: 'Fast fighter.', bag: 20, lvUp: ['spd', 'rand'],
    skill: { id: 'featherfoot', name: 'Feather Foot', chance: 0.8, text: 'SPD ×1.5 (harder to hit) until you attack or the fight ends. Stacks.' },
    passive: { id: 'precisestrike', name: 'Precise Strike', text: 'Critical hits deal +25% more damage.' } },
  artist: { name: 'Artist', color: '#f59ad8', text: 'Performer and support.', bag: 20, lvUp: ['int', 'spd'],
    skill: { id: 'encore', name: 'Encore', chance: 0.8, text: 'ATK and SPD +25% for 2 turns. Below half HP it heals 15% of max HP instead.' },
    passive: { id: 'inspiration', name: 'Inspiration', text: 'Once per battle, when HP falls below 50%: ATK, DEF, INT and SPD +10% for 2 turns.' } },
  bowman: { name: 'Bowman', color: '#8fd48a', text: 'Ranged fighter.', bag: 20, lvUp: ['atk', 'spd'],
    skill: { id: 'arrowshower', name: 'Arrow Shower', chance: 0.5, text: 'The foe loses half its current HP at the start of its next 3 turns. Can\'t be cured.' },
    passive: { id: 'keeneye', name: 'Keen Eye', text: 'The Critical box is 1.5× wider.' } },
  cleric: { name: 'Cleric', color: '#f6e7a8', weapon: 'One-handed magic staff', text: 'Healer.', bag: 20, lvUp: ['atk', 'spd'],
    skill: { id: 'rejuvenation', name: 'Rejuvenation', chance: 0.75, text: 'Heal all HP.' },
    passive: { id: 'autorecovery', name: 'Auto-Recovery', text: 'Recover 2 × Base Lv HP at the start of every turn, before damage over time.' } },
  wizard: { name: 'Wizard', color: '#8fb6ff', text: 'Magic.', bag: 20, lvUp: ['int', 'spd'],
    skill: { id: 'mindconc', name: 'Mind Concentration', chance: 0.9, text: 'MAG ×1.5 on your next attack spell. Stacks.' },
    passive: { id: 'multicast', name: 'Multi-cast', text: 'On the map, cast 2 field spells in one turn.' } },
  warrior: { name: 'Warrior', color: '#d9574a', text: 'Reckless front line.', bag: 20, lvUp: ['atk', 'hp'],
    skill: { id: 'bloodfrenzy', name: 'Blood Frenzy', chance: 0.8, text: 'Spend 20% of max HP: ATK +50% for the rest of the fight. Repeatable.' },
    passive: { id: 'rage', name: 'Rage', text: 'Below 20% HP, ATK, DEF, INT and SPD are ×1.5.' } },
  warlock: { name: 'Warlock', color: '#9d6ad8', text: 'Dark magic.', bag: 20, lvUp: ['int', 'hp'],
    skill: { id: 'darkbargain', name: 'Dark Bargain', chance: 0.75, text: 'A dark spell at INT ×1.5 that also restores 10% of max HP.' },
    passive: { id: 'soulpact', name: 'Soul Pact', text: '15% of your spells echo with a weaker second hit.' } },
  sorcerer: { name: 'Sorcerer', color: '#5fd0d8', text: 'Elemental magic.', bag: 20, lvUp: ['int', 'rand'],
    skill: { id: 'elementalsurge', name: 'Elemental Surge', chance: 0.8, text: 'An elemental blast at MAG ×1.75.' },
    passive: { id: 'wildmagic', name: 'Wild Magic', text: '25% of your successful spells also heal 8% of max HP.' } },
  guardian: { name: 'Guardian', color: '#b9c4d6', text: 'Protector.', bag: 20, lvUp: ['def', 'hp'],
    skill: { id: 'adamant', name: 'Adamant', chance: 0.75, text: 'Block Attacks, Strikes and Counters for 2–3 turns. Magic still gets through.' },
    passive: { id: 'guardianaura', name: 'Guardian Aura', text: 'Once per battle, when HP falls below 50%: damage taken −20% for 2 turns.' } },
  druid: { name: 'Druid', color: '#7fc46a', text: 'Nature magic.', bag: 20, lvUp: ['int', 'spd'],
    skill: { id: 'verdantgrowth', name: 'Verdant Growth', chance: 0.75, text: 'Heal 10% of max HP a turn for 3 turns. Above 70% HP it slows the foe instead (SPD −30% for 2 turns).' },
    passive: { id: 'naturesbond', name: 'Nature\'s Bond', text: 'After gathering or chewing a herb sprig, INT or SPD +10% for 2 turns.' } },
  tinker: { name: 'Tinker', color: '#c6a07a', weapon: 'Hammer', text: 'Devices.', bag: 25, lvUp: ['atk', 'int'],
    skill: { id: 'electric', name: 'Electric Current', chance: 0.8, text: 'A shock that deals damage, then lowers the foe\'s DEF or stuns it (it loses its next turn).' },
    passive: { id: 'tinkerer', name: 'Tinkerer', text: 'On the map, use 2 items in one turn.' } },
};
// Alpha / Beta / 1.0: the first seven classes are playable; the other six arrive in later patches
const PLAYABLE_JOBS = ['brawler', 'gladiator', 'duelist', 'artist', 'bowman', 'cleric', 'wizard'];
const LATER_JOBS = Object.keys(JOBS).filter((j) => j !== 'dreamer' && !PLAYABLE_JOBS.includes(j));
// Job Advancement (Patch 2.0, with the Clan system): three paths per class. Listed for reference; not playable yet.
const JOB_PATHS = {
  brawler: ['Nak Muay', 'Claw Dancer', 'Ironleg'], gladiator: ['Champion', 'Knight', 'Lancer'], duelist: ['Fencer', 'Trickster', 'Rogue'],
  artist: ['Performer', 'Bard', 'Chromancer'], bowman: ['Hunter', 'Sharpshooter', 'Sniper'], cleric: ['Priest', 'Oracle', 'Crusader'],
  wizard: ['Elementalist', 'Spellblade', 'Astrologian'], warrior: ['Berserker', 'Reaper', 'Warlord'], warlock: ['Necromancer', 'Afflictor', 'Soulsword'],
  sorcerer: ['Summoner', 'Mentalist', 'Maleficar'], guardian: ['Warden', 'Bulwark', 'Judicator'], druid: ['Shapeshifter', 'Grovekeeper', 'Mycelium'],
  tinker: ['Mechanic', 'Chemist', 'Gadgeteer'],
};
// saves from before the handoff used older class ids
const JOB_RENAMED = { wanderer: 'dreamer', caster: 'wizard', conjurer: 'cleric' };
function migrateJobs(st) {
  for (const p of (st && st.players) || []) { if (JOB_RENAMED[p.job]) p.job = JOB_RENAMED[p.job]; if (!JOBS[p.job]) p.job = 'dreamer'; }
  return st;
}
const invCap = (p) => (p && JOBS[p.job] && JOBS[p.job].bag) || 15;
''' + s[j:]

rep("// map-turn limits for items and field spells (Gladiator / Caster / Tinker passives)", "// map-turn limits for items and field spells (Gladiator / Wizard / Tinker passives)")
rep("const USE_LIMITS = { gladiator: { item: 1, spell: 1, total: 2 }, caster: { item: 1, spell: 2, total: 2 },", "const USE_LIMITS = { gladiator: { item: 1, spell: 1, total: 2 }, wizard: { item: 1, spell: 2, total: 2 },")
rep("lv: 1, exp: 0, jobLv: 1, jobExp: 0, job: 'wanderer', points: 0,", "lv: 1, exp: 0, jobLv: 1, jobExp: 0, job: 'dreamer', points: 0,")
rep("const FIRST_JOBS = ['gladiator', 'duelist', 'bowman', 'caster', 'conjurer', 'tinker'];\n", "")
rep("{ id: 3, name: 'Caster' }, { id: 4, name: 'Conjurer' },", "{ id: 3, name: 'Wizard' }, { id: 4, name: 'Cleric' },")
rep("jobChangeAt: 10, // Dream Wanderer -> first job at JOB level 10", "jobChangeAt: 10, // Dreamer -> a class at JOB level 10 (free, after a short trial)")
rep("'Dream Wanderer': 'นักผจญฝัน',", "'Dream Wanderer': 'นักผจญฝัน', 'Dreamer': 'นักฝัน',")
rep("|| 'Dream Wanderer', lv: p.lv,", "|| 'Dreamer', lv: p.lv,")

# save migration
rep("function load() { try { const d = JSON.parse(localStorage.getItem(KEY) || 'null'); return d && d.v === 3 ? d : null; } catch { return null; } }",
    "function load() { try { const d = JSON.parse(localStorage.getItem(KEY) || 'null'); return d && d.v === 3 ? migrateJobs(d) : null; } catch { return null; } }")
rep("  S = saved; ME = 0; MP.started = true;", "  S = migrateJobs(saved); ME = 0; MP.started = true;")

# ---------------------------------------------------------------- 2. effective stats: battle multipliers, Rage, Nature's Bond, frozen
rep("""  if (p.job === 'duelist' && p.maxHp && p.hp > 0 && p.hp < p.maxHp * 0.2) v = Math.floor(v * 1.5); // Frenzy
  if (stat === 'atk') { const ts = tollState(p); if (ts) v += ts.atk; } // sanity states: a fraying mind hits harder
  return Math.max(0, v - (stat === 'spd' ? p.slow || 0 : 0));
}""", """  if (p.job === 'warrior' && p.maxHp && p.hp > 0 && p.hp < p.maxHp * 0.2) v = Math.floor(v * 1.5); // Warrior's Rage
  if (stat === 'atk') { const ts = tollState(p); if (ts) v += ts.atk; } // sanity states: a fraying mind hits harder
  v *= statMult(p, stat);
  return Math.max(0, v - (stat === 'spd' ? p.slow || 0 : 0));
}
// timed multipliers from class skills, passives and statuses. The battle ones live on the fighter and are cleared by
// battleReset when a fight starts and ends; Nature's Bond and Frozen are map effects that count down each turn.
function statMult(p, stat) {
  if (stat === 'hp') return 1;
  let m = 1;
  if (p.liftT > 0) m *= 1.1; // Dreamer's Hope, Artist's Inspiration
  if (p.encoreT > 0 && (stat === 'atk' || stat === 'spd')) m *= 1.25; // Artist's Encore
  if (p.frenzy && stat === 'atk') m *= 1 + 0.5 * p.frenzy; // Warrior's Blood Frenzy
  if (p.instinctT > 0 && stat === 'spd') m *= 1.2; // Brawler's Counter Instinct
  if (p.sapT > 0 && stat === 'spd') m *= 0.7; // Druid's Verdant Growth (slow)
  if (p.weakT > 0 && stat === 'def') m *= 0.7; // Tinker's Electric Current (DEF down)
  if (p.bond && p.bond.turns > 0 && p.bond.stat === stat) m *= 1.1; // Druid's Nature's Bond
  if (stat === 'spd' && p.status && p.status.frozen > 0) m *= 0.5; // Freezing Trap
  return m;
}""")
rep("<b>${eff(p, s)}</b></div>`).join('')}", "<b>${Math.round(eff(p, s) * 10) / 10}</b></div>`).join('')}")

# ---------------------------------------------------------------- 3. levels and the class change
rep("  if (p.job === 'wanderer' && p.jobLv >= CONFIRMED.jobChangeAt) return;\n  p.jobExp += job;", "  if (p.job === 'dreamer' && p.jobLv >= CONFIRMED.jobChangeAt) return;\n  p.jobExp += job;")
rep("&& !(p.job === 'wanderer' && p.jobLv >= CONFIRMED.jobChangeAt)) {", "&& !(p.job === 'dreamer' && p.jobLv >= CONFIRMED.jobChangeAt)) {")
rep("  if (p.job === 'wanderer' && p.jobLv >= CONFIRMED.jobChangeAt) p.jobExp = 0;", "  if (p.job === 'dreamer' && p.jobLv >= CONFIRMED.jobChangeAt) p.jobExp = 0;")
rep("""  const order = { gladiator: ['atk', 'hp', 'def'], duelist: ['spd', 'atk', 'atk'], bowman: ['atk', 'spd', 'hp'], caster: ['int', 'int', 'hp'], conjurer: ['int', 'def', 'hp'], tinker: ['atk', 'def', 'hp'], wanderer: ['hp', 'atk', 'def'] }[p.job];""",
    """  const order = { brawler: ['atk', 'spd', 'hp'], gladiator: ['atk', 'hp', 'def'], duelist: ['spd', 'atk', 'atk'], artist: ['int', 'spd', 'hp'], bowman: ['atk', 'spd', 'hp'], cleric: ['int', 'def', 'hp'], wizard: ['int', 'int', 'hp'],
    warrior: ['atk', 'atk', 'hp'], warlock: ['int', 'int', 'hp'], sorcerer: ['int', 'spd', 'hp'], guardian: ['def', 'hp', 'hp'], druid: ['int', 'spd', 'hp'], tinker: ['atk', 'def', 'hp'] }[p.job] || ['hp', 'atk', 'def'];""")

i, j = cut('async function maybeJobChange(p) {', '// ---------------------------------------------------------------- monsters and bosses')
s = s[:i] + r'''// Job Lv 10: the Dreamer picks a class. The change is free but needs a short trial: win one more battle.
async function maybeJobChange(p) {
  if (p.job !== 'dreamer' || p.jobLv < CONFIRMED.jobChangeAt || p.classTrial) return;
  const job = !p.human ? pick(PLAYABLE_JOBS) : await ask({
    kicker: 'Job Lv 10 · class change', title: 'Choose your class', wide: true,
    body: `<p>Your Dreamer days are ending. The change is free, but first comes a short <b>class trial: win one battle</b>. Allocated points carry over.</p>`,
    choices: [
      ...PLAYABLE_JOBS.map((j) => ({ label: JOBS[j].name, sub: `Skill: ${JOBS[j].skill.name} (${Math.round(JOBS[j].skill.chance * 100)}%): ${JOBS[j].skill.text} · Passive: ${JOBS[j].passive.name}: ${JOBS[j].passive.text} · Bag ${JOBS[j].bag}`, value: j })),
      ...LATER_JOBS.map((j) => ({ label: `${JOBS[j].name} · later patch`, sub: `${JOBS[j].skill.name}: ${JOBS[j].skill.text}`, value: j, disabled: true })),
    ],
  });
  p.classTrial = job;
  log(`<b>${esc(p.name)}</b> begins the <b>${JOBS[job].name}</b> trial: win one battle.`, true);
}
function finishTrial(p) {
  const job = p.classTrial;
  if (!job || p.job !== 'dreamer') { p.classTrial = null; return; }
  p.classTrial = null; p.job = job; p.jobLv = 1; p.jobExp = 0;
  log(`<b>${esc(p.name)}</b> passes the trial and becomes a <b>${JOBS[job].name}</b>.`, true);
  if (isMe(p)) { levelUp(JOBS[job].name); Bell.win(); }
}

''' + s[j:]
rep("""async function afterVictory(p, foe) {
  stat(p).kills++;""", """async function afterVictory(p, foe) {
  if (p.classTrial) finishTrial(p); // the class trial is passed by winning a battle after choosing
  stat(p).kills++;""")

# ---------------------------------------------------------------- 4. monster roles
rep("function monsterFor(tier, region = 'heart', who = ACTOR) {", """// monster roles (handoff §6): which stat the monster leans on. Applied to the region's stats, then rounded.
const MONSTER_ROLES = {
  bruiser: { name: 'Bruiser', atk: 1.35, def: 0.85 },
  tank: { name: 'Tank', def: 1.5, hp: 1.3, spd: 0.6, atk: 0.85 },
  mage: { name: 'Mage', int: 2, def: 0.85, hp: 0.9 },
  skirmisher: { name: 'Skirmisher', spd: 1.8, hp: 0.85 },
  balanced: { name: 'Balanced' },
};
function withRole(m, role = pick(Object.keys(MONSTER_ROLES))) {
  const R = MONSTER_ROLES[role];
  for (const k of ['atk', 'def', 'int', 'spd']) if (R[k]) m[k] = Math.max(1, Math.round(m[k] * R[k]));
  if (R.hp) m.hp = m.maxHp = Math.round(m.hp * R.hp);
  m.role = role;
  return m;
}
function monsterFor(tier, region = 'heart', who = ACTOR) {""")
rep("kind: 'monster', ess: CONFIRMED.essence.monster, sanity: 0 };\n}", "kind: 'monster', ess: CONFIRMED.essence.monster, sanity: 0 });\n}")
i = s.index("  return { ...T, art: tier ? 7 :")
s = s[:i] + "  return withRole({ ...T, art: tier ? 7 :" + s[i + len("  return { ...T, art: tier ? 7 :"):]
rep("const kicker = foe.kind === 'monster' ? `Battle · ${REGIONS[foe.region || 'heart'].name}`", "const kicker = foe.kind === 'monster' ? `Battle · ${REGIONS[foe.region || 'heart'].name}${foe.role ? ` · ${MONSTER_ROLES[foe.role].name}` : ''}`")

# ---------------------------------------------------------------- 5. the battle engine: new skills and passives
rep("  monsterMagicMult: 1.2,\n  aiOffense: { attack: 0.55, strike: 0.3, magic: 0.15 },",
    "  monsterMagicMult: 1.2,\n  aiOffenseMage: { attack: 0.35, strike: 0.15, magic: 0.5 }, // Mage-role monsters cast more often\n  aiOffense: { attack: 0.55, strike: 0.3, magic: 0.15 },")
rep("function battleReset(x) { Object.assign(x, { cooldown: 0, shred: 0, slow: 0, crit: false, charge: 0, feather: 0, focus: 0, ec: 0, ecBy: null, mirror: false",
    "function battleReset(x) { Object.assign(x, { liftT: 0, hopeUsed: false, inspUsed: false, encoreT: 0, frenzy: 0, instinctT: 0, sapT: 0, weakT: 0, adamantT: 0, auraT: 0, auraUsed: false, regenT: 0, stun: 0, cooldown: 0, shred: 0, slow: 0, crit: false, charge: 0, feather: 0, focus: 0, ec: 0, ecBy: null, mirror: false")
rep("const CRIT_MULT = 1.8;\n", "const CRIT_MULT = 1.8;\nconst critMult = (x) => CRIT_MULT * (x && x.job === 'duelist' ? 1.25 : 1); // Duelist's Precise Strike\n")

i, j = cut('// the start of someone\'s turn: Auto-Recovery first, then damage over time [locked]', '// one exchange: x attacks with xa')
s = s[:i] + r'''// the start of someone's turn: timed effects count down, then Auto-Recovery and Verdant Growth, then damage over time [locked]
const TIMED = ['liftT', 'encoreT', 'instinctT', 'sapT', 'weakT', 'adamantT', 'auraT'];
function startTurn(x, out) {
  FX = [];
  for (const k of TIMED) if (x[k] > 0) x[k]--;
  if (x.job === 'cleric' && x.hp > 0 && x.hp < x.maxHp) { const h = heal(x, 2 * (x.lv || 1)); if (h) { FX.push({ to: x, heal: h }); out(`${x.name}'s Auto-Recovery: +${h} HP.`); } }
  if (x.regenT > 0) { x.regenT--; const h = x.hp > 0 ? heal(x, x.maxHp * 0.1) : 0; if (h) { FX.push({ to: x, heal: h }); out(`Verdant Growth: ${x.name} +${h} HP.`); } }
  if (x.ec > 0 && x.hp > BATTLE.ecFloor) { const before = x.hp; x.hp = Math.max(BATTLE.ecFloor, Math.ceil(x.hp / 2)); x.ec--; const d = before - x.hp; if (d) { FX.push({ from: x.ecBy || x, to: x, dmg: d, dot: true }); out(`🏹 Arrow Shower: ${x.name} loses ${d} HP.`); } }
  else if (x.ec > 0) x.ec--;
}
// passives that wake up when a fighter is hit: Hope (Dreamer), Inspiration (Artist), Guardian Aura (Guardian); once per battle each
function afterHit(y, out) {
  if (y.hp <= 0 || !y.maxHp) return;
  const below = (f) => y.hp < y.maxHp * f;
  if (y.job === 'dreamer' && !y.hopeUsed && below(0.3)) { y.hopeUsed = true; y.liftT = 2; FX.push({ to: y, note: 'Hope +10%', color: '#fee761', buff: true }); out(`${y.name}'s Hope flares: every stat +10% until the end of their next turn.`); }
  if (y.job === 'artist' && !y.inspUsed && below(0.5)) { y.inspUsed = true; y.liftT = 3; FX.push({ to: y, note: 'Inspiration +10%', color: '#f59ad8', buff: true }); out(`${y.name}'s Inspiration: every stat +10% for 2 turns.`); }
  if (y.job === 'guardian' && !y.auraUsed && below(0.5)) { y.auraUsed = true; y.auraT = 3; FX.push({ to: y, note: 'Guardian Aura', color: '#b9c4d6', buff: true }); out(`${y.name}'s Guardian Aura: damage taken −20% for 2 turns.`); }
}
// the blow lands: Adamant, the defender's stance, Guardian Aura and Mirror Chime. Returns the damage the defender took.
function land(x, y, ya, kind, dmg, text, out) {
  if (kind !== 'magic' && y.adamantT > 0) { out(`${y.name}'s Adamant blocks ${kind === 'strike' ? 'the Strike' : 'the blow'}!`); FX.push({ to: y, note: 'Blocked!', color: '#c0cbdc' }); return 0; }
  const m = BATTLE.vs[kind][ya] ?? 1, aura = y.auraT > 0;
  dmg = Math.round(dmg * m * (aura ? 0.8 : 1));
  if (y.mirror) { y.mirror = false; x.hp = Math.max(0, x.hp - dmg); FX.push({ from: y, to: x, dmg, counter: true, mirror: true }); out(`${y.name}'s Mirror Chime rings! ${x.name} takes their own ${dmg}.`); afterHit(x, out); return 0; }
  y.hp = Math.max(0, y.hp - dmg);
  FX.push({ from: x, to: y, dmg, defended: m < 1, crit: kind === 'attack' && !!x.crit, act: kind });
  out(`${text}: ${dmg} damage${m < 1 ? (ya === 'magicdef' ? ' (magic defense)' : ' (defended)') : ''}${aura ? ' (Guardian Aura)' : ''}.`);
  afterHit(y, out);
  return dmg;
}
// after a spell lands: Soul Pact (Warlock) and Wild Magic (Sorcerer)
function spellPassives(x, y, dmg, out) {
  if (dmg <= 0 || x.hp <= 0) return;
  if (x.job === 'warlock' && y.hp > 0 && Math.random() < 0.15) { const d = Math.max(1, Math.round(dmg * 0.4)); y.hp = Math.max(0, y.hp - d); FX.push({ from: x, to: y, dmg: d, act: 'magic' }); out(`${x.name}'s Soul Pact echoes: ${d} more damage.`); afterHit(y, out); }
  if (x.job === 'sorcerer' && Math.random() < 0.25) { const h = heal(x, x.maxHp * 0.08); if (h) { FX.push({ to: x, heal: h }); out(`Wild Magic sparks: ${x.name} +${h} HP.`); } }
}
function useSkill(x, y, ya, out) {
  const sk = JOBS[x.job] && JOBS[x.job].skill;
  if (!sk) return {};
  if (Math.random() >= sk.chance) { out(`${x.name}'s ${sk.name} fails! The turn is lost.`); FX.push({ to: x, note: `${sk.name} failed`, color: '#ff9c86' }); return {}; }
  const max = BATTLE.stackMax;
  const spell = (mult, text) => { const d = land(x, y, ya, 'magic', PROVISIONAL.damage(eff(x, 'int') * mult, eff(y, 'def')) * rand(0.9, 1.1), text, out); spellPassives(x, y, d, out); return d; };
  if (sk.id === 'secondwind') { const h = heal(x, x.maxHp * 0.25); FX.push({ to: x, heal: h }); out(`${x.name} uses Second Wind: +${h} HP.`); }
  else if (sk.id === 'rejuvenation') { const h = heal(x, x.maxHp); FX.push({ to: x, heal: h, sk: 'mend' }); out(`${x.name} uses Rejuvenation: +${h} HP.`); }
  else if (sk.id === 'powercharge') { x.charge = Math.min(max, (x.charge || 0) + 1); FX.push({ to: x, note: `ATK ×${stackMult(x.charge)}`, color: '#f8c840', buff: true }); out(`${x.name} uses Power Charge: next blow ATK ×${stackMult(x.charge)}.`); }
  else if (sk.id === 'featherfoot') { x.feather = Math.min(max, (x.feather || 0) + 1); FX.push({ to: x, note: `SPD ×${stackMult(x.feather)}`, color: '#2ce8f5', buff: true }); out(`${x.name} uses Feather Foot: SPD ×${stackMult(x.feather)}.`); }
  else if (sk.id === 'mindconc') { x.focus = Math.min(max, (x.focus || 0) + 1); FX.push({ to: x, note: `MAG ×${stackMult(x.focus)}`, color: '#b55088', buff: true }); out(`${x.name} uses Mind Concentration: next Magic ×${stackMult(x.focus)}.`); }
  else if (sk.id === 'arrowshower') { y.ec = BATTLE.ecTurns; y.ecBy = x; FX.push({ to: y, note: '🏹 Arrow Shower', color: '#8fd48a', buff: true }); out(`${x.name}'s Arrow Shower rains on ${y.name} for ${BATTLE.ecTurns} turns!`); }
  else if (sk.id === 'slipaway') { x.surrendered = true; out(`${x.name} slips away!`); return { end: 'escaped', who: x, slip: true }; }
  else if (sk.id === 'encore') {
    if (x.hp < x.maxHp * 0.5) { const h = heal(x, x.maxHp * 0.15); FX.push({ to: x, heal: h }); out(`${x.name} plays an Encore: +${h} HP.`); }
    else { x.encoreT = 3; FX.push({ to: x, note: 'ATK/SPD +25%', color: '#f59ad8', buff: true }); out(`${x.name} plays an Encore: ATK and SPD +25% for 2 turns.`); }
  } else if (sk.id === 'bloodfrenzy') {
    const cost = Math.round(x.maxHp * 0.2); x.hp = Math.max(1, x.hp - cost); x.frenzy = Math.min(max, (x.frenzy || 0) + 1);
    FX.push({ to: x, note: `ATK +${x.frenzy * 50}%`, color: '#e43b44', buff: true }); out(`${x.name} uses Blood Frenzy: −${cost} HP, ATK +${x.frenzy * 50}%.`);
  } else if (sk.id === 'darkbargain') { spell(1.5, `${x.name} strikes a Dark Bargain`); if (x.hp > 0) { const h = heal(x, x.maxHp * 0.1); if (h) { FX.push({ to: x, heal: h }); out(`${x.name} drinks in ${h} HP.`); } } }
  else if (sk.id === 'elementalsurge') spell(1.75, `${x.name} unleashes an Elemental Surge`);
  else if (sk.id === 'adamant') { x.adamantT = ri(2, 3); FX.push({ to: x, note: 'Adamant', color: '#b9c4d6', buff: true }); out(`${x.name} stands Adamant: Attacks, Strikes and Counters are blocked for ${x.adamantT} turns.`); }
  else if (sk.id === 'verdantgrowth') {
    if (x.hp < x.maxHp * 0.7) { x.regenT = 3; FX.push({ to: x, note: 'Verdant Growth', color: '#7fc46a', buff: true }); out(`${x.name} uses Verdant Growth: +10% HP at the start of the next 3 turns.`); }
    else { y.sapT = 3; FX.push({ to: y, note: 'SPD −30%', color: '#7fc46a', buff: true }); out(`${x.name}'s vines wrap ${y.name}: SPD −30% for 2 turns.`); }
  } else if (sk.id === 'electric') {
    land(x, y, ya, 'attack', PROVISIONAL.damage(eff(x, 'atk'), eff(y, 'def') - (y.shred || 0)) * rand(0.9, 1.1), `${x.name}'s Electric Current`, out);
    if (y.hp > 0 && Math.random() < 0.5) { y.stun = 1; FX.push({ to: y, note: '⚡ Stunned', color: '#fee761', buff: true }); out(`${y.name} is stunned and will lose its next turn.`); }
    else if (y.hp > 0) { y.weakT = 3; FX.push({ to: y, note: '⚡ DEF −30%', color: '#fee761', buff: true }); out(`${y.name}'s guard is shaken: DEF −30% for 2 turns.`); }
  }
  return {};
}
''' + s[j:]

# exchange: stun, the skill call, crits, Adamant against Counter, Counter Instinct, and the shared landing
rep("""  if (ya === 'giveup') { out(`<b>${y.name} gives up!</b>`); return { end: 'gaveup', loser: y }; }
  if (xa === 'escape') {""", """  if (ya === 'giveup') { out(`<b>${y.name} gives up!</b>`); return { end: 'gaveup', loser: y }; }
  if (x.stun > 0) { x.stun = 0; out(`${x.name} is stunned and loses the turn!`); FX.push({ to: x, note: 'Stunned!', color: '#fee761' }); return {}; }
  if (xa === 'escape') {""")
rep("  if (xa === 'skill') return useSkill(x, y, out);", "  if (xa === 'skill') return useSkill(x, y, ya, out);")
rep("else { text = `${x.name} attacks`; if (x.crit) { dmg *= CRIT_MULT; text = `<b>Critical Strike!</b> ${text}`; } }",
    "else { text = `${x.name} attacks`; if (x.crit) { dmg *= critMult(x); text = `<b>Critical Strike!</b> ${text}`; } }")
rep("""    if (kind === 'strike' && ya === 'counter') {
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
}""", """    if (kind === 'strike' && ya === 'counter') {
      if (x.adamantT > 0) { out(`${y.name} counters, but ${x.name}'s Adamant holds.`); FX.push({ to: x, note: 'Blocked!', color: '#c0cbdc' }); return {}; }
      const back = Math.round(dmg * BATTLE.counterBack);
      x.hp = Math.max(0, x.hp - back);
      FX.push({ from: y, to: x, dmg: back, counter: true });
      out(`${y.name} counters the Strike! ${x.name} takes ${back}.`);
      if (y.job === 'brawler') { y.instinctT = 2; FX.push({ to: y, note: 'SPD +20%', color: '#e8a25a', buff: true }); out(`${y.name}'s Counter Instinct: SPD +20%.`); }
      afterHit(x, out);
      return {};
    }
  }
  const dealt = land(x, y, ya, kind, dmg, text, out);
  if (kind === 'magic' && x.job) spellPassives(x, y, dealt, out);
  return {};
}""")
rep("""    const want = { wanderer: e.hp < e.maxHp * 0.5, conjurer: e.hp < e.maxHp * 0.45, gladiator: (e.charge || 0) < 2 && Math.random() < 0.35, duelist: !e.feather && Math.random() < 0.2,
      caster: sp.length > 0 && !e.focus && Math.random() < 0.4, tinker: !(t.ec > 0) && Math.random() < 0.4, bowman: false }[e.job];""",
    """    const want = { dreamer: e.hp < e.maxHp * 0.5, cleric: e.hp < e.maxHp * 0.45, gladiator: (e.charge || 0) < 2 && Math.random() < 0.35, duelist: !e.feather && Math.random() < 0.2,
      wizard: sp.length > 0 && !e.focus && Math.random() < 0.4, bowman: !(t.ec > 0) && Math.random() < 0.4, brawler: false, artist: !(e.encoreT > 0) && Math.random() < 0.3,
      warrior: (e.frenzy || 0) < 2 && e.hp > e.maxHp * 0.5 && Math.random() < 0.35, warlock: Math.random() < 0.35, sorcerer: Math.random() < 0.4,
      guardian: !(e.adamantT > 0) && Math.random() < 0.3, druid: !(e.regenT > 0) && e.hp < e.maxHp * 0.7 && Math.random() < 0.4, tinker: Math.random() < 0.3 }[e.job];""")
rep("  return wpick(BATTLE.aiOffense);\n}", "  return wpick(e.role === 'mage' ? BATTLE.aiOffenseMage : BATTLE.aiOffense);\n}")
rep("return { win: Math.round((wins / N) * 100), hit, crit: Math.round(hit * CRIT_MULT),", "return { win: Math.round((wins / N) * 100), hit, crit: Math.round(hit * critMult(p)),")
rep("const sk = (JOBS[p.job] || JOBS.wanderer).skill;", "const sk = (JOBS[p.job] || JOBS.dreamer).skill;")

# timed battle effects never leak onto the map: clear them when every fight ends
rep("async function battle(p, foe, { intro = '', canFlee = null, onRound = null, allies = [] } = {}) {\n  const fleeOK",
    """async function battle(p, foe, opts = {}) {
  try { return await fight(p, foe, opts); } finally { for (const x of [p, foe, ...(opts.allies || [])]) battleReset(x); }
}
async function fight(p, foe, { intro = '', canFlee = null, onRound = null, allies = [] } = {}) {
  const fleeOK""")

# ---------------------------------------------------------------- 6. map turn: Auto-Recovery, statuses, Nature's Bond, Surrendered, Snare
rep("""  if (p.job === 'conjurer' && p.hp < p.maxHp) { const h = heal(p, 2 * (p.lv || 1)); if (h) log(`<b>${esc(p.name)}</b>'s Auto-Recovery restores ${h} HP.`); }""",
    """  p.surrendered = false; // Slip Away lasts until your next turn
  if (p.job === 'cleric' && p.hp < p.maxHp) { const h = heal(p, 2 * (p.lv || 1)); if (h) log(`<b>${esc(p.name)}</b>'s Auto-Recovery restores ${h} HP.`); }""")
rep("""  if (p.status.jinxed > 0) p.status.jinxed--;
  Object.keys(p.buffs)""", """  if (p.status.jinxed > 0) p.status.jinxed--;
  if (p.status.poisoned > 0) { p.hp = Math.max(1, p.hp - 8); p.status.poisoned--; log(`<b>${esc(p.name)}</b> suffers from Poison (−8 HP).`); }
  if (p.status.burned > 0) { p.hp = Math.max(1, p.hp - 12); p.status.burned--; log(`<b>${esc(p.name)}</b> is Burned (−12 HP).`); }
  if (p.status.frozen > 0) p.status.frozen--;
  if (p.bond && p.bond.turns > 0) p.bond.turns--;
  Object.keys(p.buffs)""")
rep("""  if (p.ko && nodeOf(p).type === 'capital') {
    p.ko = false;
    log(`<b>${esc(p.name)}</b> recovers and misses this turn.`);
  } else {""", """  if (p.ko && nodeOf(p).type === 'capital') {
    p.ko = false;
    log(`<b>${esc(p.name)}</b> recovers and misses this turn.`);
  } else if (p.status.snared) {
    delete p.status.snared;
    log(`<b>${esc(p.name)}</b> is caught in a Snare and can't move this turn.`);
    if (p.human && isMe(p)) await tell('Snared', 'The rope holds fast. You cut yourself free, but this turn is gone.', 'Trap');
  } else {""")
rep("const met = S.players.filter((o) => o !== p && o.node === p.node && !o.ko);", "const met = S.players.filter((o) => o !== p && o.node === p.node && !o.ko && !o.surrendered);")
rep("const others = S.players.filter((o) => o !== p && o.node === p.node && !o.ko);\n    if (others.length && nodeOf(p).type !== 'capital') {",
    "const others = S.players.filter((o) => o !== p && o.node === p.node && !o.ko && !o.surrendered);\n    if (others.length && nodeOf(p).type !== 'capital') {")
rep("""  if (p.status.blighted) statuses.push('Blighted');
  if (p.status.jinxed) statuses.push('Jinxed');""", """  if (p.status.blighted) statuses.push('Blighted');
  if (p.status.jinxed) statuses.push('Jinxed');
  if (p.status.poisoned) statuses.push('Poisoned');
  if (p.status.burned) statuses.push('Burned');
  if (p.status.frozen) statuses.push('Frozen (SPD ×0.5)');
  if (p.status.snared) statuses.push('Snared');
  if (p.surrendered) statuses.push('Surrendered');
  if (p.bond && p.bond.turns > 0) statuses.push(`Nature's Bond (${p.bond.stat.toUpperCase()} +10%)`);
  if (p.classTrial) statuses.push(`🎓 ${JOBS[p.classTrial].name} trial: win a battle`);""")
rep("p.jobLv >= CONFIRMED.jobChangeAt && p.job !== 'wanderer' ? 1 : p.jobExp, PROVISIONAL.jobExpNext(p.jobLv), p.job === 'wanderer' ?",
    "p.jobLv >= CONFIRMED.jobChangeAt && p.job !== 'dreamer' ? 1 : p.jobExp, PROVISIONAL.jobExpNext(p.jobLv), p.job === 'dreamer' ?")

# ailments: every status counts for Holy Water and Sister Lisel
rep("function heal(p, n) {", "const AILMENTS = ['blighted', 'jinxed', 'poisoned', 'burned', 'frozen', 'snared'];\nconst hasAilment = (p) => AILMENTS.some((k) => p.status && p.status[k] > 0);\nfunction heal(p, n) {")
rep("else if (id === 'holy') { if (!p.status.blighted && !p.status.jinxed) return tell('Holy Water', 'Nothing to cure right now.'); takeItem(p, id); p.status = {}; log('Holy Water washes the Blight and Jinx away.'); }",
    "else if (id === 'holy') { if (!hasAilment(p)) return tell('Holy Water', 'Nothing to cure right now.'); takeItem(p, id); p.status = {}; log('Holy Water washes every ailment away.'); }")
rep("    const cured = p.status.blighted || p.status.jinxed;\n    if (cured) { p.status = {};", "    const cured = hasAilment(p);\n    if (cured) { p.status = {};")
rep("${cured ? 'There. The Blight and the Jinx are gone. ' : ''}", "${cured ? 'There. Your ailments are gone. ' : ''}")

# Nature's Bond (Druid): gathering, or chewing a Thyme or Rosemary sprig
rep("function botanyExp(p, n) {", """function natureBond(p) {
  if (p.job !== 'druid') return;
  p.bond = { stat: Math.random() < 0.5 ? 'int' : 'spd', turns: 2 };
  log(`<b>${esc(p.name)}</b>'s Nature's Bond: ${p.bond.stat.toUpperCase()} +10% for 2 turns.`);
}
function botanyExp(p, n) {""")
rep("  botanyExp(p, how === 'fine' ? 8 : 6);\n", "  botanyExp(p, how === 'fine' ? 8 : 6);\n  natureBond(p);\n")
rep("else if (id === 'thyme') { takeItem(p, id); p.buffs.atk = PROVISIONAL.buffTurns; log('You chew a Thyme sprig. ATK up.'); }\n  else if (id === 'rosemary') { takeItem(p, id); p.buffs.def = PROVISIONAL.buffTurns; log('You chew a Rosemary sprig. DEF up.'); }",
    "else if (id === 'thyme') { takeItem(p, id); p.buffs.atk = PROVISIONAL.buffTurns; log('You chew a Thyme sprig. ATK up.'); natureBond(p); }\n  else if (id === 'rosemary') { takeItem(p, id); p.buffs.def = PROVISIONAL.buffTurns; log('You chew a Rosemary sprig. DEF up.'); natureBond(p); }")

# ---------------------------------------------------------------- 7. encounters, events and traps
rep("""  if (n.type === 'battle') {
    const region = n.region || 'heart';""", """  if (n.type === 'battle') {
    // the Wilds: stopping here rolls the encounter table
    const roll = wpick(ENCOUNTER_TABLE);
    if (roll === 'event') return event(p);
    if (roll === 'trap') return trap(p);
    if (roll === 'nothing') { log(`<b>${esc(p.name)}</b> finds a quiet stretch of road.`); if (p.human) { const r = nodeScreen(p.node); floatAt(r.x, r.y - 30, 'All quiet', '#c0cbdc'); } return; }
    const region = n.region || 'heart';""")
i, j = cut("  if (n.type === 'trap') {\n    if (perk(p, 'torchlight'))", "  if (n.type === 'stage') return stage(p);")
s = s[:i] + "  if (n.type === 'trap') return trap(p);\n" + s[j:]
rep("  if (n.type === 'event') return Math.random() < 0.55 ? meetTownsfolk(p) : event(p);\n}", "  if (n.type === 'event') return event(p);\n}")

i, j = cut("const EVENTS = [", "// events that only happen in the real season")
s = s[:i] + r'''// Encounter table for the Wilds (handoff §5), and the Event/NPC sub-table used by Event spaces and Wilds events
const ENCOUNTER_TABLE = { monster: 45, event: 35, trap: 15, nothing: 5 };
const EVENT_TABLE = { positive: 40, neutral: 30, npc: 20, negative: 10 };
const EVENT_KICKER = { positive: 'Event', neutral: 'Event', negative: 'Bad luck' };
const EVENTS = {
  positive: [
    { title: 'Small Cache', text: 'A loose stone hides a traveller\'s stash.', run: (p) => { const n = ri(30, 70); gainBronze(p, n, 'a small cache'); return `+${coins.text(n)}.`; } },
    { title: 'Herb Patch', text: 'Wild herbs grow thick by the road.', run: (p) => { addMat(p, 'herb', 2); natureBond(p); return '+2 Herbs.'; } },
    { title: 'Rest Spot', text: 'A sheltered hollow with a view. You rest a while.', run: (p) => { const h = heal(p, p.maxHp * 0.25); changeToll(p, 3, 'a rest'); return `+${h} HP, Toll +3.`; } },
    { title: 'Fresh Spring', text: 'Clear, cold water bubbles from the rocks.', run: (p) => { const h = heal(p, p.maxHp * 0.2); const cured = hasAilment(p); if (cured) p.status = {}; return `+${h} HP${cured ? ', and your ailments wash away' : ''}.`; } },
    { title: 'Bread', text: 'An old woman presses warm bread into your hands. "Eat. You look like you have walked a long way."', run: (p) => { const h = heal(p, 30); return `+${h} HP.`; } },
    { title: 'A Miracle Sprite', text: 'A tiny light circles you and hums a clear note. "Dreamer, rest your mind a moment."', run: (p) => { changeToll(p, 8, 'a sprite'); return 'Toll +8.'; } },
    { title: 'Watch duty', text: 'You stand watch on a wall until sunrise. The town pays you for it.', run: (p) => { gainBronze(p, 60, 'watch duty'); return `+${coins.text(60)}.`; } },
  ],
  neutral: [
    { title: 'Old Signpost', text: 'A weathered signpost, its arrows pointing every which way.', run: (p) => { const d = bfs(S.nodes, p.node); const t = S.towns.map((_, i) => i).sort((a, b) => d[townNode(a).id] - d[townNode(b).id])[0]; return `The nearest town is ${TOWN_INFO[t].label}, ${d[townNode(t).id]} steps away.`; } },
    { title: 'Faded Map', text: 'A torn map flutters against a bush.', run: (p) => { const at = S.vault && S.vault.node != null ? S.vault.node : null; if (at == null) return 'Nothing on it you don\'t already know.'; setTimeout(() => ripple(at, '#ffd76e', true), 80); return `An X marks the Golden Chest, ${bfs(S.nodes, p.node)[at]} steps away (it flashes on the map).`; } },
    { title: 'Strange Mark', text: 'Someone has carved a bell with a crack through it into an old tree. You don\'t know what it means.', run: () => '' },
    { title: 'Animal Tracks', text: 'Fresh tracks cross the road and vanish into the brush. Something big passed here not long ago.', run: () => '' },
    { title: 'Refugees on the road', text: 'A family is carrying everything they own. You help them to the next shelter.', run: (p) => { changeToll(p, 4, 'helping'); gainBronze(p, -Math.min(p.bronze, 20), 'shared food'); return 'Toll +4, and you share your food.'; } },
  ],
  negative: [
    { title: 'Pickpocket', text: 'A child bumps into you and is gone before you notice your purse is lighter.', run: (p) => { const n = Math.min(p.bronze, Math.max(10, Math.round(p.bronze * 0.1)), 80); gainBronze(p, -n, 'a pickpocket'); return `−${coins.text(n)}.`; } },
    { title: 'Spoiled Supplies', text: 'Rain got into your pack overnight.', run: (p) => { const it = p.items.length ? pick(p.items) : null; if (it && takeItem(p, it)) return `Your ${itemName(it)} is ruined.`; const n = Math.min(p.bronze, 20); gainBronze(p, -n, 'spoiled food'); return `You throw out ${coins.text(n)} of food.`; } },
    { title: 'Bad Omen', text: 'A crow lands on your shoulder, looks you in the eye and caws three times.', run: (p) => { changeToll(p, -6, 'a bad omen'); return 'Toll −6.'; } },
    { title: 'Unlucky Stumble', text: 'You catch your foot on a root and go down hard.', run: (p) => { const n = Math.round(p.maxHp * 0.1); p.hp = Math.max(1, p.hp - n); return `−${n} HP.`; } },
    { title: 'Blackout night', text: 'Every light goes out. You wait out the dark in a shelter, counting breaths.', run: (p) => { changeToll(p, -5, 'blackout'); return 'Toll −5.'; } },
    { title: 'Lost papers', text: 'A clerk asks for travel papers you don\'t have. You pay the fine.', run: (p) => { const n = Math.min(p.bronze, 40); gainBronze(p, -n, 'fine'); return `−${coins.text(n)}.`; } },
  ],
};
// Trap list (handoff §5). Each region has a trap it is known for: marsh-like jungle, the ash moor, the snowy
// mountains and the ruins of the heartland.
const TRAPS = {
  spike: { name: 'Spike Trap', run: (p) => { const n = Math.round(p.maxHp * rand(0.1, 0.2)); p.hp = Math.max(1, p.hp - n); return `Spikes shoot up from the road. −${n} HP.`; } },
  dart: { name: 'Poison Dart', run: (p) => { p.status.poisoned = 3; return 'A dart stings your neck. You are Poisoned (−8 HP a turn for 3 turns).'; } },
  snare: { name: 'Snare', run: (p) => { p.status.snared = 1; return 'A rope snaps tight around your ankle. You can\'t move next turn.'; } },
  teleport: { name: 'Teleport Trap', run: (p) => { const k = ri(1, 2); for (let i = 0; i < k; i++) { const n = pick(nodeOf(p).adj); p.prev = p.node; p.node = n; } drawBoard(); ripple(p.node, '#c7a4ff', true); return `A rune flashes and throws you ${k} space${k > 1 ? 's' : ''} down the road.`; } },
  drain: { name: 'Toll Drain', run: (p) => { const n = Math.max(1, Math.round(Math.max(0, p.toll) * 0.15)); changeToll(p, -n, 'a Toll Drain'); return `A hollow hum fills your head. Toll −${n}.`; } },
  oil: { name: 'Burning Oil', run: (p) => { p.status.burned = 2; return 'Burning oil splashes over you. You are Burned (−12 HP a turn for 2 turns).'; } },
  freeze: { name: 'Freezing Trap', run: (p) => { p.status.frozen = 2; return 'Frost grips your legs. SPD is halved for 2 turns.'; } },
  rune: { name: 'Explosive Rune', run: (p) => { const n = Math.round(p.maxHp * rand(0.2, 0.3)); p.hp = Math.max(1, p.hp - n); return `A rune under your boot explodes. −${n} HP.`; } },
};
const REGION_TRAP = { jungle: 'dart', moor: 'oil', mountains: 'freeze', heart: 'rune' };
const trapFor = (region) => (REGION_TRAP[region] && Math.random() < 0.4 ? REGION_TRAP[region] : pick(Object.keys(TRAPS)));
async function trap(p) {
  if (perk(p, 'torchlight')) { log(`<b>${esc(p.name)}</b>'s torch shows the trap in time.`); if (p.human) await tell('A trap', 'Your torchlight catches the tripwire. You step around it.', 'Trap'); return; }
  if (p.veil) { p.veil = false; log(`<b>${esc(p.name)}</b>'s Veil turns a trap aside.`); if (p.human) await tell('A trap', 'Your Veil shimmers. The trap misses you.', 'Trap'); return; }
  const t = TRAPS[trapFor(nodeOf(p).region)];
  const text = t.run(p);
  log(`<b>${esc(p.name)}</b> springs a ${t.name}.`);
  if (p.human) await tell(t.name, text, 'Trap');
}
''' + s[j:]
# seasonal events join the matching tone of the Event table while their season is on
for title, tone in [('The Frost Bells festival', 'positive'), ('Snowed in', 'negative'), ('The ice market', 'positive'),
                    ('Blossom market', 'positive'), ('Spring rain', 'positive'), ('Pollen storm', 'negative'),
                    ('The Long Sun fair', 'positive'), ('Summer storm', 'neutral'), ('Heatwave', 'positive'),
                    ('Harvest feast', 'positive'), ('Falling Leaves lottery', 'neutral'), ('Mushroom foraging', 'positive')]:
    rep("{ title: '%s'," % title, "{ tone: '%s', title: '%s'," % (tone, title))
i, j = cut("async function event(p) {", "// ---------------------------------------------------------------- Stage mini-games")
s = s[:i] + r'''async function event(p) {
  const kind = wpick(EVENT_TABLE);
  if (kind === 'npc') return meetTownsfolk(p);
  const seasonal = (SEASON_EVENTS[REAL_SEASON.key] || []).filter((e) => e.tone === kind);
  const e = pick(EVENTS[kind].concat(seasonal));
  const extra = e.run(p);
  const inSeason = seasonal.includes(e);
  log(`<b>${esc(p.name)}</b>: ${inSeason ? `${REAL_SEASON.icon} ` : ''}${e.title}.`);
  if (p.human) await tell(`${inSeason ? `${REAL_SEASON.icon} ` : ''}${e.title}`, `${e.text}${typeof extra === 'string' && extra ? ` ${extra}` : ''}`, inSeason ? `${REAL_SEASON.name} event` : EVENT_KICKER[kind]);
  renderAll();
}
''' + s[j:]
rep("  'space-trap': ['Trap', 'Traps make you Blighted (lose HP each turn), Jinxed (shorter moves) or cost Toll. Holy Water cures them.'],",
    "  'space-battle': ['Wilds', 'The open road. Stopping here rolls an encounter: a monster (45%), an event or a traveller (35%), a trap (15%) or nothing (5%).'],\n  'space-trap': ['Trap', 'Spikes, poison darts, snares, teleport runes, Toll drains, burning oil, frost and explosive runes. Each region has its favourite. Holy Water cures Poison, Burn and Frost.'],")

# ---------------------------------------------------------------- 8. towns: shop discount, challenges for a town, capture cooldown
rep("  invest: { price: 120, maxLevel: 3 }, // town management: raise a town you own (income x level)",
    "  invest: { price: 120, maxLevel: 3 }, // town management: raise a town you own (income x level)\n  shopDiscount: { town: 0.05, capital: 0.1 }, // handoff §7: town owners shop for less (the Capital can't be captured yet)\n  captureCooldown: [3, 5], // rounds a captured town is safe from challenges")
rep("function aiShop(p) {\n  while (p.items.filter((x) => x === 'potion').length < 2 && p.bronze > 200 && addItem(p, 'potion')) spend(p, 60);\n}",
    """// shop prices: owning a town takes 5% off in every shop
function priceFor(p, base) { return townsOf(S.players.indexOf(p)) > 0 ? Math.round(base * (1 - PROVISIONAL.shopDiscount.town)) : base; }
function aiShop(p) {
  while (p.items.filter((x) => x === 'potion').length < 2 && p.bronze > 200 && addItem(p, 'potion')) spend(p, priceFor(p, potionPrice()));
}""")
rep("  return { label: `🧪 Potion · ${coins.text(potionPrice())}`, sub: `Restore half your max HP. You have ${n}. Bag space ${p.items.length}/${invCap(p)}.`, value: POTION_PICK, disabled: p.bronze < potionPrice() || p.items.length >= invCap(p) };",
    "  const cost = priceFor(p, potionPrice());\n  return { label: `🧪 Potion · ${coins.text(cost)}`, sub: `Restore half your max HP. You have ${n}. Bag space ${p.items.length}/${invCap(p)}.`, value: POTION_PICK, disabled: p.bronze < cost || p.items.length >= invCap(p) };")
rep("  if (p.items.length >= invCap(p) || !spend(p, potionPrice())) return false;", "  if (p.items.length >= invCap(p) || !spend(p, priceFor(p, potionPrice()))) return false;")
rep("choices: [...CONFIRMED.shop.map((s) => ({ label: `${icoHtml(s.id, 'big')}${s.name} · ${coins.text(s.price)}`, sub: s.text, value: s.id, disabled: p.bronze < s.price || p.items.length >= invCap(p) })), { label: 'Done', value: null }] });",
    "choices: [...CONFIRMED.shop.map((s) => ({ label: `${icoHtml(s.id, 'big')}${s.name} · ${coins.text(priceFor(p, s.price))}`, sub: s.text, value: s.id, disabled: p.bronze < priceFor(p, s.price) || p.items.length >= invCap(p) })), { label: 'Done', value: null }] });")
rep("    if (spend(p, s.price)) { addItem(p, v); Bell.coin(); log(`<b>${esc(p.name)}</b> buys a ${s.name}.`); }", "    if (spend(p, priceFor(p, s.price))) { addItem(p, v); Bell.coin(); log(`<b>${esc(p.name)}</b> buys a ${s.name}.`); }")
rep("    if (best) { spend(p, best.price); equip(p, best);", "    if (best) { spend(p, priceFor(p, best.price)); equip(p, best);")
rep("const cost = g.price - (cur && !owned ? Math.floor(cur.price / 2) : 0); return { label: `${icoHtml(g.id, 'big')}${g.name} · ${coins.text(g.price)}",
    "const cost = priceFor(p, g.price) - (cur && !owned ? Math.floor(cur.price / 2) : 0); return { label: `${icoHtml(g.id, 'big')}${g.name} · ${coins.text(priceFor(p, g.price))}")
rep("    const cost = g.price - (cur ? Math.floor(cur.price / 2) : 0);\n    if (spend(p, cost)) { equip(p, g);", "    const cost = priceFor(p, g.price) - (cur ? Math.floor(cur.price / 2) : 0);\n    if (spend(p, cost)) { equip(p, g);")
rep("const id = pick(['bellspark', 'rimebloom', 'lotussip']); spend(p, SPELLS[id].price);", "const id = pick(['bellspark', 'rimebloom', 'lotussip']); spend(p, priceFor(p, SPELLS[id].price));")
rep("label: `${icoHtml(id, 'big')}${sp.kind === 'battle' ? '✦ Battle' : '❖ Field'} · ${sp.name} · ${coins.text(sp.price)}`, sub: sp.text, value: id, disabled: p.bronze < sp.price ||",
    "label: `${icoHtml(id, 'big')}${sp.kind === 'battle' ? '✦ Battle' : '❖ Field'} · ${sp.name} · ${coins.text(priceFor(p, sp.price))}`, sub: sp.text, value: id, disabled: p.bronze < priceFor(p, sp.price) ||")
rep("    if (spend(p, SPELLS[v].price)) { p.spells.push(v);", "    if (spend(p, priceFor(p, SPELLS[v].price))) { p.spells.push(v);")
rep("<p class=\"hint\">Prices are the confirmed first-town prices. Bag space", "<p class=\"hint\">Prices are the confirmed first-town prices${townsOf(S.players.indexOf(p)) ? ', 5% off for owning a town' : ''}. Bag space")

# a freed or captured town can't be challenged for a few rounds
rep("""  S.towns[i].occupant = null;
  S.towns[i].owner = S.players.indexOf(p);
  setTimeout(() => ripple(townNode(i).id, '#8fd6ea', true), 50);""", """  S.towns[i].occupant = null;
  S.towns[i].owner = S.players.indexOf(p);
  protectTown(i);
  setTimeout(() => ripple(townNode(i).id, '#8fd6ea', true), 50);""")
rep("function miniDefeated(p, i) {", "const protectTown = (i) => { S.towns[i].safeUntil = S.round + ri(...PROVISIONAL.captureCooldown); };\nfunction miniDefeated(p, i) {")

# pvp: can be forced (a challenge for a town) and reports the winner; works with two AI seats too
rep("""async function pvp(a, b) {
  const human = a.human ? a : b;
  const other = human === a ? b : a;
  log(`<b>${esc(a.name)}</b> challenges <b>${esc(b.name)}</b>!`);
  if (!(await acceptChallenge(b, a))) { log(`<b>${esc(b.name)}</b> turns down the challenge.`); renderAll(); return; }""",
    """async function pvp(a, b, { forced = false } = {}) {
  const human = a.human ? a : b.human ? b : a;
  const other = human === a ? b : a;
  log(`<b>${esc(a.name)}</b> challenges <b>${esc(b.name)}</b>!`);
  if (!forced && !(await acceptChallenge(b, a))) { log(`<b>${esc(b.name)}</b> turns down the challenge.`); renderAll(); return null; }""")
rep("""  if (r === 'fled') { log(`<b>${esc(human.name)}</b> walks away from the challenge.`); if (MP.role === 'host') { const pi = S.players.indexOf(human); [human, other].forEach((x) => { if (x.remote) mpSend(x.remote, { t: 'duelEnd', pi }); }); } return; }""",
    """  if (r === 'fled') { log(`<b>${esc(human.name)}</b> walks away from the challenge.`); if (MP.role === 'host') { const pi = S.players.indexOf(human); [human, other].forEach((x) => { if (x.remote) mpSend(x.remote, { t: 'duelEnd', pi }); }); } return null; }""")
rep("""  log(`<b>${esc(winner.name)}</b> wins the challenge and takes ${coins.text(take)}.`);
  if (loser.hp <= 0) knockout(loser);
}""", """  log(`<b>${esc(winner.name)}</b> wins the challenge and takes ${coins.text(take)}.`);
  if (loser.hp <= 0) knockout(loser);
  return winner;
}""")

# townFee: pay, gamble, or challenge the owner for the town
rep("""  const t = S.towns[i], owner = S.players[t.owner], fee = PROVISIONAL.townFee * (t.level || 1);
  const place = TOWN_INFO[i].label;""", """  const t = S.towns[i], owner = S.players[t.owner], fee = PROVISIONAL.townFee * (t.level || 1);
  const place = TOWN_INFO[i].label;
  const safe = Math.max(0, (t.safeUntil || 0) - S.round), canTake = !safe && !owner.ko;""")
rep("""      choices: [{ label: `Pay the fee · ${coins.text(fee)}`, value: 'pay', primary: true }, { label: '✊ ✋ ✌️ Rock-Paper-Scissors', sub: 'Win: they pay you · Draw: pay the fee · Lose: pay double', value: 'rps' }] });
  } else choice = p.bronze >= fee * 2 && Math.random() < 0.5 ? 'rps' : 'pay';""", """      choices: [{ label: `Pay the fee · ${coins.text(fee)}`, value: 'pay', primary: true }, { label: '✊ ✋ ✌️ Rock-Paper-Scissors', sub: 'Win: they pay you · Draw: pay the fee · Lose: pay double', value: 'rps' },
        { label: '⚔️ Challenge for the town', sub: canTake ? `Fight ${esc(owner.name)}. Win and ${place} is yours; lose and you still owe the fee.` : owner.ko ? `${esc(owner.name)} is knocked out and can't defend it.` : `Recently captured: safe for ${safe} more round${safe > 1 ? 's' : ''}.`, value: 'take', disabled: !canTake }] });
  } else choice = canTake && p.hp > owner.hp && p.lv >= owner.lv && Math.random() < 0.35 ? 'take' : p.bronze >= fee * 2 && Math.random() < 0.5 ? 'rps' : 'pay';
  if (choice === 'take') {
    const w = await pvp(p, owner, { forced: true });
    if (w === p) {
      t.owner = S.players.indexOf(p); protectTown(i);
      log(`🏰 <b>${esc(p.name)}</b> takes <b>${place}</b> from <b>${esc(owner.name)}</b>.`, true);
      addRenown(p, RENOWN.town, `took ${place}`);
      drawBoard(); ripple(townNode(i).id, p.color, true);
    } else if (!p.ko) {
      const k = transfer(p, owner, fee);
      log(`<b>${esc(p.name)}</b> fails to take ${place} and pays ${coins.text(k)}.`);
    }
    renderAll(); return;
  }""")

# ---------------------------------------------------------------- 9. rule checks and build notes
rep("  p.jobLv = 9; ok('No job change before Job Lv 10', p.job === 'wanderer');", """  p.jobLv = 9; ok('No job change before Job Lv 10', p.job === 'dreamer');
  ok('Dreamer plus 13 classes; the first seven are playable (handoff)', Object.keys(JOBS).length === 14 && PLAYABLE_JOBS.length === 7 && LATER_JOBS.length === 6 && Object.keys(JOB_PATHS).length === 13);
  ok('Every class has three advancement paths (Patch 2.0)', Object.values(JOB_PATHS).every((a) => a.length === 3));
  ok('Encounter table 45/35/15/5 and Event table 40/30/20/10 add up to 100', Object.values(ENCOUNTER_TABLE).reduce((a, b) => a + b, 0) === 100 && Object.values(EVENT_TABLE).reduce((a, b) => a + b, 0) === 100);
  ok('Eight traps (handoff)', Object.keys(TRAPS).length === 8);
  { // every Battle Skill runs and none of them costs Toll
    let fine = true; SIM = true;
    try { for (const j of Object.keys(JOBS)) for (let k = 0; k < 12; k++) { const x = Object.assign(newPlayer('X', COLORS[0], false), { job: j }), y = monsterFor(0, 'heart', x); battleReset(x); battleReset(y); const toll = x.toll; startTurn(x, () => {}); exchange(x, 'skill', y, pick(['defend', 'counter', 'magicdef']), () => {}); startTurn(y, () => {}); exchange(y, 'strike', x, 'counter', () => {}); if (x.toll !== toll || !(x.hp >= 0) || !(y.hp >= 0)) fine = false; } } catch (e) { console.error(e); fine = false; } finally { SIM = false; FX = []; }
    ok('Every Battle Skill runs, and skills never cost Toll', fine);
  }
  { const g = Object.assign(newPlayer('G', COLORS[0], false), { job: 'guardian' }); battleReset(g); g.adamantT = 2; const hp = g.hp; const m = monsterFor(0, 'heart', g); battleReset(m); exchange(m, 'attack', g, 'defend', () => {}); ok('Adamant blocks an Attack', g.hp === hp); }
  { const d = Object.assign(newPlayer('D', COLORS[0], false), { job: 'dreamer' }); battleReset(d); d.hp = 25; afterHit(d, () => {}); ok('Hope lifts a Dreamer below 30% HP once per battle', d.liftT === 2 && d.hopeUsed && eff(d, 'atk') > d.atk); battleReset(d); ok('Battle effects are cleared after the fight', !d.liftT && eff(d, 'atk') === d.atk); }""")
rep("      <li>Dream Wanderer to one of six first jobs at Job Lv 10. Conjurer is support and healing.</li>",
    "      <li>Classes (Project Handoff, Season 0): everyone starts as a Dreamer. At Job Lv 10 the change is free after a short trial (win one battle). 13 classes with their Battle Skills and Passives; the first seven (Brawler, Gladiator, Duelist, Artist, Bowman, Cleric, Wizard) are playable, the other six come in later patches. Advancement paths (3 per class) arrive with Clans in Patch 2.0.</li>\n      <li>Encounters: stopping on a Wilds space rolls Monster 45% / Event or NPC 35% / Trap 15% / Nothing 5%. Events are Positive 40% / Neutral 30% / NPC 20% / Negative 10%. Eight traps, one favourite per region. Monsters have a role (Bruiser, Tank, Mage, Skirmisher, Balanced).</li>\n      <li>Towns: owners get ${PROVISIONAL.shopDiscount.town * 100}% off in every shop. Other players can challenge an owner for the town; a captured town is safe for ${PROVISIONAL.captureCooldown[0]}–${PROVISIONAL.captureCooldown[1]} rounds.</li>")
rep("<h4>Left out on purpose</h4><ul><li>Advanced jobs,", "<h4>Left out on purpose</h4><ul><li>The hex-grid map and terrain, the 11 life jobs with Guild Licenses and Mastery, and the handoff's monster stat ranges (they use a different number scale). Advanced jobs,")

open(f, 'w', encoding='utf8', newline='').write(s)
print('ok', len(s))
