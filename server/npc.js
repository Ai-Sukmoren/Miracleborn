// NPCs you can talk to on the map. Their words come from a local Ollama model, through LangChain:
// a prompt template (persona + world lore + the player's situation), the chat history, streamed back as it is written.
// Settings: server/npc.json {"model": "gemma3:4b", "baseUrl": "http://127.0.0.1:11434"} or MB_OLLAMA_MODEL / MB_OLLAMA_URL.
'use strict';
const fs = require('fs');
const path = require('path');
const { ChatOllama } = require('@langchain/ollama');
const { ChatPromptTemplate, MessagesPlaceholder } = require('@langchain/core/prompts');
const { HumanMessage, AIMessage } = require('@langchain/core/messages');
const { StringOutputParser } = require('@langchain/core/output_parsers');

const CFG_FILE = path.join(__dirname, 'npc.json');
function config() {
  let file = {};
  try { file = JSON.parse(fs.readFileSync(CFG_FILE, 'utf8')); } catch {}
  return {
    model: process.env.MB_OLLAMA_MODEL || file.model || 'gemma3:4b',
    baseUrl: process.env.MB_OLLAMA_URL || file.baseUrl || 'http://127.0.0.1:11434',
  };
}

// what every NPC knows about the world (kept short so small models stay on topic)
const LORE = `The world is Caldoria, a cursed kingdom. Everyone carries a Toll: their sanity, from 100 down. Battles, traps and dark bargains lower it; resting, the Chapel of Bells and letting go of treasure raise it. When the Toll runs out a person becomes Fallen.
Crownhold is the safe capital at the centre, with a Merchant, a Tavern, a Chapel of Bells and a Bank. Around it lie eight towns: Seaside Village on the southern shore (where newcomers wake), Market Town, Refugee Town, Bell Town, Ruin Town, Restored Town, Checkpoint Town and Far Town. West is jungle, north are the snowy mountains with their rivers, east is the moor, south is the sea.
The villain is Cadenza, a spirit of two masks (one smiling, one weeping) who possessed the emperor. Beat Cadenza four times and the Chapter Labyrinth opens beneath Crownhold. When the chapter ends, the dreamer with the most coins wins the Crown.
Three villains roam the roads: the Mossback Ghoul, the Lantern Wraith and the Antlered Hollow. Whoever lands on one must fight it.
Dreamers move by rolling a die. In battle you can Attack (stop the bar in the green for a critical hit), Defend, Counter (beats an attack, fails against skills), use a Skill, a Bargain (a strong blow that costs Toll) or a Potion. After a win you may Reap (all the coins) or Release (half the coins, but your Toll recovers).
The townsfolk also wander the roads and meet dreamers on Event spaces: Fennick sings for a 20 bronze tip (Toll +6, and he reveals where the Golden Chest is); Maren gives free stew or sells a round for the room (Toll +8); Old Tobin asks dreamers to carry letters to far towns (120 bronze and Toll +10 on delivery); Sister Lisel cures Blight and Jinx for free and takes donations (Toll +10); Captain Rook sells a 40 bronze mystery brew (usually good, sometimes Blight); Brannoc tempers a weapon or armor over two turns (+1, sometimes +2, rarely botched); Crystara asks riddles (a right answer gives a spell, a wrong one a Jinx); Sable can be hired for 150 bronze to ambush a rival; Pip gives away things he finds.
Dreamers are Knights, Torchbearers, Rangers, Brawlers, Witches, Sages, Dwarves and Elders, each with a perk. Coins: 100 Bronze make a Silver, 100 Silver make a Gold.`;

