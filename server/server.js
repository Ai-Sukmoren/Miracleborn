// Miracleborn lobby server: serves the game and relays messages between players in private lobbies.
// No dependencies. Run:  node server/server.js   (PORT env var, default 8790)
// The host's browser runs the game; this server only keeps lobbies and passes messages along (Server-Sent Events + POST).
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const crypto = require('crypto');
const accounts = require('./accounts');
const donations = require('./donations'); // slips (AI-checked), supporter rewards, notices
donations.init(accounts.internals());
const npc = require('./npc');

const PORT = +process.env.PORT || 8790;
const ROOT = path.join(__dirname, '..');
const MAX_PLAYERS = 5;
const COLORS = ['#e8c46d', '#8fd6ea', '#e892b6', '#9be08f', '#c7a4ff'];
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

// only these files are public; docs, backups and tools stay private
const STATIC = {
  '/': ['boot.html', 'text/html; charset=utf-8'], // the loading screen (it downloads index.html with a progress bar)
  '/boot.html': ['boot.html', 'text/html; charset=utf-8'],
  '/index.html': ['index.html', 'text/html; charset=utf-8'],
  '/logo.webp': ['logo.webp', 'image/webp'],
  '/logo-badge.webp': ['logo-badge.webp', 'image/webp'],
  '/assets/logo-badge-256.webp': ['assets/logo-badge-256.webp', 'image/webp'],
  // home-screen app icons (iPhone/iPad "Add to Home Screen", Android install)
  '/apple-touch-icon.png': ['apple-touch-icon.png', 'image/png'],
  '/apple-touch-icon-precomposed.png': ['apple-touch-icon.png', 'image/png'],
  '/favicon.png': ['favicon.png', 'image/png'],
  // the built-in notice posters
  '/posters/event-cactus.png': ['posters/event-cactus.png', 'image/png'],
  '/posters/donate.png': ['posters/donate.png', 'image/png'],
  '/favicon.ico': ['favicon.ico', 'image/x-icon'],
  '/icon-192.png': ['icon-192.png', 'image/png'],
  '/icon-512.png': ['icon-512.png', 'image/png'],
  '/manifest.webmanifest': ['manifest.webmanifest', 'application/manifest+json'],
  '/logo-title.webp': ['logo-title.webp', 'image/webp'],
    '/assets/hero-sheet.png': ['assets/hero-sheet.png', 'image/png'],
};

const lobbies = new Map(); // code -> lobby
const GZ = new Map(); // file -> its gzipped copy (made once per version)

function newCode() {
  for (;;) {
    let c = '';
    for (let i = 0; i < 5; i++) c += CODE_CHARS[crypto.randomInt(CODE_CHARS.length)];
    if (!lobbies.has(c)) return c;
  }
}
const cleanName = (s) => String(s || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 16) || 'Dreamer';
function pickColor(lobby, want) {
  const used = new Set(lobby.members.map((m) => m.color));
  if (COLORS.includes(want) && !used.has(want)) return want;
  return COLORS.find((c) => !used.has(c)) || COLORS[0];
}
const cleanAvatar = (a) => (Number.isInteger(a) && a >= 0 && a < 8 ? a : 0);
const cleanSkin = (s) => (/^[0-7]_[a-z]{3,10}$/.test(String(s || '')) ? s : null);
function newMember(lobby, name, color, host, avatar, skin) {
  const m = { pid: crypto.randomBytes(4).toString('hex'), token: crypto.randomUUID(), name: cleanName(name), color: pickColor(lobby, color), avatar: cleanAvatar(avatar), skin: cleanSkin(skin), host, streams: new Set(), lastSeen: Date.now() };
  lobby.members.push(m);
  return m;
}
const online = (m) => m.streams.size > 0;
function lobbyView(lobby) {
  return { type: 'lobby', code: lobby.code, started: lobby.started, players: lobby.members.map((m) => ({ pid: m.pid, name: m.name, color: m.color, avatar: m.avatar, skin: m.skin, host: m.host, online: online(m), spectator: !!m.spectator })) };
}
function push(m, data) {
  const line = `data: ${JSON.stringify(data)}\n\n`;
  for (const res of m.streams) res.write(line);
}
function broadcastLobby(lobby) { const v = lobbyView(lobby); lobby.members.forEach((m) => push(m, v)); }
function findByToken(code, token) {
  const lobby = lobbies.get(String(code || '').toUpperCase());
  if (!lobby) return {};
  return { lobby, member: lobby.members.find((m) => m.token === token) };
}
function closeLobby(lobby, why) {
  lobby.members.forEach((m) => { push(m, { type: 'closed', why }); m.streams.forEach((r) => r.end()); });
  lobbies.delete(lobby.code);
  console.log(`[${lobby.code}] closed: ${why}`);
}

