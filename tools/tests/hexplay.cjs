// node tools/tests/hexplay.cjs: plays turns on the hex map, then exercises the Guild Hall, Workshop and Timing Box
const {chromium}=require(process.argv[2]||'C:/Users/User/lemo-opuscar/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..');
const server=http.createServer((req,res)=>{let route=decodeURIComponent(req.url.split('?')[0]);if(route.startsWith('/api/')){res.writeHead(404);return res.end('{}')}
  const file=path.join(root,route==='/'?'index.html':route);if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.setHeader('Content-Type',file.endsWith('.html')?'text/html':file.endsWith('.webp')?'image/webp':'application/octet-stream');
  res.end(file.endsWith('.html')?fs.readFileSync(file,'utf8').replace('<head>','<head><base href="/">'):fs.readFileSync(file));});
const shot=(page,n)=>page.screenshot({path:path.join(root,`screenshots/hexplay-${n}.png`)});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  const errors=[];
  try{
    const page=await (await browser.newContext({viewport:{width:1440,height:1000}})).newPage();
    page.on('pageerror',e=>errors.push(e.message));
    await page.addInitScript(()=>localStorage.setItem('mb-gfx',JSON.stringify({preset:'medium',showFps:true})));
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
    await page.locator('.splash').click();await page.check('#sk');await page.click('#go');
    await page.waitForSelector('#rollBtn',{timeout:20000});
    // 1. a human turn: roll, see the reachable hexes, pick the farthest
    await page.click('#rollBtn');
    await page.waitForFunction(()=>Array.isArray(PICKING)&&PICKING.length>0,null,{timeout:20000});
    await page.waitForTimeout(700);await shot(page,'1-reach');
    const pickInfo=await page.evaluate(()=>{const S=__mb.S,p=S.players[0],steps=+document.querySelector('#actions .hint').textContent.match(/Walk all (\d+)/)[1];
      const cost=new Map([...hexWalks(p,steps)].map(([id,pa])=>[id,pa.length]));const stops=hexStops(p,steps);const ok=PICKING.length===stops.length&&PICKING.every(id=>stops.includes(id));
      const far=PICKING.reduce((a,b)=>cost.get(b)>cost.get(a)?b:a);const from=p.node;pickResolve(far);return {steps,n:PICKING?.length,ok,far,from,cost:cost.get(far)};});
    console.log('pick',JSON.stringify(pickInfo));assert(pickInfo.ok);
    // 2. play on: answer every dialog, stop timing boxes, until round 4
    for(let i=0;i<2500;i++){
      const st=await page.evaluate(()=>{
        const S=__mb.S;if(S.round>=4)return 'done';
        if(Array.isArray(PICKING)&&PICKING.length&&pickResolve){pickResolve(PICKING[Math.floor(Math.random()*PICKING.length)]);return 'pick'}
        const tb=document.querySelector('.veil .tbar');if(tb){tb.dispatchEvent(new PointerEvent('pointerdown'));return 'tbar'}
        const sc=document.querySelector('.scene');if(sc){sc.click();return 'scene'}
        const coachBtn=document.querySelector('.coach button');if(coachBtn){coachBtn.click();return 'coach'}
        const btns=[...document.querySelectorAll('.veil button:not(:disabled)')];
        if(btns.length){const t=document.querySelector('.veil h3')?.textContent||'';window.__cnt||={};window.__seen=window.__cnt[t]=(window.__cnt[t]||0)+1;
          const out=btns.find(x=>/^(Leave|Done|Keep walking|Not now|Back|Move on|Never mind)/.test(x.textContent.trim()));
          const b=btns.find(x=>x.dataset.s)||(window.__seen>2&&out)||btns.find(x=>x.dataset.a==='attack')||btns.find(x=>x.classList.contains('primary'))||btns[0];b.click();return 'modal'} // menus that loop (shops) are left on the second visit
        const roll=document.getElementById('rollBtn');if(roll){roll.click();return 'roll'}
        return null;});
      if(st==='done')break;await page.waitForTimeout(st?60:120);
    }
    const mid=await page.evaluate(()=>({screen:{actions:document.querySelector('#actions')?.textContent.slice(0,120),veil:document.querySelector('.veil')?.textContent.slice(0,160),busy,turn:__mb.S.turn,picking:PICKING&&PICKING.length},round:__mb.S.round,pos:__mb.S.players.map(p=>[p.name,p.node,__mb.S.nodes[p.node].terrain,__mb.S.nodes[p.node].type])}));
    console.log('after turns',JSON.stringify(mid));assert(mid.round>=4,'game kept going');
    await shot(page,'2-round4');
    // 3. life jobs: take a license quest, craft with the Timing Box, sell, repair
    const life=await page.evaluate(async()=>{
      const S=__mb.S,p=S.players[0],out={};
      const until=async(fn)=>{for(let i=0;i<200;i++){await new Promise(r=>setTimeout(r,40));if(fn())return}};
      ACTOR=p;
      // Guild Hall: choose the Weaver license quest
      const g=guildHall(p);await until(()=>document.querySelector('.veil .lifetab'));out.guild=!!document.querySelector('.veil .lifetab');
      [...document.querySelectorAll('.veil button')].find(b=>/Weaver license/.test(b.textContent)).click();await g;out.quest=p.licQuest&&p.licQuest.job;
      // craft cloth twice (Quick Craft); the license comes after the second success
      p.mats={cotton:40,cloth:0,silk:5,leather:3,ingot:3,heartwood:1,fish:9,herb:9};
      for(let k=0;k<30&&!lifeOf(p,"weaver").lic;k++){const c=craftOne(p,LIFE_RECIPES.find(r=>r.out==='cloth'));await until(()=>document.querySelector('.veil button.primary'));document.querySelector('.veil button.primary').click();await until(()=>!document.querySelector('.veil')||/fails/.test(document.querySelector('.veil h3')?.textContent||''));const f=document.querySelector('.veil button.primary');if(f)f.click();await c;}
      out.licensed=lifeOf(p,'weaver').lic;
      // a Timing Box craft (High Grade attempt on goods)
      lifeOf(p,'weaver').lv=11;const r=LIFE_RECIPES.find(r=>r.out==='silkscarf');
      const c=craftOne(p,r);await until(()=>document.querySelector('.veil button'));[...document.querySelectorAll('.veil button')].find(b=>/High Grade/.test(b.textContent)).click();
      await until(()=>document.querySelector('.veil .tb-track'));out.timingBox=!!document.querySelector('.veil .tb-perfect');document.querySelector('.veil .tbar').dispatchEvent(new PointerEvent('pointerdown'));
      await until(()=>!document.querySelector('.veil .tbar'));await new Promise(r=>setTimeout(r,200));const f=document.querySelector('.veil button.primary');if(f)f.click();await c;
      out.goods=JSON.stringify(p.goods||{});out.silkLeft=p.mats.silk;
      out.sheet=document.querySelector('#sheet .mats')?.textContent.slice(0,80);
      return out;});
    console.log('life',JSON.stringify(life));
    assert(life.guild&&life.quest==='weaver'&&life.licensed&&life.timingBox);
    await shot(page,'3-life');
  }finally{console.log('errors',JSON.stringify(errors));await browser.close();server.close()}
  assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exit(1)});
