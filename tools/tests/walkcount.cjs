const {chromium}=require('C:/Users/User/lemo-opuscar/node_modules/playwright-core');const http=require('http'),fs=require('fs'),path=require('path');
const root='C:/Users/User/Desktop/Miracleborn';
const server=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0])==='/'?'index.html':decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.end(d)})}).listen(0,async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});const pg=await b.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(`http://127.0.0.1:${server.address().port}/`);await pg.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
await pg.locator('.splash').click();await pg.check('#sk');await pg.click('#go');await pg.waitForSelector('#rollBtn',{timeout:20000});
console.log(await pg.evaluate(()=>{const p=__mb.S.players[0];const out=[];for(let n=1;n<=10;n++){const t=performance.now();const w=hexWalks(p,n);const ring=[...hexReach(p,n).cost.values()].filter(c=>c===n).length;out.push(`roll ${n}: ${w.size} hexes (old ring ${ring}) ${Math.round(performance.now()-t)}ms`)}return out.join('\n')}));
console.log('errors',errs);await b.close();server.close();});
