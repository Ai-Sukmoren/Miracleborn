# Toll pass (game-design skill, 5-Component Filter: Motivation + Clarity).
# Before: Toll did nothing between 100 and 0, so players had no reason to watch it ("I don't care").
# After: sanity states. Lower Toll hits harder (ATK) but blurs your read of the foe (intent tells lie more often).
#
# NUMBERS (posture B: starting values, not sourced):
#   Steady >= 60 | Frayed 30-59: ATK +1, tells -0.15 honest | Breaking 1-29: ATK +2, tells -0.30 honest | Borrowing <= 0: unchanged rules.
#   Test: 5 human playtests of a 30-round game.
#   Pass: at least half the players reach Frayed at least once, and someone chooses a Bargain *because* of the ATK bonus.
#   Fail and move: nobody drops below 60 -> make losses bigger (Bargain 12 -> 15) or thresholds higher (60 -> 70);
#   players sit at Breaking for the ATK and never recover -> lower Breaking's ATK to +1.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'TOLL_STATES' in s:
    raise SystemExit('already applied')

helper = r'''// ---------------------------------------------------------------- sanity states (see tools/patches/apply_toll_states.py)
const TOLL_STATES = [
  { key: 'steady', min: 60, atk: 0, blur: 0, en: 'Steady', th: 'มั่นคง', color: '#9fd6ff', note: { en: 'Your mind is clear.', th: 'จิตใจแจ่มใส' } },
  { key: 'frayed', min: 30, atk: 1, blur: 0.15, en: 'Frayed', th: 'หวั่นไหว', color: '#f8c840', note: { en: 'ATK +1, but you misread foes more often.', th: 'ATK +1 แต่อ่านท่าทีศัตรูผิดบ่อยขึ้น' } },
  { key: 'breaking', min: 1, atk: 2, blur: 0.3, en: 'Breaking', th: 'ใกล้แตกสลาย', color: '#f77622', note: { en: 'ATK +2, but foes are hard to read.', th: 'ATK +2 แต่อ่านท่าทีศัตรูได้ยาก' } },
  { key: 'borrowing', min: -Infinity, atk: 2, blur: 0.3, en: 'Borrowing', th: 'ติดหนี้สติ', color: '#e43b44', note: { en: 'Below zero: −1 Toll a turn. At the floor a countdown starts, then you Fall.', th: 'ต่ำกว่าศูนย์: เสียสติ 1 ต่อเทิร์น ถึงพื้นจะเริ่มนับถอยหลัง แล้วกลายเป็นผู้ร่วงหล่น' } },
];
const tollState = (p) => (p && p.toll != null && !p.fallen ? TOLL_STATES.find((t) => p.toll >= t.min) : null);
'''
a = "function bar(label, cls, val, max, text) {"
assert s.count(a) == 1
s = s.replace(a, helper + a, 1)

# ATK follows the state (players and rivals; monsters have no Toll)
a = "  if (p.forge && p.forge[stat]) v += p.forge[stat]; // Brannoc's tempering\n"
assert s.count(a) == 1
s = s.replace(a, a + "  if (stat === 'atk') { const ts = tollState(p); if (ts) v += ts.atk; } // sanity states: a fraying mind hits harder\n", 1)

# the Toll bar: the state's name, its colour, and markers at 60 and 30
a = "      ${bar('Toll', 'toll' + (p.toll < 0 ? ' debt' : ''), Math.max(0, p.toll), 100, `${p.toll}`)}"
assert s.count(a) == 1
s = s.replace(a, "      ${(() => { const ts = tollState(p); return bar('Toll', 'toll tollmarks' + (p.toll < 0 ? ' debt' : ''), Math.max(0, p.toll), 100, `${p.toll}`) + (ts ? `<p class=\"tollstate\" style=\"--tc:${ts.color}\" title=\"${esc(LANG === 'th' ? ts.note.th : ts.note.en)}\"><b>${esc(LANG === 'th' ? ts.th : ts.en)}</b> · ${esc(LANG === 'th' ? ts.note.th : ts.note.en)}${p.countdown > 0 ? ` <em>⏳ ${LANG === 'th' ? 'นับถอยหลัง' : 'Countdown'} ${p.countdown}</em>` : ''}</p>` : ''); })()}", 1)

# the tells: a fraying mind reads foes worse (only the person whose turn it is; AI players don't read tells)
a = "  const honest = Math.random() < (foe.kind === 'monster' ? INTENT_TELL.monster : INTENT_TELL.other);"
assert s.count(a) == 1
s = s.replace(a, "  const blur = (tollState(p) || { blur: 0 }).blur;\n  const honest = Math.random() < (foe.kind === 'monster' ? INTENT_TELL.monster : INTENT_TELL.other) - blur;", 1)
# ... and the battle says so, under the tell
a = "const intentHtml = (plan, foe) => { if (!plan) return ''; const t = INTENT_TEXT[plan.shown]; return `<p class=\"intent intent-${plan.shown}\"><b>${t.icon}</b> ${esc(LANG === 'th' ? t.th(foe.name) : t.en(foe.name))}</p>`; };"
assert s.count(a) == 1
s = s.replace(a, "const intentHtml = (plan, foe, p) => { if (!plan) return ''; const t = INTENT_TEXT[plan.shown]; const ts = tollState(p); const blurred = ts && ts.blur > 0; return `<p class=\"intent intent-${plan.shown}${blurred ? ' blurred' : ''}\"><b>${t.icon}</b> ${esc(LANG === 'th' ? t.th(foe.name) : t.en(foe.name))}${blurred ? `<small>${LANG === 'th' ? `สติ${esc(ts.th)}: ท่าทีอาจหลอกตา` : `Your mind is ${esc(ts.en.toLowerCase())}: this may be wrong`}</small>` : ''}</p>`; };", 1)
a = "${!ended && plan ? intentHtml(plan, foe) : ''}"
assert s.count(a) == 1
s = s.replace(a, "${!ended && plan ? intentHtml(plan, foe, p) : ''}", 1)

# styles
a = ".bcap .intent b { margin-right: 4px; }"
assert s.count(a) == 1
s = s.replace(a, ".bcap .intent small { display: block; font-size: 12px; color: #f8c840; } .bcap .intent.blurred { filter: blur(.3px); border-style: dashed; }\n#sheet .tollmarks { background-image: linear-gradient(90deg, transparent calc(30% - 1px), rgba(255,255,255,.55) calc(30% - 1px) 30%, transparent 30% calc(60% - 1px), rgba(255,255,255,.55) calc(60% - 1px) 60%, transparent 60%); }\n#sheet .tollstate { margin: -2px 0 6px; font-size: 12px; color: #c9d6ff; } #sheet .tollstate b { color: var(--tc); } #sheet .tollstate em { font-style: normal; color: #e43b44; font-weight: 700; }\n" + a, 1)

# the tip explains the states
a = "toll: ['Your Toll is dropping', 'Battles, traps and Bargains wear down your sanity."
assert s.count(a) == 1
s = s.replace(a, "toll: ['Your Toll is dropping', 'Battles, traps and Bargains wear down your sanity. Below <b>60</b> you are <b>Frayed</b> (ATK +1, but you misread foes more often); below <b>30</b>, <b>Breaking</b> (ATK +2, foes are hard to read); below <b>0</b> you are borrowing, and at the floor a countdown to Falling begins.", 1)

open(f, 'w', encoding='utf8', newline='').write(s)
print('toll states applied')
