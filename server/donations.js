// Donations and notifications.
// - Slips: a player uploads their PromptPay transfer slip. The server reads the slip's own QR code (every Thai bank slip
//   carries one with the transaction reference) and asks the local AI (Ollama, a vision model) to read the amount,
//   receiver and date. Clear passes are rewarded at once; anything doubtful waits for the admin in the dashboard.
//   A slip (its QR payload / reference) can only ever be claimed once.
//   NOTE: this catches mistakes, reused slips and careless fakes. A carefully edited image can still fool an AI reading,
//   so the admin can revoke a reward, and for bank-grade proof plug in a slip-verification service (see SLIP_API below).
// - Notices: announcements (events, donation drives, news) with a poster, shown in the game's notification bell, plus a
//   personal inbox per player (thank-you notes, reward results).
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const jpeg = require('jpeg-js');
const jsQR = require('jsqr');

const SLIP_DIR = path.join(__dirname, 'data', 'slips');
const POSTER_DIR = path.join(__dirname, 'data', 'posters');
const CFG_FILE = path.join(__dirname, 'npc.json');

// who the money must go to (from the PromptPay QR in the game)
const RECEIVER = { names: [/SUKMOREN/i, /สุขมรณ์|สุขโมเรน|สุขมอเรน/], account: '4189' };
// supporter tiers: the same numbers as the game's Support screen (cosmetic rewards only)
const TIERS = [
  { id: 'bronze', baht: 29, shards: 150, name: 'Bronze Bell' },
  { id: 'silver', baht: 59, shards: 320, name: 'Silver Bell' },
  { id: 'gold', baht: 99, shards: 550, name: 'Gold Bell' },
  { id: 'crown', baht: 199, shards: 1200, name: 'Crown Patron' },
];
const tierFor = (baht) => [...TIERS].reverse().find((t) => baht >= t.baht) || null;
const MAX_AGE_DAYS = 3;

let A = null; // the accounts module's internals (db, persist, userFromToken…), set by init()
const db = () => A.db;
function init(accounts) {
  A = accounts;
  const d = db();
  d.slips ||= []; d.notices ||= []; d.slipKeys ||= {};
  // the two built-in posters are posted once, so the bell has something to show from day one
  if (!d.noticesSeeded) {
    d.noticesSeeded = true;
    d.notices.push(
      { id: rid(), type: 'event', title: 'Special event: the Cactus King', body: 'The Cactus King has woken at Sunscorch Oasis! Beat him to unlock the Plantstism Cactus skin for every hero.', poster: '/posters/event-cactus.png', created: Date.now(), end: null, by: 'icecicle' },
      { id: rid(), type: 'donation', title: 'Support the Kingdom', body: 'Love the game? Support it with PromptPay and get a supporter badge and free Bell Shards. Open Support the game in the main menu.', poster: '/posters/donate.png', created: Date.now() + 1, end: null, by: 'icecicle' },
    );
    A.persist();
  }
}
const rid = () => crypto.randomBytes(6).toString('base64url');
const me = (req) => A.userFromToken(A.tokenOf(req));
const isAdmin = (u) => u && A.ADMINS.has(u.id);
const keyOf = (u) => u.key || u.email;
const userByKey = (k) => db().users[k];

// ---- personal inbox
function inboxPush(u, type, title, body) {
  u.inbox ||= [];
  u.inbox.unshift({ id: rid(), type, title, body, at: Date.now(), read: false });
  u.inbox.length = Math.min(u.inbox.length, 40);
}

