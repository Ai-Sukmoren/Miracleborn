// Renders poster.html to a PNG at 1080×1350 (Instagram / Facebook portrait). Run: node render.mjs
import { createRequire } from 'module'; const require = createRequire('C:/Users/User/lemo-opuscar/package.json');
import { pathToFileURL } from 'node:url';
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 })).newPage();
await p.goto(pathToFileURL(process.cwd() + '/poster.html').href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1500);
await p.screenshot({ path: 'support-poster.png' }); await b.close(); console.log('support-poster.png');
