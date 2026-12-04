// Player accounts: sign in (or register) with a Gmail address and a 6-digit code sent by email. No passwords.
// Keeps each player's profile, record and a cloud copy of their solo game in server/data/accounts.json.
// Email goes out through Gmail's SMTP server with an app password (see README); no dependencies.
'use strict';
const fs = require('fs');
const path = require('path');
const tls = require('tls');
const crypto = require('crypto');

const DATA_DIR = path.join(__dirname, 'data');
const DB_FILE = path.join(DATA_DIR, 'accounts.json');
const MAIL_FILE = path.join(__dirname, 'mail.json');
const CODE_TTL = 10 * 60e3, CODE_TRIES = 5, SESSION_TTL = 90 * 24 * 3600e3;
const GMAIL = /^[a-z0-9](?:[a-z0-9.+_-]{0,62})@(gmail|googlemail)\.com$/;

// ---- storage: one JSON file, written atomically a moment after changes
let db = { users: {}, sessions: {} };
try { db = JSON.parse(fs.readFileSync(DB_FILE, 'utf8')); } catch {}
db.users ||= {}; db.sessions ||= {};
db.activity ||= {}; db.logins ||= []; // who was active on each day, and the last sign-ins (for the admin dashboard)
let saveTimer = null;
function persist() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    fs.mkdirSync(DATA_DIR, { recursive: true });
    const tmp = DB_FILE + '.tmp';
    fs.writeFileSync(tmp, JSON.stringify(db));
    fs.renameSync(tmp, DB_FILE);
  }, 400);
}
const sha = (s) => crypto.createHash('sha256').update(String(s)).digest('hex');

// ---- mail settings: server/mail.json {"user": "you@gmail.com", "pass": "16-letter app password"} or env vars
function mailConfig() {
  const env = { user: process.env.MB_GMAIL_USER, pass: process.env.MB_GMAIL_PASS };
  if (env.user && env.pass) return env;
  try { const c = JSON.parse(fs.readFileSync(MAIL_FILE, 'utf8')); if (c.user && c.pass && !/your-app-password/.test(c.pass)) return { user: c.user, pass: String(c.pass).replace(/\s+/g, '') }; } catch {}
  return null;
}

// a small SMTP client: TLS to smtp.gmail.com:465, AUTH LOGIN, one message
function sendMail({ user, pass }, to, subject, text, html) {
  const b64 = (s) => Buffer.from(s, 'utf8').toString('base64');
  const wrap = (s) => s.replace(/.{1,76}/g, '$&\r\n');
  const boundary = 'mb' + crypto.randomBytes(8).toString('hex');
  const msg = [
    `From: =?UTF-8?B?${b64('Kingdom of the Never Ending Toll')}?= <${user}>`, `To: <${to}>`,
    `Subject: =?UTF-8?B?${b64(subject)}?=`, `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@${user.split('@')[1]}>`, 'MIME-Version: 1.0',
    `Content-Type: multipart/alternative; boundary="${boundary}"`, '',
    `--${boundary}`, 'Content-Type: text/plain; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', wrap(b64(text)),
    `--${boundary}`, 'Content-Type: text/html; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', wrap(b64(html)),
    `--${boundary}--`, '',
  ].join('\r\n');
  const steps = [[null, 220], ['EHLO miracleborn.local', 250], ['AUTH LOGIN', 334], [b64(user), 334], [b64(pass), 235],
    [`MAIL FROM:<${user}>`, 250], [`RCPT TO:<${to}>`, 250], ['DATA', 354], [msg + '\r\n.', 250], ['QUIT', 221]];
  return new Promise((resolve, reject) => {
    let i = 0, buf = '', done = false;
    const fail = (e) => { if (!done) { done = true; sock.destroy(); reject(e); } };
    const sock = tls.connect(465, 'smtp.gmail.com', { servername: 'smtp.gmail.com' });
    sock.setTimeout(20000, () => fail(new Error('Gmail did not answer in time')));
    sock.on('error', fail);
    sock.on('data', (d) => {
      buf += d.toString('utf8');
      const lines = buf.split('\r\n'); buf = lines.pop();
      for (const line of lines) {
        if (line[3] === '-') continue; // more lines of the same reply follow
        const code = +line.slice(0, 3);
        if (code !== steps[i][1]) return fail(new Error(code === 535 ? 'Gmail refused the app password' : `Gmail said: ${line}`));
        i++;
        if (i >= steps.length) { done = true; sock.end(); return resolve(); }
        sock.write(steps[i][0] + '\r\n');
      }
    });
  });
}