// ---- reading the slip
function decodeImage(b64) {
  const buf = Buffer.from(b64, 'base64');
  if (buf.length < 2000 || buf.length > 1.6e6) throw new Error('The picture is too small or too large.');
  if (buf[0] !== 0xff || buf[1] !== 0xd8) throw new Error('Send the slip as a photo or screenshot (JPEG).');
  return { buf, img: jpeg.decode(buf, { useTArray: true, maxMemoryUsageInMB: 256 }) };
}
function readQR(img) {
  // try the whole slip, then each half and quarter (the QR is small, usually bottom-right or top-right)
  const tries = [[0, 0, 1, 1], [0.5, 0, 0.5, 1], [0, 0.5, 1, 0.5], [0.5, 0.5, 0.5, 0.5], [0.5, 0, 0.5, 0.5], [0, 0, 0.5, 0.5], [0, 0.5, 0.5, 0.5]];
  for (const [fx, fy, fw, fh] of tries) {
    const x0 = Math.floor(img.width * fx), y0 = Math.floor(img.height * fy), w = Math.floor(img.width * fw), h = Math.floor(img.height * fh);
    const data = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) data.set(img.data.subarray(((y0 + y) * img.width + x0) * 4, ((y0 + y) * img.width + x0 + w) * 4), y * w * 4);
    const r = jsQR(data, w, h, { inversionAttempts: 'attemptBoth' });
    if (r && r.data) return r.data;
  }
  return null;
}
// a bank slip's QR (Bank of Thailand "slip verification" mini QR): tag 00 holds the sending bank (01) and transaction ref (02)
function parseSlipQR(s) {
  const tags = (str) => { const out = {}; let i = 0; while (i + 4 <= str.length) { const id = str.slice(i, i + 2), n = +str.slice(i + 2, i + 4); if (!Number.isFinite(n)) break; out[id] = str.slice(i + 4, i + 4 + n); i += 4 + n; } return out; };
  try { const top = tags(s); const inner = top['00'] ? tags(top['00']) : {}; return { bank: inner['01'] || null, ref: inner['02'] || null, isSlip: !!inner['02'] }; } catch { return { isSlip: false }; }
}
function ollamaConfig() {
  let f = {}; try { f = JSON.parse(fs.readFileSync(CFG_FILE, 'utf8')); } catch {}
  return { model: process.env.MB_SLIP_MODEL || f.slipModel || f.model || 'gemma3:4b', baseUrl: process.env.MB_OLLAMA_URL || f.baseUrl || 'http://127.0.0.1:11434' };
}
async function aiRead(b64) {
  const cfg = ollamaConfig();
  const schema = { type: 'object', properties: {
    is_bank_transfer_slip: { type: 'boolean' }, bank: { type: 'string' }, amount_baht: { type: 'number' },
    receiver_name: { type: 'string' }, receiver_account: { type: 'string' }, sender_name: { type: 'string' },
    date: { type: 'string', description: 'as printed on the slip' }, time: { type: 'string' }, transaction_ref: { type: 'string' },
    looks_edited: { type: 'boolean', description: 'true if fonts, alignment or numbers look altered or pasted in' },
  }, required: ['is_bank_transfer_slip', 'amount_baht', 'receiver_name', 'receiver_account', 'date', 'transaction_ref', 'looks_edited'] };
  const prompt = `You check Thai bank transfer slips (สลิปโอนเงิน) for a game's donation system. Read this image carefully and fill in the JSON.
- is_bank_transfer_slip: true only for a real mobile-banking or PromptPay transfer receipt (not a QR code to pay, not a chat screenshot, not a drawing).
- amount_baht: the transferred amount as a number (e.g. 99 or 1500.50). Use 0 if you cannot read it.
- receiver_name / receiver_account: the RECEIVER (ไปยัง / to / ผู้รับ), exactly as printed, including any x's in a masked account number.
- sender_name: the sender (จาก / from).
- date and time: exactly as printed (Thai slips often use Buddhist-era years like 2569 and Thai month abbreviations).
- transaction_ref: the reference number (เลขที่รายการ / Ref / Transaction ID), exactly as printed.
- looks_edited: true if anything looks altered (mismatched fonts, blurry patch around the amount, misaligned numbers).
If a field is not visible, use an empty string.`;
  const ctl = new AbortController(); const timer = setTimeout(() => ctl.abort(), 120e3);
  try {
    const r = await fetch(cfg.baseUrl + '/api/chat', { method: 'POST', signal: ctl.signal, headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model: cfg.model, stream: false, format: schema, options: { temperature: 0 }, messages: [{ role: 'user', content: prompt, images: [b64] }] }) });
    if (!r.ok) throw new Error(`AI ${r.status}`);
    const j = await r.json();
    return JSON.parse(j.message.content);
  } finally { clearTimeout(timer); }
}
const TH_MONTHS = ['ม.ค', 'ก.พ', 'มี.ค', 'เม.ย', 'พ.ค', 'มิ.ย', 'ก.ค', 'ส.ค', 'ก.ย', 'ต.ค', 'พ.ย', 'ธ.ค'];
const EN_MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
function parseSlipDate(s) {
  if (!s) return null;
  const t = String(s).replace(/\s+/g, ' ').trim();
  let d, m, y;
  let k = t.match(/(\d{1,2})\s*([ก-๙.]+|[A-Za-z]{3,})\.?\s*(\d{2,4})/);
  if (k) { d = +k[1]; const mm = k[2].replace(/\.$/, '').toLowerCase(); m = TH_MONTHS.findIndex((x) => mm.startsWith(x.replace(/\.$/, ''))); if (m < 0) m = EN_MONTHS.findIndex((x) => mm.startsWith(x)); y = +k[3]; }
  else if ((k = t.match(/(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})/))) { d = +k[1]; m = +k[2] - 1; y = +k[3]; }
  if (!(m >= 0) || !d || !y) return null;
  if (y < 100) y += y > 50 ? 2500 : 2000;          // 69 → 2569 (Thai) or 26 → 2026
  if (y > 2400) y -= 543;                          // Buddhist era → common era
  const at = new Date(y, m, d).getTime();
  return Number.isFinite(at) ? at : null;
}
function checkSlip(ai, qr, now) {
  const reasons = [], ok = [];
  const name = `${ai.receiver_name || ''}`, acct = `${ai.receiver_account || ''}`.replace(/[^0-9xX]/g, '');
  const toMe = RECEIVER.names.some((re) => re.test(name)) || acct.includes(RECEIVER.account);
  if (!ai.is_bank_transfer_slip && !(qr && qr.isSlip)) reasons.push('This does not look like a bank transfer slip.');
  if (toMe) ok.push('Paid to the game\'s PromptPay account'); else reasons.push('The receiver on the slip is not the game\'s PromptPay account.');
  const amount = Math.round((+ai.amount_baht || 0) * 100) / 100;
  const tier = tierFor(amount);
  if (tier) ok.push(`Amount ${amount}฿ → ${tier.name}`); else reasons.push(amount ? `${amount}฿ is below the smallest tier (29฿).` : 'The amount could not be read.');
  const when = parseSlipDate(ai.date);
  if (when === null) reasons.push('The date could not be read.');
  else if (now - when > (MAX_AGE_DAYS + 1) * 864e5) reasons.push(`The slip is older than ${MAX_AGE_DAYS} days.`);
  else if (when - now > 864e5) reasons.push('The slip is dated in the future.');
  else ok.push('Recent date');
  if (qr && qr.isSlip) ok.push('Bank QR code found on the slip'); else reasons.push('The bank\'s QR code on the slip could not be read (send the original screenshot, uncropped).');
  if (ai.looks_edited) reasons.push('Parts of the slip may have been edited.');
  return { amount, tier, when, ok, reasons };
}
function grant(u, tier, amount, slipId) {
  A.wallet(u);
  u.shards += tier.shards;
  const total = ((u.supporter && u.supporter.total) || 0) + amount;
  const best = [...TIERS].reverse().find((t) => total >= t.baht) || tier;   // the badge follows everything given so far
  u.supporter = { tier: best.id, total, since: (u.supporter && u.supporter.since) || Date.now(), last: Date.now() };
  inboxPush(u, 'thanks', `Thank you! ${tier.name}`, `Your donation of ${amount}฿ was confirmed. +${tier.shards} Bell Shards, and your badge is now ${best.name}.`);
  return best;
}

