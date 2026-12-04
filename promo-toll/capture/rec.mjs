// Records the real game in headless Chrome on the GPU (D3D11), as JPEG frames with timestamps (CDP screencast),
// then turns each clip into a constant 24 fps image sequence with ffmpeg.
import { createRequire } from 'module'; const require = createRequire('C:/Users/User/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
export const GAME = 'C:/Users/User/Desktop/Miracleborn';
export const OUT = 'C:/Users/User/Desktop/Miracleborn/promo-toll/edit/clips';
const T = { '.html': 'text/html', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json', '.js': 'text/javascript', '.ico': 'image/x-icon', '.gif': 'image/gif' };

export async function openGame({ w = 1920, h = 1080 } = {}) {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = path.join(GAME, u === '/' ? 'index.html' : u); if (!f.startsWith(path.normalize(GAME)) || /promo-toll|backups|docs|server/.test(u)) { r.writeHead(404); return r.end(); } try { const d = fs.readFileSync(f); r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(0);
  const pw = require('playwright-core');
  const browser = await pw.chromium.launch({ headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--force-device-scale-factor=1'] });
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  // a clean, deterministic-ish session: no saved game, tips already seen, fast rivals
  await ctx.addInitScript(() => { try { localStorage.clear(); localStorage.setItem('mb-fullscreen', 'off'); } catch {} });
  const page = await ctx.newPage();
  const errs = []; page.on('pageerror', (e) => errs.push(e.message));
  await page.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
  // hide debugging chrome that a player would not see in a trailer: the FPS readout
  await page.addStyleTag({ content: '.fps, #fps, [class*="fpsc"] { display: none !important; }' });
  const cdp = await ctx.newCDPSession(page);
  return { browser, page, cdp, srv, errs, close: async () => { await browser.close(); srv.close(); } };
}

// start recording a clip; returns stop() which writes clips/<name>/f_00001.jpg… at 24 fps and returns the frame count
export async function record(g, name) {
  const dir = path.join(OUT, name, 'raw'); fs.rmSync(path.join(OUT, name), { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const frames = [];
  const on = async (f) => { const i = frames.length; const file = path.join(dir, `r_${String(i).padStart(5, '0')}.jpg`); fs.writeFileSync(file, Buffer.from(f.data, 'base64')); frames.push({ file, t: f.metadata.timestamp }); try { await g.cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch {} };
  g.cdp.on('Page.screencastFrame', on);
  await g.cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
  const t0 = Date.now();
  return async () => {
    await g.cdp.send('Page.stopScreencast'); g.cdp.off('Page.screencastFrame', on);
    const secs = (Date.now() - t0) / 1000;
    if (frames.length < 2) throw new Error(`clip ${name}: no frames`);
    // constant 24 fps: for every output tick, the latest captured frame at or before it
    const out = path.join(OUT, name); const start = frames[0].t, n = Math.floor((frames.at(-1).t - start) * 24);
    let k = 0;
    for (let i = 0; i < n; i++) { const tt = start + i / 24; while (k + 1 < frames.length && frames[k + 1].t <= tt) k++; fs.copyFileSync(frames[k].file, path.join(out, `f_${String(i + 1).padStart(5, '0')}.jpg`)); }
    const fps = frames.length / (frames.at(-1).t - start);
    fs.rmSync(dir, { recursive: true, force: true });
    console.log(`clip ${name}: ${n} frames (${(n / 24).toFixed(1)} s), captured at ${fps.toFixed(1)} fps over ${secs.toFixed(1)} s`);
    return n;
  };
}
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