// ---- rate limits: per address, per sender IP and overall, so nobody can use the server to spam
const hits = new Map();
function limited(key, max, windowMs) {
  const now = Date.now();
  const list = (hits.get(key) || []).filter((t) => now - t < windowMs);
  if (list.length >= max) { hits.set(key, list); return true; }
  list.push(now); hits.set(key, list);
  return false;
}
const codes = new Map(); // email -> { hash, exp, tries }

// ---- skins: a gacha on the main menu, paid with Bell Shards earned by playing. The server draws, so packs can't be faked.
// PROVISIONAL: prices, odds and shard rewards are a design proposal.
// cactus (rarity 3) is event-only: never in packs or Legendary rewards; it comes from beating the Cactus King (with Plantstism)
const SKIN_VARIANTS = { ember: 0, verdant: 0, frost: 1, shadow: 1, gilded: 2, cactus: 3 };
const SKINS = [];
const HEROES = 6; // Gladiator, Duelist, Bowman, Caster, Conjurer, Tinker
const OLD_HERO = { 6: 5, 7: 4 }; // the sheet had eight characters before: Dwarf -> Tinker, Elder -> Conjurer
for (let ch = 0; ch < HEROES; ch++) for (const [v, r] of Object.entries(SKIN_VARIANTS)) SKINS.push({ id: `${ch}_${v}`, ch, r });
const SKIN_PACKS = { normal: { price: 120, odds: [80, 18, 2], guarantee: 0 }, rare: { price: 300, odds: [50, 44, 6], guarantee: 1 }, legendary: { price: 800, odds: [20, 55, 25], guarantee: 2 } };
const DUPE_REFUND = [15, 40, 150];
const START_SHARDS = 300, GAME_SHARDS = 30, WIN_SHARDS = 30, VILLAIN_SHARDS = 10;
function wallet(u) {
  if (u.shards == null) u.shards = START_SHARDS; u.skins ||= {}; u.skinOf ||= {};
  // skins for characters that are gone go to the hero that replaced them; one already owned there turns into shards
  for (const id of Object.keys(u.skins)) {
    const [ch, v] = id.split('_');
    if (+ch < HEROES) continue;
    const to = `${OLD_HERO[+ch] ?? +ch % HEROES}_${v}`;
    if (u.skins[to]) u.shards += DUPE_REFUND[SKIN_VARIANTS[v]] || 0; else if (SKIN_VARIANTS[v] !== undefined) u.skins[to] = u.skins[id];
    delete u.skins[id];
  }
  for (const k of Object.keys(u.skinOf)) if (+k >= HEROES || !u.skins[u.skinOf[k]]) delete u.skinOf[k];
  return u;
}

