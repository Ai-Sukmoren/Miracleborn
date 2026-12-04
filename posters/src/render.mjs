// Renders the notice posters (1080×1350) into ../ : node posters/src/render.mjs
import { createRequire } from 'module'; const require = createRequire('C:/Users/User/lemo-opuscar/package.json');
import { pathToFileURL } from 'node:url'; import path from 'node:path';
const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/(\w:)/, '$1'));
const pw = require('playwright-core'); const b = await pw.chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 })).newPage();
for (const name of ['event-cactus', 'donate']) {
  await p.goto(pathToFileURL(path.join(here, name + '.html')).href); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1200);
  await p.screenshot({ path: path.join(here, '..', name + '.png') }); console.log('posters/' + name + '.png');
}
await b.close();
