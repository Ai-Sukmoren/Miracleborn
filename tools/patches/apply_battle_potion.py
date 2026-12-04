# Potions in battle (option A, agreed 2026-11-10): a Potion sits under Attack next to the class skill and takes the
# attack for that round, so the 4-command menu from Petyr's 2026-11-09 report stays as it is.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
R = [
 # the exchange: drinking takes the attacker's action
 ("  if (xa === 'skill') return useSkill(x, y, out);\n",
  "  if (xa === 'skill') return useSkill(x, y, out);\n"
  "  if (xa === 'potion') {\n"
  "    const i = (x.items || []).indexOf('potion');\n"
  "    if (i < 0) { out(`${x.name} reaches for a Potion, but the bag is empty.`); return {}; }\n"
  "    x.items.splice(i, 1);\n"
  "    const n = heal(x, x.maxHp * BATTLE.potionHeal);\n"
  "    FX.push({ to: x, heal: n }); out(`${x.name} drinks a Potion: +${n} HP.`); return {};\n"
  "  }\n"),
 # BATTLE table: same heal as on the map (half max HP)
 ("strikeMult: 1.5,", "strikeMult: 1.5, potionHeal: 0.5,"),
 # the computer drinks when low
 ("    if (want) return 'skill';\n",
  "    if (want) return 'skill';\n"
  "    if (e.hp < e.maxHp * 0.3 && (e.items || []).includes('potion') && Math.random() < 0.7) return 'potion';\n"),
 # the button
 ("Instead of attacking; a failure loses the turn.</small></button>\n          <button type=\"button\" data-a=\"strike\">",
  "Instead of attacking; a failure loses the turn.</small></button>\n"
  "          ${p.items.includes('potion') ? `<button type=\"button\" data-a=\"potion\" class=\"subact\">${icoHtml('potion')}Potion · ×${p.items.filter((i) => i === 'potion').length}<small>Heal ${Math.round(BATTLE.potionHeal * 100)}% of max HP (+${Math.min(p.maxHp - p.hp, Math.round(p.maxHp * BATTLE.potionHeal))}). Instead of attacking.</small></button>` : ''}\n"
  "          <button type=\"button\" data-a=\"strike\">"),
 # remote players in a 1v1 / party fight
 ("    ...(sk ? [{ label: `★ ${sk.name} · ${Math.round(sk.chance * 100)}%`, sub: `${sk.text} Instead of attacking; a failure loses the turn.`, value: 'skill' }] : []),\n  ];",
  "    ...(sk ? [{ label: `★ ${sk.name} · ${Math.round(sk.chance * 100)}%`, sub: `${sk.text} Instead of attacking; a failure loses the turn.`, value: 'skill' }] : []),\n"
  "    ...(v.pots ? [{ label: `🧪 Potion · ×${v.pots}`, sub: 'Heal half your max HP. Instead of attacking.', value: 'potion' }] : []),\n  ];"),
 ("vs: p.name, vsHp: p.hp, vsMax: p.maxHp, phase: 'offense', ...extra };",
  "vs: p.name, vsHp: p.hp, vsMax: p.maxHp, phase: 'offense', pots: (foe.items || []).filter((i) => i === 'potion').length, ...extra };"),
 ("['attack', 'strike', 'skill'];\n  if (!a || !ok.includes(a)) return null;", "['attack', 'strike', 'skill', 'potion'];\n  if (!a || !ok.includes(a)) return null;"),
]
for a, b in R:
    if b in s: continue
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(f, 'w', encoding='utf8', newline='').write(s)
print('battle potion applied')
