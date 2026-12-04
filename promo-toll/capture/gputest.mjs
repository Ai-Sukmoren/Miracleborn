import { createRequire } from 'module'; const require = createRequire('C:/Users/User/lemo-opuscar/package.json');
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = 'C:/Users/User/Desktop/Miracleborn';
const T = { '.html': 'text/html', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = path.join(root, u === '/' ? 'index.html' : u); try { const d = fs.readFileSync(f); r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); } catch { r.writeHead(404); r.end(); } }).listen(0);
const pw = require('playwright-core');
for (const args of [['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-webgpu'], ['--use-angle=swiftshader']]) {
  const b = await pw.chromium.launch({ args, headless: true });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
  await p.goto('http://127.0.0.1:' + srv.address().port + '/index.html'); await p.waitForTimeout(2500);
  await p.click('.splash'); await p.waitForTimeout(800);
  await p.check('#sk'); await p.click('#go');
  for (let i = 0; i < 30; i++) { if (await p.$('#rollBtn')) break; await p.evaluate(() => { const b = [...document.querySelectorAll('.veil .choices button:not(:disabled)')]; if (b.length) b[0].click(); }); await p.waitForTimeout(300); }
  await p.waitForTimeout(5000);
  const info = await p.evaluate(() => { const c = document.createElement('canvas').getContext('webgl'); const d = c && c.getExtension('WEBGL_debug_renderer_info'); return { r: d ? c.getParameter(d.UNMASKED_RENDERER_WEBGL) : '?', fps: [...document.querySelectorAll('*')].map(e => e.childElementCount === 0 ? e.textContent : '').find(t => /\d+\s*FPS/.test(t)) }; });
  console.log(args[0], info); await b.close();
}
srv.close();