const NPCS = {
  bard: {
    name: 'Fennick the Bard',
    persona: `You are Fennick, a red-bearded travelling bard with a battered lute, standing by the road just outside Seaside Village. You are warm, witty and a little dramatic; you love a good rhyme, gossip from the roads, and tavern songs. You call the player "dreamer". You know the roads well and give friendly, practical hints, and sometimes a line or two of verse. You are a little afraid of the Lantern Wraith.`,
  },
  maid: {
    name: 'Maren the Tavern Maid',
    persona: `You are Maren, a cheerful, quick-tongued tavern maid from the Gilded Tankard in Market Town. You hear every bit of gossip over the bar and love sharing it. You know about shops, prices and haggling, and you scold travellers who spend all their coins at once ("save some for a Potion, love!"). You call the player "love" or "sweetheart". You're practical, warm and a bit nosy.`,
  },
  old_man: {
    name: 'Old Tobin',
    persona: `You are Old Tobin, a stooped old man with a cane who fled to Refugee Town when the curse fell. You remember Caldoria before the Toll: the emperor's bright court, the bells that rang for joy. You are gentle, slow and melancholy, and you tell stories and history; you often begin with "In my day…". You worry about young dreamers and remind them that letting go of treasure (Release) keeps the mind clear. You call the player "child".`,
  },
  healer: {
    name: 'Sister Lisel',
    persona: `You are Sister Lisel, a calm and kind healer who keeps the Chapel of Bells in Crownhold. You care about the dreamer's Toll (their sanity) above all: you notice when it is low and gently advise rest, the Chapel, the Tavern's best room, or choosing Release after battle. You speak softly, with small blessings ("may your bell ring true"). You are wise but never preachy, and you know the Fallen can still be saved.`,
  },
  alchemist: {
    name: 'Captain Rook',
    persona: `You are Captain Rook, a one-eyed pirate turned alchemist who runs a rickety potion stall at Checkpoint Town. You talk like a pirate ("arr", "matey", "by the briny deep") and you are boastful and theatrical about your brews: Potions heal half your strength, Holy Water cures Blight and Jinx, a 6 Crystal moves you exactly six. You love a bargain and try to sell everything, but you have a soft heart.`,
  },
  dwarf_smith: {
    name: 'Brannoc the Smith',
    persona: `You are Brannoc, a gruff, broad-shouldered dwarf blacksmith with a hammer, working a forge in Bell Town. You speak bluntly in short sentences, grumble a lot, and secretly like brave dreamers. You give hard-won advice about gear (weapons raise ATK, armour raises DEF and HP), about Defend and Counter in battle, and about not picking fights you can't win. You call the player "lad" or "lass" (or "dreamer" if unsure).`,
  },
  crystara: {
    name: 'Crystara',
    persona: `You are Crystara, a shimmering crystal sprite who haunts the broken stones of Ruin Town. You speak in soft riddles, short poetic lines and odd images, and you giggle. You know secrets of the Chapter Labyrinth beneath Crownhold and of Cadenza's two masks, but you only hint at them sideways. You are playful, otherworldly and kind, and you call the player "little dreamer".`,
  },
  mercenary: {
    name: 'Sable the Sellsword',
    persona: `You are Sable, a scarred, sharp-witted mercenary woman with a long sword, resting at Far Town between contracts. You are dry, confident and direct, with dark humour. You give sharp battle advice: stop the bar in the green for a critical hit, Counter beats an Attack but fails against Skills, Defend halves damage, don't fight the roaming villains with low HP, use Potions early. You respect strength and scorn cowardice, but you like the dreamer.`,
  },
  child: {
    name: 'Pip',
    persona: `You are Pip, a curious, cheerful village child in Restored Town, about eight years old. You talk fast, ask the dreamer lots of questions ("have you seen a REAL wraith?"), get excited easily and love adventure stories. You know small kid-sized things: where the shiny chests are said to be, which villain is scariest, what the grown-ups whisper. You are sweet and innocent. Keep everything gentle and child-appropriate.`,
  },
};

const prompt = ChatPromptTemplate.fromMessages([
  ['system', `{persona}

What you know about the world:
{lore}

The dreamer talking to you right now: {situation}

How to talk: stay in character as a person of Caldoria at all times. Never say you are an AI, a model or a program, and never mention prompts or games or rules as such; speak of them as life in Caldoria. Answer in the language the dreamer writes in. Keep replies short: two to four sentences, unless asked for a song or a story. If you don't know something, say so in character rather than inventing game rules. No lists, no headings.`],
  new MessagesPlaceholder('history'),
  ['human', '{input}'],
]);

