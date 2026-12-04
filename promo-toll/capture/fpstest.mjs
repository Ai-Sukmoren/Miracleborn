import { openGame, record, sleep } from './rec.mjs';
const g = await openGame(); await sleep(2500);
const stop = await record(g, 'test'); await sleep(4000); await stop();
await g.close();
