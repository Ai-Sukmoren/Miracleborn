// Run: node tools/tests/redesign.cjs <path-to-playwright-core>
const { chromium } = require(process.argv[2] || 'playwright-core');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
for (const match of html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)) {
  if (match[1].trim()) new vm.Script(match[1]);
}
console.log('All inline JavaScript parses.');
(async () => {
  const browser = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless:true, args:['--autoplay-policy=no-user-gesture-required']});
  try {
    const page = await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];
    page.on('pageerror', e=>errors.push(e.message));
    await page.goto('file:///' + path.join(root,'index.html').replaceAll('\\','/'));
    await page.waitForFunction(()=>window.__mb && Object.keys(ANIM_URL).length === ART.meta.anims.rects.length);
    await page.locator('.splash').click();
    await page.locator('#go').waitFor();
    await page.screenshot({path:path.join(root,'screenshots/redesign-selection.png')});
    const data = await page.evaluate(() => {
      const states=['idle','attack','hurt','death'];
      for(let ch=0;ch<6;ch++) for(const state of states) {
        if(ANIM[ch].sets[state].length!==4) throw Error(`${ch} missing ${state}`);
      }
      const host=document.createElement('div');host.id='redesign-test';
      host.style='position:fixed;inset:0;z-index:999999;background:#172234;display:grid;grid-template-columns:repeat(6,1fr);align-content:center';
      host.innerHTML=Array.from({length:6},(_,i)=>`<div class="fighter" data-test="${i}">${charAnimHtml(i)}</div>`).join('');
      document.body.append(host);
      return {heroes:ANIM.slice(0,6).map(a=>a.pixelArt),monsters:ANIM.length-6,checks:window.__mb.runChecks().filter(c=>!c.ok)};
    });
    assert(data.heroes.every(Boolean));assert.equal(data.monsters,3);
    console.log(JSON.stringify(data));
    for(const state of ['attack','hurt','death']) {
      await page.evaluate(state=>document.querySelectorAll('#redesign-test .fighter').forEach(e=>{if(!charPlay(e,state))throw Error('Failed '+state)}),state);
      await page.waitForTimeout(650);
      const poses=await page.evaluate(()=>Array.from(document.querySelectorAll('#redesign-test .charanim'),e=>({state:e.dataset.anim,src:e.src,ch:+e.dataset.char,frame:+e.dataset.k,loaded:e.complete&&e.naturalWidth>0}))) ;
      assert(poses.every(p=>p.loaded));
      assert(poses.every(p=>p.state===(state==='death'?'death':'idle')));
      if(state==='death'){
        assert(await page.evaluate(()=>Array.from(document.querySelectorAll('#redesign-test .charanim')).every(e=>e.src===ANIM_URL[ANIM[+e.dataset.char].sets.death[3]])));
        await page.screenshot({path:path.join(root,'screenshots/redesign-death.png')});
      }
      console.log(`${state}: all six load, play, and ${state==='death'?'hold final frame':'return to idle'}`);
    }
    await page.evaluate(()=>document.querySelector('#redesign-test').remove());
    const mirrorResult=await page.evaluate(async()=>{
      const me={...window.__mb.S.players[0],avatar:0,hp:90,maxHp:90};
      const foe={...me,name:'Redesign rival',avatar:1};
      const d={me,foe,meHp:90,meMax:90,foeHp:90,foeMax:90,round:0,party:[]};
      mirrorOpen(d);mirrorDraw();
      const outcome={...d,meHp:0};
      await mirrorPlay([{to:'me',dmg:90}],outcome);
      const animated=document.querySelector('#ma > .charanim')?.dataset.anim;
      MIRROR.d=outcome;mirrorDraw();
      const held=document.querySelector('#ma > .charanim')?.dataset.anim;
      mirrorClose();return {animated,held};
    });
    assert.deepEqual(mirrorResult,{animated:'death',held:'death'});
    console.log('Multiplayer knockout plays death and keeps it after redraw.');
    await page.check('#sk');await page.click('#go');
    await page.waitForTimeout(2300);
    await page.screenshot({path:path.join(root,'screenshots/redesign-board.png')});
    await page.evaluate(()=>{
      const p=window.__mb.S.players[0];
      window.__redesignBattle=window.__mb.fn.battle(p,{kind:'monster',name:'Animation test goblin',art:6,hp:200,maxHp:200,atk:1,def:1,int:1,spd:1,region:'heart'});
    });
    await page.locator('.battleveil').waitFor();
    await page.screenshot({path:path.join(root,'screenshots/redesign-battle.png')});
    assert.equal(errors.length,0,errors.join('\n'));
    console.log('Selection, board, battle render; no page errors.');
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