// ---- progression: a daily login reward, three daily quests and a season track. PROVISIONAL: every number here.
const DAILY = [50, 60, 80, 100, 120, 150, 300]; // a 7-day streak, then it starts again
const QUESTS = [
  { id: 'win3', text: 'Win 3 battles', ev: 'battle', goal: 3, reward: 60 },
  { id: 'win6', text: 'Win 6 battles', ev: 'battle', goal: 6, reward: 100 },
  { id: 'crit2', text: 'Land 2 critical hits', ev: 'crit', goal: 2, reward: 30 },
  { id: 'crit5', text: 'Land 5 critical hits', ev: 'crit', goal: 5, reward: 60 },
  { id: 'pack1', text: 'Open a skin pack', ev: 'pack', goal: 1, reward: 40 },
  { id: 'pack3', text: 'Open 3 skin packs', ev: 'pack', goal: 3, reward: 90 },
  { id: 'game1', text: 'Finish a game', ev: 'game', goal: 1, reward: 80 },
  { id: 'villain1', text: 'Beat a roaming villain', ev: 'villain', goal: 1, reward: 80 },
];
const SEASON_XP = { battle: 10, crit: 3, villain: 30, game: 50, win: 50, pack: 15, quest: 40, daily: 20 };
const SEASON_MAX = 30, XP_PER_LEVEL = 200;
const dayOf = (ms) => new Date(ms).toISOString().slice(0, 10); // days turn at midnight UTC
// seasons follow the real calendar (meteorological, northern): spring Mar-May, summer Jun-Aug, autumn Sep-Nov, winter Dec-Feb.
// Each one is a fresh season track; it turns at midnight UTC on the 1st of Mar, Jun, Sep and Dec.
const SEASONS = [
  { key: 'winter', name: 'Season of Frost Bells', icon: '❄️' },
  { key: 'spring', name: 'Season of Blossoms', icon: '🌸' },
  { key: 'summer', name: 'Season of the Long Sun', icon: '☀️' },
  { key: 'autumn', name: 'Season of Falling Leaves', icon: '🍂' },
];
function seasonNow(ms = Date.now()) {
  const d = new Date(ms), m = d.getUTCMonth(), y = d.getUTCFullYear();
  const q = Math.floor(((m + 1) % 12) / 3); // 0 winter, 1 spring, 2 summer, 3 autumn
  const sy = m === 0 || m === 1 ? y - 1 : y; // January and February belong to the winter that began in December
  const startM = [11, 2, 5, 8][q];
  const start = Date.UTC(sy, startM, 1), end = Date.UTC(sy, startM + 3, 1);
  const num = sy * 4 + ((q + 3) % 4) - (2026 * 4 + 2) + 1; // Autumn 2026 is Season 1
  return { ...SEASONS[q], id: `${sy}-${SEASONS[q].key}`, num, start, end };
}
function progression(u) {
  u.daily ||= { last: null, streak: 0 };
  u.season ||= { xp: 0, claimed: [] };
  const cur = seasonNow();
  if (!u.season.id) u.season.id = cur.id; // tracks from before seasons turned keep their progress
  if (u.season.id !== cur.id) {
    wallet(u);
    // the season has turned: rewards reached but never claimed are handed over, then a fresh track begins
    const lv = seasonLevel(u), got = [];
    for (let k = 1; k <= lv; k++) if (!u.season.claimed.includes(k)) got.push(grantSeason(u, k));
    (u.seasonPast ||= []).push({ id: u.season.id, level: lv, xp: u.season.xp, autoClaimed: got.length });
    u.seasonPast = u.seasonPast.slice(-12);
    u.season = { id: cur.id, xp: 0, claimed: [] };
  }
  const d = dayOf(Date.now());
  if (!u.quests || u.quests.day !== d) {
    // three different quests a day, the same all day
    let h = 0; for (const c of d + (u.key || u.email)) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    const pool = QUESTS.slice(), picks = [];
    while (picks.length < 3) { h = (h * 1103515245 + 12345) >>> 0; const q = pool.splice(h % pool.length, 1)[0]; if (!picks.some((x) => x.ev === q.ev)) picks.push(q); }
    u.quests = { day: d, list: picks.map((q) => ({ id: q.id, prog: 0, claimed: false })) };
  }
  return u;
}
function track(u, ev, n = 1) {
  progression(u);
  for (const q of u.quests.list) { const Q = QUESTS.find((x) => x.id === q.id); if (Q && Q.ev === ev) q.prog = Math.min(Q.goal, q.prog + n); }
  u.season.xp += (SEASON_XP[ev] || 0) * n;
}
const seasonLevel = (u) => Math.min(SEASON_MAX, Math.floor(u.season.xp / XP_PER_LEVEL) + 1);
// achievements: unlocked once per account; the big ones give a Legendary skin, the rest Bell Shards
const ACHIEVEMENTS = {
  first_crown: { name: 'First Crown', text: 'Win a game', skin: true },
  landlord: { name: 'Landlord', text: 'Own 4 towns at once', skin: true },
  survivor: { name: 'Untouchable', text: 'Finish a game without being knocked out', skin: true },
  jackpot: { name: 'Jackpot!', text: 'Hit the jackpot in a Golden Chest', shards: 200 },
  reunion: { name: 'Pen Pal', text: "Finish Old Tobin's letters", shards: 150 },
  masterwork: { name: 'Masterwork', text: 'Get a masterwork from Brannoc', shards: 120 },
  giant: { name: 'Giant Slayer', text: 'Beat a town mini-boss', shards: 100 },
  riddler: { name: 'Riddler', text: "Solve Crystara's riddle", shards: 80 },
  hunter: { name: 'Monster Hunter', text: 'Win 10 battles in one game', shards: 150 },
  quick: { name: 'Speed Run', text: 'Win a Quick game', shards: 120 },
};
function unlock(u, id) {
  const A = ACHIEVEMENTS[id];
  u.ach ||= {};
  if (!A || u.ach[id]) return null;
  u.ach[id] = Date.now();
  let got, skin = null;
  if (A.skin) {
    const free = SKINS.filter((s) => s.r === 2 && !u.skins[s.id]);
    if (free.length) { skin = free[crypto.randomInt(free.length)].id; u.skins[skin] = Date.now(); got = 'a Legendary skin'; }
    else { u.shards += 400; got = '400 Bell Shards'; }
  } else { u.shards += A.shards; got = `${A.shards} Bell Shards`; }
  return { id, name: A.name, text: A.text, got, skin };
}
function grantSeason(u, lv) {
  const R = seasonReward(lv);
  let got = R.text, skin = null;
  if (R.legendary) {
    const free = SKINS.filter((s) => s.r === 2 && !u.skins[s.id]);
    if (free.length) { skin = free[crypto.randomInt(free.length)].id; u.skins[skin] = Date.now(); got = 'Legendary skin'; }
    else { u.shards += 500; got = '500 shards (you own every Legendary)'; }
  } else u.shards += R.shards;
  u.season.claimed.push(lv);
  return { got, skin };
}
const seasonReward = (lv) => (lv % 10 === 0 ? { legendary: true, text: 'A Legendary skin' } : lv % 5 === 0 ? { shards: 250, text: '250 shards' } : { shards: 40 + lv * 5, text: `${40 + lv * 5} shards` });
function progressView(u) {
  progression(u);
  const today = dayOf(Date.now()), yesterday = dayOf(Date.now() - 864e5);
  const nextStreak = u.daily.last === yesterday ? (u.daily.streak % DAILY.length) + 1 : 1;
  const lv = seasonLevel(u), cur = seasonNow(), past = (u.seasonPast || []).slice(-1)[0] || null;
  return {
    daily: { canClaim: u.daily.last !== today, streak: u.daily.last === today || u.daily.last === yesterday ? u.daily.streak : 0, next: nextStreak, rewards: DAILY },
    quests: u.quests.list.map((q) => { const Q = QUESTS.find((x) => x.id === q.id); return { id: q.id, text: Q.text, goal: Q.goal, prog: q.prog, reward: Q.reward, claimed: q.claimed }; }),
    season: { xp: u.season.xp, level: lv, max: SEASON_MAX, perLevel: XP_PER_LEVEL, into: lv >= SEASON_MAX ? XP_PER_LEVEL : u.season.xp % XP_PER_LEVEL, claimed: u.season.claimed, id: cur.id, key: cur.key, name: cur.name, icon: cur.icon, num: cur.num, start: cur.start, end: cur.end, past, rewards: Array.from({ length: SEASON_MAX }, (_, i) => seasonReward(i + 1).text) },
  };
}

