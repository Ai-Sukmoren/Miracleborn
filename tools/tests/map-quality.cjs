// node tools/tests/map-quality.cjs <playwright-core path>
const {chromium}=require(process.argv[2]||'playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../..');
const server=http.createServer((req,res)=>{
  let route=decodeURIComponent(req.url.split('?')[0]);
  if(route.startsWith('/api/')){res.writeHead(404);return res.end('{}')}
  const file=path.join(root,route==='/'?'index.html':route);
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.setHeader('Content-Type',file.endsWith('.html')?'text/html':file.endsWith('.webp')?'image/webp':'application/octet-stream');
  const content=file.endsWith('.html')?fs.readFileSync(file,'utf8').replace('<head>','<head><base href="/">'):fs.readFileSync(file);
  res.end(content);
});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  const results=[];
  try{
    for(const [tag,url,mobile] of [['before','/backups/index-before-map-quality.html',false],['after','/',false],['mobile','/',true]]){
      const context=await browser.newContext({viewport:mobile?{width:390,height:844}:{width:1440,height:1000},deviceScaleFactor:1,isMobile:mobile,hasTouch:mobile});
      const page=await context.newPage(),errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      page.on('console',msg=>{if(/Shader Error|VALIDATE_STATUS|Error compiling|WebGL.*INVALID/i.test(msg.text()))errors.push(msg.text())});
      await page.addInitScript(()=>{
        let seed=15483;Math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
        localStorage.setItem('mb-gfx',JSON.stringify({preset:matchMedia('(pointer:coarse)').matches?'medium':'high',showFps:true}));
      });
      await page.goto(`http://127.0.0.1:${server.address().port}${url}`);
      await page.waitForFunction(()=>window.__mb&&B3);
      await page.locator('.splash').click();await page.check('#sk');await page.click('#go');
      await page.waitForTimeout(6500);
      await page.screenshot({path:path.join(root,`screenshots/map-quality-${tag}.png`),fullPage:mobile});
      const stats=await page.evaluate(()=>({stats:B3.stats(),fps:document.querySelector('.fpschip').textContent,checks:__mb.runChecks().filter(c=>!c.ok),terrain:!!B3.scene().getObjectByName('detailed-terrain'),roads:!!B3.scene().getObjectByName('stone-roads'),hex:!!B3.scene().getObjectByName('hex-board')}));
      assert.deepEqual(stats.checks,[]);
      if(tag!=='before'){
        assert(stats.terrain&&(stats.roads||stats.hex)); // the hex board (Season 0 handoff) has no roads
        assert.equal(stats.stats.pr,mobile?1:1.5);
        await page.evaluate(()=>GFX.preset('low'));await page.waitForTimeout(1200);
        assert.equal(await page.evaluate(()=>B3.stats().pr),.75);
        // Map topology and picking still exist after a graphics preset change.
        assert(await page.evaluate(()=>S.nodes.every(n=>n.adj.every(i=>S.nodes[i].adj.includes(n.id)))));
        await page.evaluate(()=>{GFX.preset('high');S.round=7;});await page.waitForTimeout(1600);
        await page.screenshot({path:path.join(root,`screenshots/map-quality-${tag}-night.png`)});
      }
      assert.deepEqual(errors,[]);
      results.push({tag,...stats,errors});await context.close();
    }
    fs.writeFileSync(path.join(root,'screenshots/map-quality-results.json'),JSON.stringify(results,null,2));
    console.log(JSON.stringify(results,null,2));
  }finally{await browser.close();server.close()}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
