/*ZH-BEGIN*/
// ---------------------------------------------------------------- 中文: the whole game in Simplified Chinese
// Built by tools/patches/zh/apply_zh.py from the .tsv files next to it (edit those, then re-run the script).
// Text is swapped as it appears on screen, like the Thai layer above, but it also covers the chronicle,
// battle lines, story scenes and messages from the game server. ZH holds whole strings; ZH_PAT holds
// strings with changing parts ({0}, {1}…), which are themselves translated when they are known names.
const ZH = /*ZH_DICT*/{};
const ZH_PAT = /*ZH_PAT*/[];
const ZH_UP = {};
for (const k of Object.keys(ZH)) { const u = k.toUpperCase(); if (u !== k && !(u in ZH)) ZH_UP[u] = ZH[k]; }
const ZH_RX = ZH_PAT.map(([en, zh]) => [new RegExp('^' + en.split(/\{\d+\}/).map((s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('([\\s\\S]*?)') + '$'), zh, en.replace(/\{\d+\}/g, '').length]).sort((a, b) => b[2] - a[2]);
const ZH_CACHE = new Map();
const ZH_MISS = new Set(); // text that had no translation (see it with ?zhdebug=1 → window.ZH_MISS)
const ZH_HAS = (k) => Object.prototype.hasOwnProperty.call(ZH, k);
function zhLookup(k, depth) {
  if (ZH_HAS(k)) return ZH[k];
  if (k in ZH_UP && k === k.toUpperCase()) return ZH_UP[k];
  for (const [rx, zh] of ZH_RX) {
    const m = rx.exec(k);
    if (m) return zh.replace(/\{(\d+)\}/g, (_, i) => { const v = m[+i + 1] ?? ''; const t = depth < 3 && /[A-Za-z]/.test(v) ? zhText(v.trim(), depth + 1) : null; return t == null ? v : v.replace(v.trim(), t); });
  }
  return null;
}
function zhText(k, depth = 0) {
  if (!k || !/[A-Za-z]/.test(k)) return null;
  if (ZH_CACHE.has(k)) return ZH_CACHE.get(k);
  let out = zhLookup(k, depth);
  if (out == null) { // an icon, number or bracket around a known phrase: "⚔️ Attack", "Potion ×2", "(Jinxed)"
    const m = /^([^A-Za-z]*)([\s\S]*?)([^A-Za-z]*)$/.exec(k);
    if (m && (m[1] || m[3]) && m[2]) { const t = zhLookup(m[2], depth); if (t != null) out = m[1] + t + m[3]; }
  }
  if (out == null && depth < 3) { // a list of known phrases: "Rain · Night", "ATK +1, DEF +1"
    for (const sep of [' · ', ' — ', ' | ', ', ', ' / ', ': ']) {
      if (!k.includes(sep)) continue;
      const parts = k.split(sep); let hit = 0;
      const tr = parts.map((p) => { const t = zhText(p.trim(), depth + 1); if (t != null) hit++; return t == null ? p : t; });
      if (hit && tr.every((p) => !/[A-Za-z]{4,}/.test(p) || p.length < 24)) { out = tr.join(sep === ', ' ? '，' : sep === ': ' ? '：' : sep); break; }
    }
  }
  if (out == null && depth === 0 && /[A-Za-z]{3,}/.test(k)) ZH_MISS.add(k);
  if (ZH_CACHE.size < 6000) ZH_CACHE.set(k, out);
  return out;
}
const ZH_SKIP = 'script, style, .npclog, .chatbox, .emote.chat, input, textarea, [data-nozh]';
function zhNode(n) {
  const raw = n.nodeValue; if (!raw || !/[A-Za-z]/.test(raw)) return;
  const k = raw.trim().replace(/\s+/g, ' '); if (!k || k.length > 700) return;
  const t = zhText(k); if (t == null || t === k) return;
  const lead = /^\s/.test(raw) && /^[A-Za-z0-9]/.test(t) ? ' ' : '', tail = /\s$/.test(raw) && /[A-Za-z0-9]$/.test(t) ? ' ' : '';
  n.nodeValue = lead + t + tail;
}
function zhAttrs(el) {
  for (const a of ['placeholder', 'data-tip', 'title', 'aria-label', 'data-label']) {
    const v = el.getAttribute && el.getAttribute(a); if (!v || !/[A-Za-z]/.test(v)) continue;
    const t = zhText(v.trim()); if (t != null && t !== v) el.setAttribute(a, t);
  }
}
function zhTree(root) {
  if (!root) return;
  if (root.nodeType === 3) { if (!(root.parentElement && root.parentElement.closest(ZH_SKIP))) zhNode(root); return; }
  if (root.nodeType !== 1 || root.closest?.(ZH_SKIP)) return;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement && n.parentElement.closest(ZH_SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  const list = []; while (w.nextNode()) list.push(w.currentNode);
  list.forEach(zhNode);
  zhAttrs(root); root.querySelectorAll?.('[placeholder], [data-tip], [title], [aria-label], [data-label]').forEach(zhAttrs);
}
if (LANG === 'zh') {
  document.documentElement.lang = 'zh-CN';
  try { if (new URLSearchParams(location.search).has('zhdebug')) window.ZH_MISS = ZH_MISS; } catch {}
  const go = () => {
    zhTree(document.body);
    new MutationObserver((ms) => { for (const m of ms) { if (m.type === 'characterData') zhTree(m.target); else if (m.type === 'attributes') zhAttrs(m.target); else m.addedNodes.forEach(zhTree); } })
      .observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['placeholder', 'data-tip', 'title', 'aria-label', 'data-label'] });
  };
  if (document.body) go(); else addEventListener('DOMContentLoaded', go);
  // text painted on canvases (town signs on the 3D map)
  try { const P = CanvasRenderingContext2D.prototype; for (const fn of ['fillText', 'strokeText']) { const o = P[fn]; P[fn] = function (t, ...a) { return o.call(this, typeof t === 'string' ? (zhText(t.trim()) ?? t) : t, ...a); }; } } catch {}
  for (const fn of ['alert', 'confirm', 'prompt']) { const o = window[fn]; window[fn] = (t, ...a) => o.call(window, typeof t === 'string' ? (zhText(t.trim()) ?? t) : t, ...a); }
}
// the tutorial tips in Chinese (picked when the game is in Chinese)
const TIPS_ZH = {
  goal: ['你的目标', '卡尔多利亚受到了诅咒。踏上道路、不断变强、解放城镇，并击败<b>卡登扎</b>四次，开启王冠堡地下的迷宫。本章结束时，<b>⭐ 声望</b>最高的玩家赢得王冠：攻入皇宫、解放城镇、击败卡登扎、通关迷宫、完成任务、赢得挑战都能获得声望。每 1,000 钱币也算 1 点。'],
  sheet: ["你的角色", "<b>生命</b>是你在战斗中的血量。<b>理智</b>代表你的神志：低于 0 就开始透支，降得太低就会成为堕落者。<b>钱币</b>用来购物，也决定胜负。你的特长是名字下方的 ✦ 一行。<b>点击头像</b>可以在衣橱里更换皮肤。"],
  villains: ["游荡的恶徒", "三只带粉色光芒的怪物在地图上游荡，每个回合结束后移动一格。<b>停在它所在的格子上就必须与它战斗</b>，而且无法从它身边穿过。击败它报酬丰厚；几回合后它会回来。"],
  roll: ["你的回合", "按下<b>掷骰并移动</b>。你必须走满骰子点数的格数，方向随意，途中可以转弯，但不能重复走同一格（只有游荡的恶徒会让你提前停下）。<b>只有你停下的格子才会触发效果</b>，所以想好要停在哪里。"],
  fork: ["选择去处", "<b>发光的格子</b>是你能到达的地方，地图其余部分会变暗。走进<b>水域</b>要消耗 2 点，<b>深水</b>无法通过。<b>点击一个格子</b>即可走过去。"],
  battle: ['战斗', '战斗按回合进行：一方<b>进攻</b>，另一方<b>防守</b>，然后交换。<br>进攻时：<b>攻击</b>（让指针停在方框内可打出<b>会心一击</b>）、<b>重击</b>（沉重的一击，但会被反击弹回）、<b>魔法</b>（你的战斗法术）或<b>逃跑</b>。你的职业<b>技能</b>在“攻击”下方；它可能失败，失败则本回合作废。<br>防守时：先<b>观察敌人的意图</b>。<b>防御</b>使普通攻击减半，<b>反击</b>把重击弹回去，<b>魔防</b>抵挡魔法，<b>认输</b>会直接判负。药水和场地法术只能在地图上使用。'],
  villain: ['恶徒挡住了去路', '它比普通怪物更强。生命低时就防御，用技能治疗，必要时喝一瓶药水。'],
  reap: ['收割还是释放', '<b>收割</b>拿走全部钱币。<b>释放</b>只拿一半，但会提高你的理智。理智偏低时就选释放。'],
  levelup: ['升级', '你获得了属性点。每 1 点可换<b>+10 生命</b>，或让其他属性<b>+1</b>。生命和防御让你活下来；攻击（魔法职业则是智力）让你打得更疼。加错了可以按 −1 收回。'],
  toll: ['你的理智在下降', '战斗、陷阱和交易都会消磨你的神志。低于 <b>60</b> 时你处于<b>动摇</b>状态（攻击 +1，但更容易误判敌人）；低于 <b>30</b> 为<b>崩溃边缘</b>（攻击 +2，敌人的意图很难看清）；低于 <b>0</b> 就在透支，到达下限后开始堕落倒计时。可以在王冠堡的<b>礼拜堂</b>、酒馆最好的房间提高理智，或在战斗后选择<b>释放</b>。'],
  knockout: ['被击倒', '你在王冠堡的礼拜堂醒来，只剩一半生命，理智也降低了，并且要跳过下一回合。'],
  "space-capital": ["王冠堡", "安全的首都，位于地图中央，占 19 个格子。停在其中任意一格即可使用商人、工坊、<b>公会大厅</b>、酒馆、礼拜堂（恢复理智）和银行。在这里<b>攻入皇宫</b>即可开启本章。"],
  "space-town": ["城镇", "一座城镇占 7 个格子：中间的<b>广场</b>和周围的六个格子（道具店、装备店、魔法店、<b>工坊</b>、<b>公会大厅</b>和旅馆）。<b>城镇守护者</b>占据着广场：击败它，城镇就归你，每回合为你带来钱币，其他人停在你的广场上要付过路费（或用石头剪刀布赌一把）。城镇格子是安全的，不会发生战斗。"],
  'space-event': ['事件', '路上发生了一些事：或好或坏，由不得你。'],
  "space-chest": ["宝箱", "免费的钱币！<b>上锁的宝箱</b>是单独的格子，里面的东西更多，但需要开锁器。"],
  'space-trap': ['陷阱', '陷阱会让你枯萎（每回合失去生命）、厄运（移动变短）或损失理智。圣水可以解除。'],
  'space-stage': ['舞台', '下注钱币与舞台冠军战斗，获胜则赌注翻倍；也可以登台表演小游戏赚取赏钱。'],
  'space-item': ['道具店', '药水、香草和实用工具。在你的回合点击角色面板上的道具即可使用。'],
  'space-equip': ['装备店', '武器、护甲和饰品各自提升你的属性。旧装备可半价回收。'],
  'space-magic': ['魔法店', '<b>战斗魔法</b>在战斗中施放；<b>场地魔法</b>在地图上从角色面板使用。每个法术只能用一次。'],
  'space-hotel': ['旅馆', '付钱休息，恢复生命。'],
  'space-oasis': ['灼日绿洲', '沙漠小镇。当<b>仙人掌之王</b>特别活动开启时，它就在这里等着：击败它可获得一大笔钱、+4 声望和 Plantstism 仙人掌皮肤。它沉睡时，绿洲会为你疗伤。'],
  'space-chaos': ['混沌宝箱', '可能是一笔财富，也可能咬你一口。觉得自己走运再打开。'],
  'space-roulette': ['魔法轮盘', '转动轮盘获得随机效果。大多数结果都是好事。'],
  occupation: ['本章已经开始', '卡登扎占领了最远的城镇，她的仆从占据着其余城镇。<b>解放城镇</b>获得收入，并<b>击败卡登扎四次</b>开启迷宫。这就是你需要知道的一切。祝你好运！'],
  "space-battle": ["荒野", "一片开阔的土地。停在这里会触发遭遇：怪物（45%）、事件或旅人（35%）、陷阱（15%）或什么也没有（5%）。地形也有影响：<b>毒沼</b>会让你中毒，<b>熔岩</b>会让你灼伤，<b>雪地</b>会让下次掷骰少 2 格，<b>地牢</b>里的怪物更强。在平原、森林、高地或水域上，你还可能采集到材料。"],
  "space-workshop": ["工坊", "用你的<b>8 种制作职业</b>制作物品，出售你做的货物（市场税 12%，高品质可卖 1.5 倍价钱），并<b>修理</b>在战斗中磨损的装备。简单的配方用百分比判定；难的配方要用<b>计时框</b>：把指针停在框内，停在中间亮处（<b>完美</b>）能提高高品质的几率。制作失败会损失一半材料。"],
  "space-guild": ["公会大厅", "你的<b>11 种生活职业</b>各自升级。在这里免费接取<b>公会执照</b>任务（一次一个）：没有执照的职业最高只能到 5 级，只能做基础配方。有执照的职业可以获得从新手到宗师的段位。<b>精通</b> = 职业等级 × 2 + 工具 + 段位：精通越高，采集越好，制作越稳。"],
  "space-resource": ["资源点", "丰富的采集点。在这里采集<b>代替</b>探索这个格子：可获得大量普通材料；如果你拥有该职业的公会执照，也可以选一份稀有材料。"],
  "space-camp": ["营地", "免费休息：恢复一些生命，理智 +5。"],
  "space-lootbox": ["魔法宝盒", "随机获得一张法术卷轴，或让你的某项属性短暂提升。"],
  "space-locked": ["上锁的宝箱", "宝藏更多，但需要<b>开锁器</b>。道具店有卖，铁匠也能打造。"],
  "space-boss": ["首领巢穴", "这里住着一只强大的怪物。获胜可得双倍奖励和 +2 声望；它会在 5 回合后回来。你可以退开，也可以呼叫朋友帮忙。"],
  "space-portal": ["传送门", "穿过它就能到达地图另一端的另一个传送门。其中一个通往<b>地牢</b>，那里的怪物更强。"],
  gather: ["生活职业", "你采集到了材料。<b>植物学家</b>在平原和森林采集，<b>矿工</b>在高地，<b>渔夫</b>在水域。材料会放在你的角色面板上；到<b>工坊</b>把它们做成道具、装备和货物。"],
  pvp: ["挑战", "与另一名玩家一对一对决。双方轮流进攻和防守。进攻时<b>让指针停在框内即可打出会心一击</b>；对手在自己的回合也有同样的机会。胜者拿走败者 10% 的钱币。"],
  wear: ["装备磨损", "每场战斗都会磨损你的武器和护甲。磨损殆尽后，它们不再提供属性，直到你在工坊<b>修理</b>。"],

};
/*ZH-END*/