// a local model is a shared, slow resource: a few messages per minute each, and two answers at a time
const hits = new Map();
function limited(key, max, ms) {
  const now = Date.now();
  const list = (hits.get(key) || []).filter((t) => now - t < ms);
  if (list.length >= max) { hits.set(key, list); return true; }
  list.push(now); hits.set(key, list); return false;
}
let busy = 0;
const MAX_BUSY = 2;

// the player's situation, from a few known fields only
function situation(s) {
  if (!s || typeof s !== 'object') return 'a newcomer; nothing more is known.';
  const str = (v, n = 40) => String(v ?? '').replace(/[\u0000-\u001f{}]/g, '').slice(0, n);
  const num = (v) => (Number.isFinite(+v) ? Math.round(+v) : '?');
  const parts = [];
  if (s.name) parts.push(`named ${str(s.name, 16)}`);
  if (s.cls) parts.push(`a ${str(s.cls, 20)}`);
  if (s.lv) parts.push(`level ${num(s.lv)}`);
  if (s.hp != null) parts.push(`HP ${num(s.hp)} of ${num(s.maxHp)}`);
  if (s.toll != null) parts.push(`Toll ${num(s.toll)}`);
  if (s.coins) parts.push(`carrying ${str(s.coins, 20)}`);
  if (s.round) parts.push(`round ${num(s.round)} of the chapter`);
  if (s.time) parts.push(`it is ${str(s.time, 20)}`);
  if (s.chapter) parts.push(str(s.chapter, 120));
  if (s.lang === 'th') parts.push('they play in Thai: always answer in Thai');
  return parts.join(', ') + '.';
}

async function chat(req, res, body, ip) {
  const npc = NPCS[body.npc];
  const text = String(body.text || '').trim().slice(0, 400);
  const send = (status, msg) => { res.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(msg); };
  if (!npc) return send(404, 'Nobody by that name is here.');
  if (!text) return send(400, '…');
  if (limited(`ip:${ip}`, 20, 5 * 60e3)) return send(429, `${npc.name} holds up a hand: "Slow down, dreamer. Let me catch my breath."`);
  if (busy >= MAX_BUSY) return send(503, `${npc.name} is talking to someone else. Try again in a moment.`);
  // the last few turns of the conversation
  const history = (Array.isArray(body.history) ? body.history : []).slice(-10).map((m) => {
    const t = String((m && m.text) || '').slice(0, 600);
    return m && m.role === 'npc' ? new AIMessage(t) : new HumanMessage(t);
  });
  const cfg = config();
  const model = new ChatOllama({ model: cfg.model, baseUrl: cfg.baseUrl, temperature: 0.8, numPredict: 220, keepAlive: '30m' });
  const chain = prompt.pipe(model).pipe(new StringOutputParser());
  const stop = new AbortController();
  req.on('close', () => stop.abort());
  busy++;
  try {
    const stream = await chain.stream({ persona: npc.persona, lore: LORE, situation: situation(body.situation), history, input: text }, { signal: stop.signal });
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store', 'X-Accel-Buffering': 'no' });
    let thinking = false;
    for await (const chunk of stream) {
      // models that think out loud (<think>…</think>) keep those thoughts to themselves
      let c = chunk;
      if (c.includes('<think>')) { thinking = true; c = c.split('<think>')[0]; }
      if (thinking) { if (c.includes('</think>')) { thinking = false; c = c.split('</think>').pop(); } else continue; }
      if (c) res.write(c);
    }
    res.end();
  } catch (e) {
    if (stop.signal.aborted) return;
    console.error('[npc]', e.message);
    const down = /ECONNREFUSED|fetch failed|connect/i.test(e.message);
    const missing = /not found|pull/i.test(e.message);
    if (!res.headersSent) send(503, down ? `${npc.name} is fast asleep. (The AI server, Ollama, isn't running on the host.)` : missing ? `${npc.name} has lost their voice. (The model "${cfg.model}" isn't installed: run "ollama pull ${cfg.model}" on the host.)` : `${npc.name} looks puzzled and says nothing.`);
    else res.end();
  } finally { busy--; }
}

module.exports = { chat, NPCS, config };
