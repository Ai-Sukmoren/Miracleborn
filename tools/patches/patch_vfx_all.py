# Wires the Sprite Fusion VFX (SFVFX, embedded by tools/vfx/embed_vfx.py) into battles, the board and rewards.
import io, os
p = os.path.join(os.path.dirname(__file__), '..', '..', 'index.html')
s = io.open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, (old[:80], n)
    s = s.replace(old, new)

# ---- tag what each blow was, so the battle can pick its effect
rep("""    let dmg = 0, text = '';
    const atk = eff(x, 'atk'), def = eff(y, 'def') - (y.shred || 0);""",
"""    let dmg = 0, text = '', skKind = null;
    const atk = eff(x, 'atk'), def = eff(y, 'def') - (y.shred || 0);""")
rep("""const sk = (x.job ? JOBS[x.job].skill : x.kind === 'cadenza' || x.kind === 'emperor' ? { kind: 'sanity' } : { kind: 'hit', mult: 1.3 });""",
"""const sk = (x.job ? JOBS[x.job].skill : x.kind === 'cadenza' || x.kind === 'emperor' ? { kind: 'sanity' } : { kind: 'hit', mult: 1.3 }); skKind = sk.kind;""")
rep("FX.push({ to: x, heal: h }); out(`${x.name} uses ${sk.name} and recovers",
    "FX.push({ to: x, heal: h, sk: sk.kind }); out(`${x.name} uses ${sk.name} and recovers")
rep("FX.push({ from: y, to: x, dmg: back, counter: true });\n      out(`${y.name}'s Mirror Chime rings!",
    "FX.push({ from: y, to: x, dmg: back, counter: true, mirror: true });\n      out(`${y.name}'s Mirror Chime rings!")
rep("FX.push({ from: x, to: y, dmg, defended: ya === 'defend', crit: xa === 'attack' && !!x.crit });",
    "FX.push({ from: x, to: y, dmg, defended: ya === 'defend', crit: xa === 'attack' && !!x.crit, act: xa, sk: skKind });")

# ---- the battle effects
rep("function slashOn(elm, crit = false) {", r"""// which pixel effect a blow gets. windup: as the attacker winds up (bolts, black holes, auras); hit: on contact
function battleVfx(f, from, to, phase) {
  if (REDUCED || !to || !SFVFX.ok()) return phase === 'hit' ? slashOn(to, f.crit) : null;
  const left = !!to.closest?.('#fa, .pmate'), ang = left ? Math.PI : 0, a = f.act || '', k = f.sk;
  if (phase === 'windup') {
    if (a === 'skill' && k === 'magic') SFVFX.bolt(from, to, 'cyan');
    else if (a === 'skill' && k === 'pierce') SFVFX.bolt(from, to, 'gold');
    else if (a === 'skill' && k === 'sanity') SFVFX.blackHole(to);
    else if (a === 'skill' && k === 'hit') SFVFX.powerUp(from);
    else if (a === 'spell:bellspark') SFVFX.lightning(to);
    else if (a === 'bargain') SFVFX.powerUp(from);
    return;
  }
  if (f.mirror) { SFVFX.shield(from, to); SFVFX.impact(to, { angle: ang, cool: true }); return; }
  if (a === 'spell:bellspark') { SFVFX.zap(to); return; }
  if (a === 'spell:emberpetal') { SFVFX.fire(to); SFVFX.impact(to, { angle: ang, size: 1.2 }); return; }
  if (a === 'spell:rimebloom') { SFVFX.frost(to); SFVFX.impact(to, { angle: ang, cool: true }); return; }
  if (a === 'skill') {
    if (k === 'magic') { SFVFX.impact(to, { angle: ang, cool: true, size: 1.3 }); return; }
    if (k === 'pierce') { SFVFX.impact(to, { angle: ang, ricochet: true, size: 1.2 }); return; }
    if (k === 'shred') { SFVFX.zap(to); SFVFX.impact(to, { angle: ang }); return; }
    if (k === 'multi') { slashOn(to, true); return; }
    if (k === 'sanity') { SFVFX.impact(to, { angle: ang, size: 1.2 }); return; }
    if (k === 'hit') { slashOn(to, false); SFVFX.impact(to, { angle: ang, size: 1.7 }); return; }
  }
  slashOn(to, f.crit);
}
// rain, snow, leaves, fog, embers or fireflies over the battle stage, from the arena and the real season
function battleWeather(v, foe) {
  if (REDUCED) return;
  const st = v.querySelector('.stage2'); if (!st) return;
  const ar = arenaKey(foe), sea = REAL_SEASON.key, k = [];
  if (ar === 'boss') k.push('embers'); else if (ar === 'moor') k.push('fog'); else if (ar === 'jungle') k.push('fireflies');
  if (ar !== 'boss' && ar !== 'pvp') {
    if (sea === 'winter' || ar === 'mountains') k.push('snow');
    else if (sea === 'autumn') k.push('falling-leaves');
    else if (sea === 'spring' && (ar === 'coast' || ar === 'heart')) k.push('rain');
    else if (sea === 'summer' && ar === 'heart') k.push('fireflies');
  }
  if (k.length) setTimeout(() => { if (v.isConnected) SFVFX.weather(v.querySelector('.stage2') || st, v, [...new Set(k)]); }, 500);
}
function slashOn(elm, crit = false) {""")
rep("slashOn(to, f.crit); }\n        charPlay(to,", "battleVfx(f, from, to, 'hit'); }\n        charPlay(to,")
rep("cam(f.from, 1.1); // wind-up on the attacker", "cam(f.from, 1.1); // wind-up on the attacker\n        battleVfx(f, from, to, 'windup');")
# heals: Mend gets the holy pillar and a buff aura; other heals the rising crosses
rep("if (f.heal != null) { cam(f.to, 1.08); if (!REDUCED) SFVFX.heal(side(f.to));",
    "if (f.heal != null) { cam(f.to, 1.08); if (!REDUCED) { if (f.sk === 'mend') { SFVFX.holy(side(f.to)); SFVFX.powerUp(side(f.to)); } else SFVFX.heal(side(f.to)); }")
