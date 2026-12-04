// node tools/tests/skinboard.cjs: a signed-in player's skin shows on the 3D board piece, the sheet and in battle
const {chromium}=require(process.argv[2]||'C:/Users/User/lemo-opuscar/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),http=require('node:http');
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
    const info=await page.evaluate(()=>{const S=__mb.S,p=S.players[ME];return {ME,avatar:p.avatar,avatarOf:avatarOf(p),skin:p.skin,human:p.human};});
    console.log('player',JSON.stringify(info));
    const shot=async(name)=>{const at=await page.evaluate(()=>nodeScreen(__mb.S.players[ME].node));await page.screenshot({path:path.join(root,`screenshots/skin-${name}.png`),clip:{x:Math.max(0,at.x-250),y:Math.max(0,at.y-250),width:500,height:450}});};
    for(let k=0;k<5;k++){await page.click('[data-z="in"]');await page.waitForTimeout(200);}
    await page.waitForTimeout(1500);await shot('before');
    const r=await page.evaluate(()=>{const p=__mb.S.players[ME],av=avatarOf(p),id=`${av}_cactus`;ACC.user={skinOf:{[av]:id},skins:{[id]:1}};syncMySkin();return {av,id,worn:p.skin};});
    console.log('wear',JSON.stringify(r));
    await page.waitForTimeout(1500);await shot('after');
  } finally { console.log('errors',JSON.stringify(errors)); await browser.close(); server.close(); }
})();
