# A "Practice the Stage acts" button in the main menu: play any mini-game, see the score and what it would earn. No rewards.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'practiceStage' in s:
    raise SystemExit('already applied')

fn = r'''// practice: any Stage act from the main menu, no rewards (also handy for testing the difficulty with friends)
async function practiceStage() {
  const th = LANG === 'th';
  let kind = await ask({ local: true, kicker: th ? 'ฝึกซ้อม' : 'Practice', title: th ? '🎭 ฝึกการแสดงบนเวที' : '🎭 Practice the Stage acts',
    body: `<p class="hint">${th ? 'เล่นได้ไม่จำกัด ไม่ได้เหรียญตอนฝึก บนกระดาน การแสดงจะได้สูงสุด ' + coins.text(120) : 'Play as often as you like. Practice pays no coins; on the board an act pays up to ' + coins.text(120) + '.'}</p>`,
    choices: [...Object.entries(MG).map(([k, m]) => ({ label: `${m.icon} ${mgT(m)}`, sub: mgT(m.how), value: k })), { label: th ? 'เสร็จแล้ว' : 'Done', value: null }] });
  while (kind) {
    const score = await playMinigame(kind), r = mgReward(score), pct = Math.round(score * 100);
    if (score >= 0.6) Bell.win();
    const next = await ask({ local: true, kicker: th ? 'ฝึกซ้อม' : 'Practice', title: `${MG[kind].icon} ${th ? 'คะแนน' : 'Score'} ${pct}% ${score >= 0.99 ? '⭐⭐⭐' : score >= 0.6 ? '⭐⭐' : score > 0.2 ? '⭐' : ''}`,
      body: `<p>${th ? `บนกระดานจะได้ ${coins.text(r.coins)}${r.toll ? ' และสติ +5' : ''}` : `On the board this would earn ${coins.text(r.coins)}${r.toll ? ' and +5 Toll' : ''}.`}</p>`,
      choices: [{ label: th ? 'เล่นอีกครั้ง' : 'Play again', value: 'again', primary: true }, { label: th ? 'เลือกการแสดงอื่น' : 'Pick another act', value: 'pick' }, { label: th ? 'เสร็จแล้ว' : 'Done', value: null }] });
    if (next === 'pick') kind = await ask({ local: true, kicker: th ? 'ฝึกซ้อม' : 'Practice', title: th ? 'เลือกการแสดง' : 'Pick an act', choices: [...Object.entries(MG).map(([k, m]) => ({ label: `${m.icon} ${mgT(m)}`, value: k })), { label: th ? 'เสร็จแล้ว' : 'Done', value: null }] });
    else if (next !== 'again') kind = null;
  }
}
'''
a = "async function stage(p) {"
assert s.count(a) == 1
s = s.replace(a, fn + a, 1)

# the button, under "How to play in 6 pictures"
a = "<button type=\"button\" id=\"howto\">📖 How to play in 6 pictures</button>"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, a + "<button type=\"button\" id=\"practice\">${LANG === 'th' ? '🎭 ฝึกการแสดงบนเวที' : '🎭 Practice the Stage acts'}<small>${LANG === 'th' ? 'ลองเล่นมินิเกมทั้ง 3 แบบ' : 'Try the three mini-games'}</small></button>", 1)
a = "    v.querySelector('#howto')?.addEventListener('click', async () => { v.style.display = 'none'; await howTo(); v.style.display = ''; });"
assert s.count(a) == 1
s = s.replace(a, a + "\n    v.querySelector('#practice')?.addEventListener('click', async () => { v.style.display = 'none'; await practiceStage(); v.style.display = ''; });", 1)

open(f, 'w', encoding='utf8', newline='').write(s)
print('practice button applied')
