// node tools/tests/pvpskin.cjs: the challenged player's Attack uses the timing bar; your account skin shows in the game
const {chromium}=require(process.argv[2]||'C:/Users/User/lemo-opuscar/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..');
const server=http.createServer((req,res)=>{let route=decodeURIComponent(req.url.split('?')[0]);if(route.startsWith('/api/')){res.writeHead(404);return res.end('{}')}
  const file=path.join(root,route==='/'?'index.html':route);if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.end(file.endsWith('.html')?fs.readFileSync(file,'utf8').replace('<head>','<head><base href="/">'):fs.readFileSync(file));});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const errors=[];
  try{
    const page=await (await browser.newContext({viewport:{width:1300,height:950}})).newPage();
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/`);await page.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
    await page.locator('.splash').click();await page.check('#sk');await page.click('#go');await page.waitForSelector('#rollBtn',{timeout:30000});
    // 1. the challenged player's screen: Attack opens the timing bar, and the move comes back marked
    const pending=page.evaluate(()=>mirrorAsk(duelOptions({phase:'offense',job:'dreamer',pots:0}),{vs:'Rival',hp:80,maxHp:100,vsHp:90,vsMax:100}));
    await page.waitForSelector('.mirror .acts button');
    await page.click('.mirror .acts button:first-child');
    await page.waitForSelector('.mirror .tbar');await page.waitForTimeout(150);
    await page.screenshot({path:path.join(root,'screenshots/pvp-defender-timing.png')});
    await page.dispatchEvent('.mirror .tbar','pointerdown');
    const move=await pending;console.log('defender move',move);assert(/^attack(:crit)?$/.test(move));
    await page.evaluate(()=>mirrorClose());
    // 2. the host turns it into a critical
    const parsed=await page.evaluate(async()=>{const keep=duelPick;duelPick=async()=>'attack:crit';const a=await duelAct({seat:1,hp:50,maxHp:100,items:[]},{name:'P',hp:50,maxHp:100},{phase:'offense'});
      duelPick=async()=>'defend:crit';const b=await duelAct({seat:1,hp:50,maxHp:100,items:[]},{name:'P',hp:50,maxHp:100},{phase:'defense'});duelPick=keep;return {a,b};});
    console.log('parsed',JSON.stringify(parsed));assert(parsed.a.act==='attack'&&parsed.a.crit&&parsed.b.act==='defend'&&!parsed.b.crit);
    // 3. a critical from the other side hits harder
    const dmg=await page.evaluate(()=>{const S=__mb.S,mk=()=>Object.assign(newPlayer('X',COLORS[0],true),{atk:5,def:2});const r={};for(const c of [false,true]){let t=0;for(let k=0;k<40;k++){const x=mk(),y=mk();battleReset(x);battleReset(y);x.crit=c;const hp=y.hp;exchange(x,'attack',y,'defend',()=>{});t+=hp-y.hp;}r[c]=t;}return r;});
    console.log('damage normal/crit',JSON.stringify(dmg));assert(dmg.true>dmg.false);
    // 4. the skin from your account is worn in the game (and the portrait opens the Wardrobe)
    const skin=await page.evaluate(()=>{const S=__mb.S,p=S.players[ME],av=avatarOf(p),id=Object.keys(SKINS).find(k=>SKINS[k].ch===av);
      ACC.user={skinOf:{[av]:id},skins:{[id]:1}};syncMySkin();const worn=p.skin===id;
      const shown=!!document.querySelector('#sheet .who .tok img[style*="filter"]');const tok=document.querySelector('#sheet .who .tok').getAttribute('role');
      ACC.user=null;return {id,worn,shown,tok};});
    console.log('skin',JSON.stringify(skin));assert(skin.worn&&skin.shown&&skin.tok==='button');
    await page.waitForTimeout(1500);
    const failed=await page.evaluate(()=>__mb.runChecks().filter(c=>!c.ok).map(c=>c.name));console.log('rule checks failing',JSON.stringify(failed));assert.deepEqual(failed,[]);
  }finally{console.log('errors',JSON.stringify(errors));await browser.close();server.close()}
  assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exit(1)});