function publicUser(u) {
  wallet(u);
  const prog = progressView(u);
  return { id: u.id || u.email, email: u.email, ...prog, shards: u.shards, skins: u.skins, skinOf: u.skinOf, ach: u.ach || {}, achList: ACHIEVEMENTS, supporter: u.supporter || null, unread: (u.inbox || []).filter((m) => !m.read).length, name: u.name, avatar: u.avatar, color: u.color, stats: u.stats, cards: u.cards || {}, created: u.created, save: u.save || null, saveAt: u.saveAt || null };
}
function userFromToken(token) {
  if (!token) return null;
  const s = db.sessions[sha(token)];
  if (!s || s.exp < Date.now()) return null;
  const u = db.users[s.email] || null;
  if (u) touch(u);
  return u;
}

// ---- activity, for the admin dashboard: last seen, sign-ins, and which accounts were active each day (server's local date)
const ADMINS = new Set(['icecicle']);
const dayKey = (t = Date.now()) => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
let lastTouchSave = 0;
function touch(u, signIn = false) {
  const now = Date.now(), k = u.key || u.email, d = dayKey(now);
  u.lastSeen = now;
  const day = (db.activity[d] ||= []);
  let changed = false;
  if (!day.includes(k)) { day.push(k); changed = true; }
  if (signIn) {
    u.lastLogin = now; u.logins = (u.logins || 0) + 1;
    db.logins.push({ k, at: now }); if (db.logins.length > 500) db.logins.splice(0, db.logins.length - 500);
    changed = true;
  }
  const keys = Object.keys(db.activity); if (keys.length > 120) for (const old of keys.sort().slice(0, keys.length - 120)) delete db.activity[old];
  if (changed || now - lastTouchSave > 60e3) { lastTouchSave = now; persist(); }
}
const tokenOf = (req) => (req.headers.authorization || '').replace(/^Bearer\s+/i, '') || null;

