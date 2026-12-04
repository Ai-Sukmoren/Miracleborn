// node tools/tests/i18n-miss.cjs: opens the new screens (hex map, life jobs, special hexes) in Thai and Chinese and lists
// any text still in English. Writes screenshots/i18n-miss-<lang>.json
const {chromium}=require(process.argv[2]||'C:/Users/User/lemo-opuscar/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const root=path.resolve(__dirname,'../..');
const server=http.createServer((req,res)=>{let route=decodeURIComponent(req.url.split('?')[0]);if(route.startsWith('/api/')){res.writeHead(404);return res.end('{}')}
  const file=path.join(root,route==='/'?'index.html':route);if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.end(file.endsWith('.html')?fs.readFileSync(file,'utf8').replace('<head>','<head><base href="/">'):fs.readFileSync(file));});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const out={};
  for(const lang of (process.argv[3]||'th,zh').split(',')){
    const page=await (await browser.newContext({viewport:{width:1300,height:950}})).newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/?lang=${lang}`);await page.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
    await page.locator('.splash').click();await page.check('#sk');await page.click('#go');await page.waitForSelector('#rollBtn',{timeout:30000});
    const miss=await page.evaluate(async(lang)=>{
      const found=new Set(), S=__mb.S, p=S.players[0]; ACTOR=p;
      const wait=(ms)=>new Promise(r=>setTimeout(r,ms));
      const grab=()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const n=w.currentNode,el=n.parentElement;if(!el||el.closest('script,style,.log,.npclog,[data-nozh],.bgname'))continue;const r=el.getBoundingClientRect();if(!r.width)continue;const t=n.nodeValue.trim().replace(/\s+/g,' ');if(/[A-Za-z]{3,}/.test(t)&&!/^(FPS|HP|ATK|DEF|INT|SPD|ESS|Lv|Miracleborn|Plantstism)\b/.test(t))found.add(t)}};
      const close=async()=>{for(let i=0;i<8;i++){const b=[...document.querySelectorAll('.veil button:not(:disabled), .coach [data-ok]')];if(!b.length)return;grab();b[b.length-1].click();await wait(120)}};
      const run=async(fn)=>{const pr=fn();await wait(500);grab();await close();await pr;await wait(200);};
      p.mats={herb:9,sap:5,log:6,cotton:6,ore:6,stone:3,fish:5,hide:4,ingot:3,leather:2,cloth:2,silk:2,moonleaf:2,gem:1,pearl:1,bone:2,fang:2,venom:1};
      p.goods={stool:1,'silkscarf+':1}; p.gear.weapon='ironsword'; p.wear={weapon:12}; p.items.push('lockpick'); p.licQuest={job:'weaver',need:2,have:1};
      lifeOf(p,'botanist').lv=4; lifeOf(p,'weaver').lic=true; lifeOf(p,'weaver').lv=12;
      renderAll(); await wait(300); grab();
      // the move hint and landing captions
      const steps=4; const pr=hexMove(p,steps); await wait(600); grab(); pickResolve(PICKING[0]); await pr; await wait(300);
      for(const n of S.nodes.filter((n,i,a)=>a.findIndex(m=>m.terrain===n.terrain&&m.type===n.type)===i).slice(0,40)){p.node=n.id;landCaption(p);}
      await wait(200); grab();
      await run(()=>workshop(p));
      await run(()=>craftMenu(p,'weaver'));
      await run(()=>craftOne(p,LIFE_RECIPES.find(r=>r.out==='silkscarf')));
      await run(()=>sellGoods(p));
      await run(()=>guildHall(p));
      const res=S.nodes.find(n=>n.type==='resource'); S.gather||placeGather(); p.node=res.id; await run(()=>gatherAt(p,true));
      for(const f of [camp,lootBox,lockedChest,bossHex,portal]) { p.node=S.nodes.find(n=>n.type===({camp:'camp',lootBox:'lootbox',lockedChest:'locked',bossHex:'boss',portal:'portal'})[f.name]).id; await run(()=>f(p)); }
      p.items=p.items.filter(x=>x!=='lockpick'); await run(()=>lockedChest(p));
      // a Timing Box
      const tb=craftTiming('Craft Silk Scarf',30); await wait(300); grab(); document.querySelector('.veil .tbar').dispatchEvent(new PointerEvent('pointerdown')); await tb;
      // toasts and the build notes
      wearGear(Object.assign(p,{wear:{weapon:11}})); await wait(300); grab();
      ACC.user=null; inGameWardrobe(); await wait(300); grab();
      await run(()=>notes());
      return [...found];
    },lang);
    out[lang]={miss,errors};console.log(lang,'untranslated',miss.length,'errors',errors.length);
    await page.context().close();
  }
  fs.writeFileSync(path.join(root,'screenshots/i18n-miss.json'),JSON.stringify(out,null,1));
  await browser.close();server.close();
})().catch(e=>{console.error(e);process.exit(1)});
