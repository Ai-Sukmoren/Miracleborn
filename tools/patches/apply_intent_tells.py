# Foe intent tells (game-design pass, 5-Component Filter: Clarity + Response).
# Before each round the foe shows a stance; Defend and Counter become a read instead of a guess.
# The tell is honest most of the time and a feint otherwise; a feint is revealed after the round.
#
# NUMBERS (posture B: starting values, not sourced):
#   TELL_HONEST monster 0.75, boss/villain/rival 0.65.
#   Test: 10 fights against same-level monsters, playing to the tells.
#   Pass: Counter succeeds after an "attack" tell in roughly 60-80% of tries, and the player can say why they lost a round.
#   Fail and move: tells ignored or "useless" -> raise toward 0.85; counter-spam wins > 90% of fights -> lower toward 0.6.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'INTENT_TELL' in s:
    raise SystemExit('already applied')

helper = r'''
// ---------------------------------------------------------------- foe intent tells (see tools/patches/apply_intent_tells.py)
const INTENT_TELL = { monster: 0.75, other: 0.65 }; // posture B starting values: how often the shown stance is the real move
const INTENT_TEXT = {
  attack: { icon: '⚔️', en: (n) => `${n} tenses to strike!`, th: (n) => `${n} ตั้งท่าจะโจมตี!` },
  defend: { icon: '🛡️', en: (n) => `${n} raises its guard.`, th: (n) => `${n} ตั้งการ์ดป้องกัน` },
  counter: { icon: '👁️', en: (n) => `${n} watches you, waiting…`, th: (n) => `${n} จ้องคุณ รอจังหวะ…` },
  skill: { icon: '✦', en: (n) => `${n} gathers power!`, th: (n) => `${n} กำลังรวบรวมพลัง!` },
};
function foePlan(foe, p) {
  const real = enemyAct(foe, p);
  const honest = Math.random() < (foe.kind === 'monster' ? INTENT_TELL.monster : INTENT_TELL.other);
  const others = ['attack', 'defend', 'counter', 'skill'].filter((a) => a !== real);
  return { real, shown: honest ? real : pick(others) };
}
const intentHtml = (plan, foe) => { if (!plan) return ''; const t = INTENT_TEXT[plan.shown]; return `<p class="intent intent-${plan.shown}"><b>${t.icon}</b> ${esc(LANG === 'th' ? t.th(foe.name) : t.en(foe.name))}</p>`; };
document.head.insertAdjacentHTML('beforeend', `<style>
.bcap .intent { margin: 4px auto 2px; display: inline-block; padding: 4px 12px; font-size: 15px; color: #fff4dc; background: rgba(5, 6, 12, .6); border: 2px solid #4a5ab0; }
.bcap .intent b { margin-right: 4px; } .bcap .intent-attack { border-color: #e43b44; } .bcap .intent-defend { border-color: #8b9bb4; } .bcap .intent-counter { border-color: #f8c840; } .bcap .intent-skill { border-color: #b55088; }
</style>`);
'''
a = "function enemyAct(e, foe) {"
assert s.count(a) == 1
s = s.replace(a, helper.lstrip() + a, 1)

# the battle keeps a plan for the coming round (not in a duel between two real players: they choose for themselves)
a = "    let round = 0;\n    let ended = false, first = true;"
assert s.count(a) == 1
s = s.replace(a, "    let round = 0;\n    const tells = !(foe.kind === 'pvp' && foe.seat != null);\n    let plan = tells ? foePlan(foe, p) : null;\n    let ended = false, first = true;", 1)

# show the tell under the caption (and drop "your foe chooses at the same time")
a = "<div class=\"bcap\"><p class=\"now\">${news[0] || 'Choose your move. Your foe chooses at the same time.'}</p>"
assert s.count(a) == 1
s = s.replace(a, "<div class=\"bcap\"><p class=\"now\">${news[0] || (plan ? (LANG === 'th' ? 'อ่านท่าทีของศัตรู แล้วเลือกท่าของคุณ' : 'Read your foe, then choose your move.') : 'Choose your move. Your foe chooses at the same time.')}</p>${!ended && plan ? intentHtml(plan, foe) : ''}", 1)

# the round uses the planned move; a feint is revealed, then the next plan is made
a = "      if (!ea) ea = enemyAct(foe, p);\n      resolveRound(p, a, foe, ea, (t) => lines.push(t));"
assert s.count(a) == 1
s = s.replace(a, """      if (!ea) {
        if (plan) { ea = plan.real; if (plan.shown !== plan.real) lines.push(LANG === 'th' ? `<b>หลอกล่อ!</b> ${esc(foe.name)} แค่แกล้งทำ` : `<b>A feint!</b> The ${esc(foe.name)} was bluffing.`); }
        else ea = enemyAct(foe, p);
      }
      resolveRound(p, a, foe, ea, (t) => lines.push(t));
      if (tells) plan = foePlan(foe, p);""", 1)

open(f, 'w', encoding='utf8', newline='').write(s)
print('intent tells applied')