const handlers = {
  // a player sends a slip
  async slip(body, req, ip) {
    const u = me(req); if (!u) return [401, { error: 'Sign in first, so the reward goes to your account.' }];
    if (A.limited(`slip:${keyOf(u)}`, 6, 3600e3) || A.limited(`slipip:${ip}`, 12, 3600e3)) return [429, { error: 'Too many slips. Try again in an hour.' }];
    if (typeof body.image !== 'string') return [400, { error: 'No picture.' }];
    let pic; try { pic = decodeImage(body.image.replace(/^data:image\/jpeg;base64,/, '')); } catch (e) { return [400, { error: e.message || 'That picture could not be read.' }]; }
    const now = Date.now(), id = rid();
    const qrText = readQR(pic.img), qr = qrText ? parseSlipQR(qrText) : null;
    const qrKey = qrText ? crypto.createHash('sha256').update(qrText).digest('hex') : null;
    const fileHash = crypto.createHash('sha256').update(pic.buf).digest('hex');
    // the same slip twice: refuse at once (by QR payload, or the exact same file)
    const dupe = (qrKey && db().slipKeys[qrKey]) || db().slipKeys['f:' + fileHash];
    if (dupe) return [409, { status: 'rejected', error: 'This slip has already been used.' }];
    fs.mkdirSync(SLIP_DIR, { recursive: true }); fs.writeFileSync(path.join(SLIP_DIR, id + '.jpg'), pic.buf);
    let ai = null, aiError = null;
    try { ai = await aiRead(pic.buf.toString('base64')); } catch (e) { aiError = e.name === 'AbortError' ? 'The AI took too long.' : 'The AI checker is offline.'; }
    const rec = { id, user: keyOf(u), userId: u.id || null, at: now, qr: qrText ? { ...qr, key: qrKey } : null, ai, aiError, status: 'pending', reasons: [], ok: [] };
    let result;
    if (ai) {
      const c = checkSlip(ai, qr, now); Object.assign(rec, { amount: c.amount, tier: c.tier && c.tier.id, when: c.when, ok: c.ok, reasons: c.reasons });
      const hardNo = !ai.is_bank_transfer_slip && !(qr && qr.isSlip);
      if (hardNo) { rec.status = 'rejected'; result = [200, { status: 'rejected', reasons: c.reasons }]; }
      else if (!c.reasons.length && c.tier) {
        rec.status = 'approved'; rec.decidedBy = 'ai';
        const badge = grant(u, c.tier, c.amount, id);
        result = [200, { status: 'approved', tier: c.tier.name, shards: c.tier.shards, badge: badge.id, user: A.publicUser(u) }];
      } else { result = [200, { status: 'pending', reasons: c.reasons }]; }
    } else { rec.reasons = [aiError]; result = [200, { status: 'pending', reasons: [aiError + ' An admin will check your slip by hand.'] }]; }
    if (rec.status !== 'rejected') { if (qrKey) db().slipKeys[qrKey] = id; db().slipKeys['f:' + fileHash] = id; }
    if (rec.status === 'pending') inboxPush(u, 'donation', 'Slip received', 'Thanks! Your slip is waiting for a quick check by the admin. You will get a message here when it is done.');
    db().slips.unshift(rec); if (db().slips.length > 500) db().slips.length = 500;
    A.persist();
    console.log(`[donation] slip ${id} from ${rec.userId || rec.user}: ${rec.status} ${rec.amount || ''}`);
    return result;
  },
  // the notification bell: active announcements (public) + the player's own inbox (when signed in)
  async notices(body, req) {
    const now = Date.now(), u = me(req);
    const list = db().notices.filter((n) => !n.end || n.end > now).sort((a, b) => b.created - a.created).slice(0, 20)
      .map(({ id, type, title, body, poster, created, end }) => ({ id, type, title, body, poster, created, end }));
    return [200, { notices: list, inbox: u ? (u.inbox || []) : [] }];
  },
  async inboxread(body, req) {
    const u = me(req); if (!u) return [401, { error: 'Not signed in.' }];
    for (const m of u.inbox || []) m.read = true; A.persist();
    return [200, { ok: true }];
  },
  // ---- admin
  async slips(body, req) {
    const u = me(req); if (!isAdmin(u)) return [403, { error: 'Admins only.' }];
    const rows = db().slips.slice(0, 100).map((s) => ({ ...s, qr: s.qr ? { ref: s.qr.ref, bank: s.qr.bank, isSlip: s.qr.isSlip } : null, name: (userByKey(s.user) || {}).name }));
    return [200, { slips: rows, pending: db().slips.filter((s) => s.status === 'pending').length }];
  },
  async slipimg(body, req) {
    const u = me(req); if (!isAdmin(u)) return [403, { error: 'Admins only.' }];
    const id = String(body.id || '').replace(/[^\w-]/g, '');
    try { return [200, { image: 'data:image/jpeg;base64,' + fs.readFileSync(path.join(SLIP_DIR, id + '.jpg')).toString('base64') }]; } catch { return [404, { error: 'Slip image not found.' }]; }
  },
  async slipdecide(body, req) {
    const u = me(req); if (!isAdmin(u)) return [403, { error: 'Admins only.' }];
    const s = db().slips.find((x) => x.id === body.id); if (!s) return [404, { error: 'No such slip.' }];
    const p = userByKey(s.user); if (!p) return [404, { error: 'That player no longer exists.' }];
    if (body.action === 'approve') {
      if (s.status === 'approved') return [400, { error: 'Already approved.' }];
      const amount = +body.amount || s.amount || 0, tier = tierFor(amount);
      if (!tier) return [400, { error: 'Enter the amount on the slip (at least 29฿).' }];
      grant(p, tier, amount, s.id); Object.assign(s, { status: 'approved', amount, tier: tier.id, decidedBy: u.id, decidedAt: Date.now() });
    } else if (body.action === 'reject') {
      if (s.status === 'approved') return [400, { error: 'Revoke it instead.' }];
      Object.assign(s, { status: 'rejected', decidedBy: u.id, decidedAt: Date.now() });
      inboxPush(p, 'donation', 'Slip not accepted', String(body.note || 'Your slip could not be confirmed. If you think this is a mistake, message the admin with your transfer details.').slice(0, 300));
    } else if (body.action === 'revoke') {
      if (s.status !== 'approved') return [400, { error: 'Only approved slips can be revoked.' }];
      const t = TIERS.find((x) => x.id === s.tier);
      if (t) { A.wallet(p); p.shards = Math.max(0, p.shards - t.shards); if (p.supporter) { p.supporter.total = Math.max(0, p.supporter.total - (s.amount || 0)); const best = [...TIERS].reverse().find((x) => p.supporter.total >= x.baht); if (best) p.supporter.tier = best.id; else delete p.supporter; } }
      Object.assign(s, { status: 'revoked', decidedBy: u.id, decidedAt: Date.now() });
      inboxPush(p, 'donation', 'Reward removed', 'A donation reward was removed after a check. Message the admin if you have questions.');
    } else return [400, { error: 'Unknown action.' }];
    A.persist();
    return [200, { ok: true }];
  },
  async noticepost(body, req) {
    const u = me(req); if (!isAdmin(u)) return [403, { error: 'Admins only.' }];
    const type = ['event', 'donation', 'news'].includes(body.type) ? body.type : 'news';
    const title = String(body.title || '').trim().slice(0, 80), text = String(body.body || '').trim().slice(0, 600);
    if (!title) return [400, { error: 'Give the notice a title.' }];
    let poster = null;
    if (typeof body.poster === 'string' && /^\/posters\/[\w-]+\.png$/.test(body.poster)) poster = body.poster;
    else if (typeof body.image === 'string' && body.image.startsWith('data:image/jpeg;base64,')) {
      const buf = Buffer.from(body.image.slice(23), 'base64'); if (buf.length > 1.6e6) return [400, { error: 'Poster image is too large.' }];
      const pid = rid(); fs.mkdirSync(POSTER_DIR, { recursive: true }); fs.writeFileSync(path.join(POSTER_DIR, pid + '.jpg'), buf); poster = `/api/poster/${pid}`;
    }
    const days = Math.max(0, Math.min(365, +body.days || 0));
    db().notices.push({ id: rid(), type, title, body: text, poster, created: Date.now(), end: days ? Date.now() + days * 864e5 : null, by: u.id });
    A.persist();
    return [200, { ok: true }];
  },
  async noticedel(body, req) {
    const u = me(req); if (!isAdmin(u)) return [403, { error: 'Admins only.' }];
    const i = db().notices.findIndex((n) => n.id === body.id); if (i < 0) return [404, { error: 'No such notice.' }];
    db().notices.splice(i, 1); A.persist();
    return [200, { ok: true }];
  },
};
// uploaded posters: GET /api/poster/<id>
function posterFile(id) { const f = path.join(POSTER_DIR, String(id).replace(/[^\w-]/g, '') + '.jpg'); return fs.existsSync(f) ? f : null; }
module.exports = { init, handlers, posterFile, TIERS };