function json(res, status, obj) {
  res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
  res.end(JSON.stringify(obj));
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0; const chunks = [];
    req.on('data', (c) => { size += c.length; if (size > 2e6) { reject(new Error('too big')); req.destroy(); } else chunks.push(c); });
    req.on('end', () => { try { resolve(chunks.length ? JSON.parse(Buffer.concat(chunks).toString('utf8')) : {}); } catch (e) { reject(e); } });
    req.on('error', reject);
  });
}

const api = {
  async create(body) {
    const lobby = { code: newCode(), members: [], started: false, created: Date.now(), hostGone: null };
    lobbies.set(lobby.code, lobby);
    const m = newMember(lobby, body.name, body.color, true, body.avatar, body.skin);
    console.log(`[${lobby.code}] created by ${m.name}`);
    return [200, { code: lobby.code, pid: m.pid, token: m.token, host: true, color: m.color }];
  },
  async join(body) {
    const lobby = lobbies.get(String(body.code || '').toUpperCase().trim());
    if (!lobby) return [404, { error: 'No lobby with that code.' }];
    const back = body.token && lobby.members.find((m) => m.token === body.token);
    if (back) return [200, { code: lobby.code, pid: back.pid, token: back.token, host: back.host, color: back.color, rejoin: true }];
    if (lobby.started) {
      // a game in progress: join to watch
      if (lobby.members.filter((m) => m.spectator).length >= 12) return [409, { error: 'Too many people are watching that game.' }];
      const w = newMember(lobby, body.name, body.color, false, body.avatar, body.skin);
      w.spectator = true;
      console.log(`[${lobby.code}] ${w.name} is watching`);
      return [200, { code: lobby.code, pid: w.pid, token: w.token, host: false, color: w.color, spectator: true }];
    }
    if (lobby.members.length >= MAX_PLAYERS) return [409, { error: `That lobby is full (${MAX_PLAYERS} players).` }];
    const m = newMember(lobby, body.name, body.color, false, body.avatar, body.skin);
    console.log(`[${lobby.code}] ${m.name} joined`);
    broadcastLobby(lobby);
    return [200, { code: lobby.code, pid: m.pid, token: m.token, host: false, color: m.color }];
  },
  async send(body) {
    const { lobby, member } = findByToken(body.code, body.token);
    if (!member) return [403, { error: 'Not in that lobby.' }];
    // one message ({to, data}) or an ordered batch ({msgs: [{to, data}, ...]})
    const list = Array.isArray(body.msgs) ? body.msgs : [{ to: body.to, data: body.data }];
    for (const item of list) {
      const msg = { type: 'msg', from: member.pid, data: item.data };
      if (member.host) {
        const to = item.to === '*' ? lobby.members.filter((m) => !m.host) : lobby.members.filter((m) => m.pid === item.to);
        to.forEach((m) => push(m, msg));
      } else lobby.members.filter((m) => m.host).forEach((m) => push(m, msg));
    }
    return [200, { ok: true }];
  },
  async start(body) {
    const { lobby, member } = findByToken(body.code, body.token);
    if (!member || !member.host) return [403, { error: 'Only the host can start.' }];
    lobby.started = true;
    console.log(`[${lobby.code}] started with ${lobby.members.length} player(s)`);
    broadcastLobby(lobby);
    return [200, { ok: true }];
  },
  async leave(body) {
    const { lobby, member } = findByToken(body.code, body.token);
    if (!member) return [200, { ok: true }];
    if (member.host) { closeLobby(lobby, 'The host closed the lobby.'); return [200, { ok: true }]; }
    if (!lobby.started) lobby.members.splice(lobby.members.indexOf(member), 1);
    member.streams.forEach((r) => r.end());
    lobby.members.filter((m) => m.host).forEach((h) => push(h, { type: 'left', pid: member.pid }));
    broadcastLobby(lobby);
    return [200, { ok: true }];
  },
};

