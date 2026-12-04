// node tools/tests/tutorial3.cjs: starts the tutorial in English, Thai and Chinese, steps through the intro cards and the
// first tips (roll, choose a hex), and screenshots them. Fails on page errors or on English left in a Thai/Chinese tip.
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
    for(const lang of ['en','th','zh']){
      const page=await (await browser.newContext({viewport:{width:1300,height:950}})).newPage();
      page.on('pageerror',e=>errors.push(lang+': '+e.message));
      await page.goto(`http://127.0.0.1:${server.address().port}/?lang=${lang}`);await page.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
      await page.locator('.splash').click();await page.click('#tut');
      // intro cards (if the tutorial starts with them), then tips until the hex choice
      const seen=[];
      for(let i=0;i<400;i++){
        const st=await page.evaluate(()=>{
          const sc=document.querySelector('.scene');if(sc){const t=sc.querySelector('.big')?.textContent||'';sc.click();return 'scene:'+t}
          const co=document.querySelector('.coach');if(co){const t=co.querySelector('h4').textContent+' | '+co.querySelector('p:not(.kicker)').textContent;return 'coach:'+t}
          if(Array.isArray(PICKING)&&PICKING.length)return 'pick';
          const rb=document.getElementById('rollBtn');if(rb){rb.click();return 'roll'}
          const b=document.querySelector('.veil button.primary:not(:disabled)')||document.querySelector('.veil button:not(:disabled)');if(b){b.click();return 'modal'}
          return null});
        if(st&&st.startsWith('scene:')&&!seen.includes(st)){seen.push(st);}
        if(st&&st.startsWith('coach:')){seen.push(st);await page.screenshot({path:path.join(root,`screenshots/tutorial-${lang}-${seen.filter(x=>x.startsWith('coach')).length}.png`)});await page.click('.coach [data-ok]');}
        if(st==='pick'){await page.waitForTimeout(400);break}
        await page.waitForTimeout(st?120:200);
      }
      console.log(lang,JSON.stringify(seen,null,0).slice(0,1500));
      if(lang!=='en') for(const s of seen.filter(x=>x.startsWith('coach'))) assert(!/[A-Za-z]{5,}/.test(s.slice(6).replace(/Crownhold|Cadenza|Critical Strike|Strike|Plantstism|Toll|Renown|Roll and move/g,'')),`English left in ${lang}: ${s}`);
      await page.context().close();
    }
  }finally{console.log('errors',JSON.stringify(errors));await browser.close();server.close()}
  assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exit(1)});