# K.O.: the loser goes up in a blast
rep("""        cam(result === 'win' ? foe : p, 1.22);
        v.classList.add('slowmo');""", """        cam(result === 'win' ? foe : p, 1.22);
        if (result === 'win') SFVFX.explode(v.querySelector('#fb'), 1.3);
        v.classList.add('slowmo');""")
# running away: the hero blinks out
rep("if (!REDUCED) { stamp('ESCAPED', 'lose'); await sleep(700); }", "if (!REDUCED) { SFVFX.blink(v.querySelector('#fa')); stamp('ESCAPED', 'lose'); await sleep(700); }")
# weather once the stage is up
rep("layer.appendChild(v); draw(); sendSpec(); duelView([], null,", "layer.appendChild(v); draw(); battleWeather(v, foe); sendSpec(); duelView([], null,")

# ---- rewards: coins fly into your purse when you Reap; Release rings with light
rep("""  if (choice === 'reap') gainBronze(p, c, `Reap, ${foe.name}`);""",
"""  if (choice === 'reap') { gainBronze(p, c, `Reap, ${foe.name}`); if (isMe(p) && !REDUCED && c > 0) SFVFX.coins(innerWidth / 2, innerHeight * 0.5, document.querySelector('#sheet .money'), Math.min(8, 3 + Math.floor(c / 40))); }
  else if (isMe(p) && !REDUCED) SFVFX.healAt(innerWidth / 2, innerHeight * 0.6, 'mana');""")
rep("""  else { gainBronze(p, Math.floor(c / 2), `Release, ${foe.name}`);""", """  if (choice !== 'reap') { gainBronze(p, Math.floor(c / 2), `Release, ${foe.name}`);""")
# level up / new gear: an aura on your piece
rep("""function levelUp(text) {
  if (REDUCED) return;""", """function levelUp(text) {
  if (REDUCED) return;
  try { const r = nodeScreen(me().node); if (r) SFVFX.powerUpAt(r.x, r.y); } catch {}""")
# ---- the board: chests sparkle, traps blow, oases and hotels heal
rep("""  const r = nodeScreen(n.id);
  const c = document.createElement('div');
  c.className = 'landcap'""", """  const r = nodeScreen(n.id);
  if (n.type === 'chest' || n.type === 'chaos' || n.type === 'roulette') SFVFX.sparkleAt(r.x, r.y - 12);
  else if (n.type === 'trap') SFVFX.explodeAt(r.x, r.y, 0.45);
  else if (n.type === 'oasis') SFVFX.healAt(r.x, r.y);
  else if (n.type === 'hotel') SFVFX.healAt(r.x, r.y, 'mana');
  const c = document.createElement('div');
  c.className = 'landcap'""")
# ---- field magic on your own piece
rep("if (id === 'lotussip') { p.spells.splice(k, 1);", "const fxAt = (fn, ...a) => { if (REDUCED) return; try { const r = nodeScreen(p.node); if (r) fn(r.x, r.y, ...a); } catch {} };\n  if (id === 'lotussip') { fxAt(SFVFX.healAt, 'mana'); p.spells.splice(k, 1);")
rep("if (id === 'galechime') { p.spells.splice(k, 1);", "if (id === 'galechime') { fxAt(SFVFX.powerUpAt); p.spells.splice(k, 1);")
rep("if (id === 'veil') { p.spells.splice(k, 1);", "if (id === 'veil') { fxAt(SFVFX.sparkleAt, 26); p.spells.splice(k, 1);")
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('patched')
