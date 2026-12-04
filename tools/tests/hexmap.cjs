// node tools/tests/hexmap.cjs [playwright-core path]: Season 0 handoff (hex map, life jobs) smoke test
const {chromium}=require(process.argv[2]||'C:/Users/User/lemo-opuscar/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const root=path.resolve(__dirname,'../..');
const server=http.createServer((req,res)=>{
  let route=decodeURIComponent(req.url.split('?')[0]);
  if(route.startsWith('/api/')){res.writeHead(404);return res.end('{}')}
  const file=path.join(root,route==='/'?'index.html':route);
  if(!file.startsWith(root+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end()}
  res.setHeader('Content-Type',file.endsWith('.html')?'text/html':file.endsWith('.webp')?'image/webp':'application/octet-stream');
  res.end(file.endsWith('.html')?fs.readFileSync(file,'utf8').replace('<head>','<head><base href="/">'):fs.readFileSync(file));
});
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
  try{
    for(const mobile of [false,true]){
      const ctx=await browser.newContext({viewport:mobile?{width:390,height:844}:{width:1440,height:1000},isMobile:mobile,hasTouch:mobile});
      const page=await ctx.newPage(),errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      page.on('console',m=>{if(m.type()==='error'&&!/Failed to load resource|favicon|net::/.test(m.text()))errors.push(m.text())});
      await page.addInitScript(()=>localStorage.setItem('mb-gfx',JSON.stringify({preset:'medium',showFps:true})));
      await page.goto(`http://127.0.0.1:${server.address().port}/`);
      await page.waitForFunction(()=>window.__mb&&typeof B3!=='undefined');
      await page.locator('.splash').click();await page.check('#sk');await page.click('#go');
      await page.waitForTimeout(5000);
      const r=await page.evaluate(()=>{
        const bad=__mb.runChecks().filter(c=>!c.ok).map(c=>c.name);
        const S=__mb.S, by={}; S.nodes.forEach(n=>{by[n.terrain]=(by[n.terrain]||0)+1});
        const types={}; S.nodes.forEach(n=>{types[n.type]=(types[n.type]||0)+1});
        return {bad,hex:S.nodes[0].hex,nodes:S.nodes.length,terrain:by,types,board:!!(B3&&B3.scene().getObjectByName('hex-board')),village:S.nodes[S.players[0].node].type};
      });
      console.log(mobile?'MOBILE':'DESKTOP',JSON.stringify(r));
      await page.screenshot({path:path.join(root,`screenshots/hexmap-${mobile?'mobile':'desktop'}.png`)});
      console.log('errors',JSON.stringify(errors));
      await ctx.close();
    }
  }finally{await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exit(1)});