// ---- simple accounts: a player ID and a 4-digit PIN (the Gmail code sign-in below is kept but not used for now)
const PLAYER_ID = /^[a-z0-9_-]{3,16}$/;
const hashPin = (pin, salt) => crypto.scryptSync(String(pin), salt, 32).toString('hex');
function newSession(u) {
  const token = crypto.randomBytes(32).toString('base64url');
  db.sessions[sha(token)] = { email: u.key, exp: Date.now() + SESSION_TTL };
  for (const [k, s] of Object.entries(db.sessions)) if (s.exp < Date.now()) delete db.sessions[k];
  persist();
  return token;
}
function checkIdPin(body) {
  const id = String(body.id || '').trim().toLowerCase();
  const pin = String(body.pin || '');
  if (!PLAYER_ID.test(id)) return { error: 'Your ID needs 3 to 16 letters or numbers (_ and - are fine too).' };
  if (!/^\d{4}$/.test(pin)) return { error: 'Your PIN is 4 digits.' };
  return { id, pin, key: 'id:' + id };
}

const handlers = {
  async register(body, req, ip) {
    const c = checkIdPin(body);
    if (c.error) return [400, { error: c.error }];
    if (db.users[c.key]) return [409, { error: 'That ID is taken. Pick another, or sign in if it is yours.' }];
    if (limited(`reg:${ip}`, 10, 3600e3)) return [429, { error: 'Too many new accounts from here. Try again later.' }];
    const salt = crypto.randomBytes(16).toString('hex');
    const u = db.users[c.key] = { key: c.key, id: c.id, salt, pin: hashPin(c.pin, salt), name: String(body.name || body.id).trim().slice(0, 16), avatar: 0, color: '#e8c46d', created: Date.now(), stats: { games: 0, wins: 0, bestCoins: 0, totalCoins: 0, villains: 0 } };
    console.log(`[auth] new account: ${c.id}`);
    touch(u, true);
    return [200, { token: newSession(u), user: publicUser(u) }];
  },
  // a 4-digit PIN is easy to guess, so wrong tries are limited per ID and per sender
  async login(body, req, ip) {
    const c = checkIdPin(body);
    if (c.error) return [400, { error: c.error }];
    if (limited(`login:${c.key}`, 8, 15 * 60e3) || limited(`loginip:${ip}`, 30, 15 * 60e3)) return [429, { error: 'Too many wrong tries. Wait 15 minutes and try again.' }];
    const u = db.users[c.key];
    const ok = u && crypto.timingSafeEqual(Buffer.from(u.pin, 'hex'), Buffer.from(hashPin(c.pin, u.salt), 'hex'));
    if (!ok) return [400, { error: 'That ID and PIN don\'t match.' }];
    hits.delete(`login:${c.key}`);
    touch(u, true);
    return [200, { token: newSession(u), user: publicUser(u) }];
  },
  // step 1: send a sign-in code to a Gmail address (registers it on first use)
  async request(body, req, ip) {
    const email = String(body.email || '').trim().toLowerCase();
    if (!GMAIL.test(email)) return [400, { error: 'Please use a Gmail address (name@gmail.com).' }];
    if (limited(`ip:${ip}`, 8, 3600e3) || limited('all', 120, 3600e3)) return [429, { error: 'Too many codes requested. Try again later.' }];
    if (limited(`mail:${email}`, 1, 60e3)) return [429, { error: 'A code was just sent. Wait a minute before asking for another.' }];
    const code = String(crypto.randomInt(0, 1e6)).padStart(6, '0');
    codes.set(email, { hash: sha(email + ':' + code), exp: Date.now() + CODE_TTL, tries: 0 });
    const cfg = mailConfig();
    const isNew = !db.users[email];
    if (!cfg) {
      console.log(`[auth] email is not set up (server/mail.json). Sign-in code for ${email}: ${code}`);
      return [200, { sent: false, isNew, note: 'Email sending is not set up on this server yet. The code is in the server log.' }];
    }
    const text = `Your sign-in code for Kingdom of the Never Ending Toll is ${code}\n\nIt works for 10 minutes. If you didn't ask for it, you can ignore this email.`;
    const html = `<div style="font-family:Arial,sans-serif;max-width:420px;margin:auto;padding:24px;border:3px solid #a8682a;border-radius:12px;background:#fffdf7;color:#2a1a0c">
      <p style="margin:0 0 6px;font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:#a8682a">Kingdom of the Never Ending Toll</p>
      <p style="margin:0 0 16px">Your sign-in code:</p>
      <p style="margin:0 0 16px;font-size:34px;font-weight:bold;letter-spacing:.3em">${code}</p>
      <p style="margin:0;font-size:13px;color:#6b5a40">It works for 10 minutes. If you didn't ask for it, you can ignore this email.</p></div>`;
    try { await sendMail(cfg, email, `${code} is your sign-in code`, text, html); }
    catch (e) { console.error('[auth] email failed:', e.message); return [502, { error: 'The code email could not be sent. Try again in a moment.' }]; }
    return [200, { sent: true, isNew }];
  },
  // step 2: check the code; create the account on first sign-in; hand back a session token
  async verify(body, req, ip) {
    const email = String(body.email || '').trim().toLowerCase();
    const code = String(body.code || '').replace(/\D/g, '');
    if (limited(`verify:${ip}`, 40, 3600e3)) return [429, { error: 'Too many tries. Try again later.' }];
    const c = codes.get(email);
    if (!c || c.exp < Date.now()) return [400, { error: 'That code has expired. Ask for a new one.' }];
    if (++c.tries > CODE_TRIES) { codes.delete(email); return [429, { error: 'Too many wrong tries. Ask for a new code.' }]; }
    const ok = crypto.timingSafeEqual(Buffer.from(c.hash, 'hex'), Buffer.from(sha(email + ':' + code), 'hex'));
    if (!ok) return [400, { error: `That code isn't right (${CODE_TRIES - c.tries} tries left).` }];
    codes.delete(email);
    let u = db.users[email];
    if (!u) {
      u = db.users[email] = { email, name: String(body.name || email.split('@')[0]).slice(0, 16), avatar: 0, color: '#e8c46d', created: Date.now(), stats: { games: 0, wins: 0, bestCoins: 0, totalCoins: 0, villains: 0 } };
      console.log(`[auth] new account: ${email}`);
    }
    const token = crypto.randomBytes(32).toString('base64url');
    db.sessions[sha(token)] = { email, exp: Date.now() + SESSION_TTL };
    for (const [k, s] of Object.entries(db.sessions)) if (s.exp < Date.now()) delete db.sessions[k];
    touch(u, true);
    persist();
    return [200, { token, user: publicUser(u) }];
  },
  async me(body, req) {
    const u = userFromToken(tokenOf(req));
    return u ? [200, { user: publicUser(u) }] : [401, { error: 'Not signed in.' }];
  },
  // profile: name, character and colour
  async profile(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    if (typeof body.name === 'string') u.name = body.name.replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 16) || u.name;
    if (Number.isInteger(body.avatar) && body.avatar >= 0 && body.avatar < 8) u.avatar = body.avatar;
    if (/^#[0-9a-f]{6}$/i.test(body.color || '')) u.color = body.color;
    persist();
    return [200, { user: publicUser(u) }];
  },
  // a cloud copy of the solo game (null clears it)
  async save(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    const s = body.save ?? null;
    if (s !== null && (typeof s !== 'object' || JSON.stringify(s).length > 900e3)) return [400, { error: 'Save is too large.' }];
    u.save = s; u.saveAt = s ? Date.now() : null;
    persist();
    return [200, { ok: true }];
  },
  // the record: one finished game, or a beaten villain
  async result(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    const st = u.stats;
    wallet(u);
    if (limited(`res:${u.key || u.email}`, 240, 3600e3)) return [429, { error: 'Slow down.' }];
    if (body.kind === 'villain') { st.villains++; u.shards += VILLAIN_SHARDS; track(u, 'villain'); }
    if (body.kind === 'game') { u.shards += GAME_SHARDS + (body.won ? WIN_SHARDS : 0); track(u, 'game'); if (body.won) track(u, 'win'); }
    if (body.kind === 'battle') track(u, 'battle');
    if (body.kind === 'cactus') for (let ch = 0; ch < HEROES; ch++) u.skins[`${ch}_cactus`] ||= Date.now(); // the Plantstism Cactus skin, for every character
    if (body.kind === 'crit') track(u, 'crit');
    const unlocked = [];
    if (body.kind === 'achieve' && Array.isArray(body.ids)) for (const id of body.ids.slice(0, 5)) { const r = unlock(u, String(id)); if (r) unlocked.push(r); }
    if (body.kind === 'cards' && Array.isArray(body.ids)) {
      u.cards ||= {};
      for (const id of body.ids.slice(0, 3)) if (/^[a-z]_[a-z]{2,16}$/.test(String(id))) u.cards[id] = (u.cards[id] || 0) + 1;
    }
    if (body.kind === 'game') {
      const coins = Math.max(0, Math.min(1e9, Math.floor(+body.coins || 0)));
      st.games++; if (body.won) st.wins++;
      st.totalCoins += coins; st.bestCoins = Math.max(st.bestCoins, coins);
    }
    persist();
    return [200, { user: publicUser(u), unlocked }];
  },
  // open a skin pack: 3 skins; a skin you already own turns back into shards
  async gacha(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Sign in to open skin packs.' }];
    wallet(u);
    const pack = SKIN_PACKS[body.pack];
    if (!pack) return [400, { error: 'No such pack.' }];
    if (u.shards < pack.price) return [400, { error: 'Not enough Bell Shards.' }];
    u.shards -= pack.price;
    const pulls = [0, 1, 2].map((slot) => {
      let roll = crypto.randomInt(0, 10000) / 100, r = 2;
      for (let k = 0; k < 3; k++) { if ((roll -= pack.odds[k]) < 0) { r = k; break; } }
      if (slot === 2) r = Math.max(r, pack.guarantee);
      const pool = SKINS.filter((s) => s.r === r);
      const s = pool[crypto.randomInt(pool.length)];
      const dupe = !!u.skins[s.id];
      if (dupe) u.shards += DUPE_REFUND[r]; else u.skins[s.id] = Date.now();
      return { id: s.id, dupe, refund: dupe ? DUPE_REFUND[r] : 0 };
    });
    track(u, 'pack');
    persist();
    return [200, { pulls, user: publicUser(u) }];
  },
  // wear a skin you own on one character (null = the plain look)
  async equip(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    wallet(u);
    const av = body.avatar, skin = body.skin ?? null;
    if (!Number.isInteger(av) || av < 0 || av >= HEROES) return [400, { error: 'No such character.' }];
    if (skin !== null && (!u.skins[skin] || !skin.startsWith(av + '_'))) return [400, { error: 'You don\'t own that skin.' }];
    if (skin) u.skinOf[av] = skin; else delete u.skinOf[av];
    persist();
    return [200, { user: publicUser(u) }];
  },
  // the daily login reward: once a day, more for a streak
  async daily(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    wallet(u); progression(u);
    const today = dayOf(Date.now()), yesterday = dayOf(Date.now() - 864e5);
    if (u.daily.last === today) return [400, { error: 'Already collected today. Come back tomorrow!' }];
    u.daily.streak = u.daily.last === yesterday ? (u.daily.streak % DAILY.length) + 1 : 1;
    u.daily.last = today;
    const gain = DAILY[u.daily.streak - 1];
    u.shards += gain; track(u, 'daily');
    persist();
    return [200, { gain, streak: u.daily.streak, user: publicUser(u) }];
  },
  async quest(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    wallet(u); progression(u);
    const q = u.quests.list.find((x) => x.id === body.id), Q = QUESTS.find((x) => x.id === body.id);
    if (!q || !Q) return [400, { error: 'No such quest today.' }];
    if (q.claimed) return [400, { error: 'Already claimed.' }];
    if (q.prog < Q.goal) return [400, { error: 'Not finished yet.' }];
    q.claimed = true; u.shards += Q.reward; track(u, 'quest');
    persist();
    return [200, { gain: Q.reward, user: publicUser(u) }];
  },
  async season(body, req) {
    const u = userFromToken(tokenOf(req));
    if (!u) return [401, { error: 'Not signed in.' }];
    wallet(u); progression(u);
    const lv = Math.floor(+body.level);
    if (!(lv >= 1 && lv <= seasonLevel(u))) return [400, { error: 'Reach that level first.' }];
    if (u.season.claimed.includes(lv)) return [400, { error: 'Already claimed.' }];
    const { got, skin } = grantSeason(u, lv);
    persist();
    return [200, { got, skin, user: publicUser(u) }];
  },
  // the leaderboard: public, no addresses
  async board() {
    const rows = Object.values(db.users).filter((u) => u.stats && u.stats.games > 0).map((u) => {
      wallet(u); progression(u);
      return { name: u.name, id: u.id || null, avatar: u.avatar, skin: (u.skinOf || {})[u.avatar] || null, wins: u.stats.wins, games: u.stats.games, bestCoins: u.stats.bestCoins, villains: u.stats.villains, level: seasonLevel(u) };
    });
    rows.sort((a, b) => b.wins - a.wins || b.bestCoins - a.bestCoins || b.level - a.level);
    return [200, { rows: rows.slice(0, 25) }];
  },
  // the admin dashboard: accounts, activity and sign-ins. Only the accounts in ADMINS may read it.
  async admin(body, req) {
    const me = userFromToken(tokenOf(req));
    if (!me) return [401, { error: 'Not signed in.' }];
    if (!ADMINS.has(me.id)) return [403, { error: 'Admins only.' }];
    const now = Date.now(), D = 864e5, users = Object.values(db.users), today = dayKey(now);
    const seenWithin = (ms) => users.filter((u) => u.lastSeen && now - u.lastSeen < ms).length;
    const label = (u) => (u ? u.id || 'Gmail account' : 'deleted');
    const days = [];
    for (let i = 13; i >= 0; i--) {
      const k = dayKey(now - i * D);
      days.push({ day: k, active: (db.activity[k] || []).length, created: users.filter((u) => u.created && dayKey(u.created) === k).length, signIns: db.logins.filter((l) => dayKey(l.at) === k).length });
    }
    const totals = {
      accounts: users.length,
      newToday: users.filter((u) => u.created && dayKey(u.created) === today).length,
      new7: users.filter((u) => u.created && now - u.created < 7 * D).length,
      onlineNow: seenWithin(5 * 60e3),
      activeToday: (db.activity[today] || []).length,
      active7: seenWithin(7 * D), active30: seenWithin(30 * D),
      signInsToday: db.logins.filter((l) => dayKey(l.at) === today).length,
      signInsTotal: users.reduce((n, u) => n + (u.logins || 0), 0),
      games: users.reduce((n, u) => n + ((u.stats && u.stats.games) || 0), 0),
      sessions: Object.values(db.sessions).filter((s) => s.exp > now).length,
      trackingSince: Math.min(...Object.keys(db.activity).map((k) => Date.parse(k + 'T00:00:00')), now),
    };
    const recent = db.logins.slice(-25).reverse().map((l) => { const u = db.users[l.k]; return { id: label(u), name: u ? u.name : '', at: l.at }; });
    const accounts = users.map((u) => ({ id: label(u), name: u.name, created: u.created || null, lastSeen: u.lastSeen || null, logins: u.logins || 0, games: (u.stats && u.stats.games) || 0, wins: (u.stats && u.stats.wins) || 0, shards: u.shards == null ? null : u.shards, admin: ADMINS.has(u.id), supporter: u.supporter ? u.supporter.tier : null }))
      .sort((a, b) => (b.lastSeen || 0) - (a.lastSeen || 0) || (b.created || 0) - (a.created || 0));
    totals.slipsPending = (db.slips || []).filter((x) => x.status === 'pending').length;
    return [200, { at: now, totals, days, recent, accounts, live: req.mbLive || null }];
  },
  async logout(body, req) {
    const t = tokenOf(req);
    if (t) { delete db.sessions[sha(t)]; persist(); }
    return [200, { ok: true }];
  },
};
module.exports = { handlers, mailConfig, internals: () => ({ db, persist, userFromToken, tokenOf, ADMINS, publicUser, wallet, limited }), flush: () => { clearTimeout(saveTimer); fs.mkdirSync(DATA_DIR, { recursive: true }); fs.writeFileSync(DB_FILE, JSON.stringify(db)); } };