function events(req, res, url) {
  const { lobby, member } = findByToken(url.searchParams.get('code'), url.searchParams.get('token'));
  if (!member) return json(res, 404, { error: 'Lobby not found.' });
  res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store', Connection: 'keep-alive', 'X-Accel-Buffering': 'no' });
  res.write('retry: 2000\n\n');
  const wasOnline = online(member);
  member.streams.add(res);
  member.lastSeen = Date.now();
  if (member.host && lobby.hostGone) { clearTimeout(lobby.hostGone); lobby.hostGone = null; lobby.members.filter((m) => !m.host).forEach((m) => push(m, { type: 'hostback' })); }
  push(member, lobbyView(lobby));
  if (!wasOnline) {
    if (!member.host) lobby.members.filter((m) => m.host).forEach((h) => push(h, { type: 'joined', pid: member.pid }));
    broadcastLobby(lobby);
  }
  const ping = setInterval(() => res.write(': ping\n\n'), 15000);
  req.on('close', () => {
    clearInterval(ping);
    member.streams.delete(res);
    member.lastSeen = Date.now();
    if (!lobbies.has(lobby.code) || online(member)) return;
    if (member.host) {
      // the game lives in the host's page, which keeps a copy: wait up to 3 minutes for a reload or a locked phone, then close
      lobby.members.filter((m) => !m.host).forEach((m) => push(m, { type: 'hostaway' }));
      lobby.hostGone = setTimeout(() => { if (!online(member)) closeLobby(lobby, 'The host left the game.'); }, lobby.started ? 180000 : 20000);
    } else {
      lobby.members.filter((m) => m.host).forEach((h) => push(h, { type: 'left', pid: member.pid }));
    }
    broadcastLobby(lobby);
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  try {
    if (url.pathname === '/api/ping') return json(res, 200, { ok: true, game: 'miracleborn' });
    if (url.pathname === '/api/events' && req.method === 'GET') return events(req, res, url);
    const m = url.pathname.match(/^\/api\/(create|join|send|start|leave)$/);
    if (m && req.method === 'POST') { const [status, out] = await api[m[1]](await readBody(req)); return json(res, status, out); }
    // accounts: Gmail sign-in codes, profiles, records and cloud saves (server/accounts.js)
    const a = url.pathname.match(/^\/api\/auth\/(register|login|gacha|equip|daily|quest|season|board|request|verify|me|profile|save|result|logout|admin)$/);
    if (a && req.method === 'POST') {
      const ip = String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();
      if (a[1] === 'admin') req.mbLive = { lobbies: lobbies.size, players: [...lobbies.values()].reduce((n, l) => n + l.members.filter(online).length, 0) };
      const [status, out] = await accounts.handlers[a[1]](await readBody(req), req, ip);
      return json(res, status, out);
    }
    // NPCs you can talk to: a local Ollama model through LangChain, streamed (server/npc.js)
    // donations and notices (server/donations.js)
    const dn = url.pathname.match(/^\/api\/auth\/(slip|notices|inboxread|slips|slipimg|slipdecide|noticepost|noticedel)$/);
    if (dn && req.method === 'POST') {
      const ip = String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();
      const [status, out] = await donations.handlers[dn[1]](await readBody(req), req, ip);
      return json(res, status, out);
    }
    const pm = url.pathname.match(/^\/api\/poster\/([\w-]+)$/);
    if (pm && req.method === 'GET') { const f = donations.posterFile(pm[1]); if (!f) return json(res, 404, { error: 'Not found' }); res.writeHead(200, { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=86400' }); return res.end(fs.readFileSync(f)); }
    if (url.pathname === '/api/npc/chat' && req.method === 'POST') {
      const ip = String(req.headers['x-forwarded-for'] || req.socket.remoteAddress || '').split(',')[0].trim();
      return npc.chat(req, res, await readBody(req), ip);
    }
    const file = STATIC[url.pathname];
    if (file && (req.method === 'GET' || req.method === 'HEAD')) {
      // a browser that already has this version gets a quick 304; text goes gzipped (the game page shrinks by about a quarter)
      const full = path.join(ROOT, file[0]), st = await fs.promises.stat(full);
      const etag = `"${st.size.toString(36)}-${Math.floor(st.mtimeMs).toString(36)}"`;
      if (req.headers['if-none-match'] === etag) { res.writeHead(304, { ETag: etag, 'Cache-Control': 'no-cache' }); return res.end(); }
      let body = await fs.promises.readFile(full);
      const head = { 'Content-Type': file[1], 'Cache-Control': 'no-cache', ETag: etag, 'X-Raw-Length': String(body.length), 'Access-Control-Expose-Headers': 'X-Raw-Length' };
      if (/^text\/|json|javascript/.test(file[1]) && /\bgzip\b/.test(req.headers['accept-encoding'] || '')) {
        let z = GZ.get(full);
        if (!z || z.etag !== etag) { z = { etag, data: zlib.gzipSync(body, { level: 6 }) }; GZ.set(full, z); }
        body = z.data; head['Content-Encoding'] = 'gzip'; head.Vary = 'Accept-Encoding';
      }
      head['Content-Length'] = body.length;
      res.writeHead(200, head);
      return res.end(req.method === 'HEAD' ? undefined : body);
    }
    json(res, 404, { error: 'Not found' });
  } catch (e) {
    console.error(e);
    if (!res.headersSent) json(res, 400, { error: 'Bad request' });
  }
});

// forget lobbies nobody has been connected to for 30 minutes
setInterval(() => {
  const now = Date.now();
  for (const lobby of lobbies.values()) if (!lobby.members.some(online) && lobby.members.every((m) => now - m.lastSeen > 30 * 60e3)) closeLobby(lobby, 'idle');
}, 60e3);

server.listen(PORT, '127.0.0.1', () => console.log(`Miracleborn server on http://127.0.0.1:${PORT}`));
