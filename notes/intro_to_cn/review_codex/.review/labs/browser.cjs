const path=require('node:path'),{chromium}=require(path.join(path.dirname(process.execPath),'../node_modules/playwright'));
const [chrome,url,spec,w,h,shot]=process.argv.slice(2);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:chrome,chromiumSandbox:true,args:['--disable-background-networking','--disable-sync','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-extensions']});
 try{
 const page=await browser.newPage({viewport:{width:Number(w),height:Number(h)},colorScheme:spec.includes('dark')?'dark':'light'});
 page.on('pageerror',e=>console.log('PAGE ERROR',e.message));
 page.on('console',e=>{if(e.type()==='error')console.log('console',e.text().slice(0,150))});
 await page.route(/^https?:/,r=>r.abort());
 if(spec.endsWith('-final')){
   const {pathToFileURL}=require('node:url');
   const assert=require('node:assert/strict');
   const src=pathToFileURL(path.resolve('複習包.html')).href;
   const loc=x=>page.locator(x);
   const frame=page.frameLocator('#lframe'),f=x=>frame.locator(x);
   page.setDefaultTimeout(6500);
   await page.setViewportSize({width:+spec.split('-')[0],height:844});
   await page.goto(src);
   await loc('.cnBtns [data-act=nav]').click();
   await loc('.cnReadBtn').first().click();
   await loc('.crPhoto img').evaluate(i=>i.decode());
   assert((await loc('.crPhoto img').getAttribute('src')).startsWith('原頁/'));
   assert((await loc('.crLinks a').getAttribute('href')).includes('materials/L1_1_intro_pre.pdf#page=1'));
   await loc('.crClose').click();
   await loc('.cnUnit summary').first().click();
   await loc('.cnUnit .cnIntro .cnReadBtn').nth(0).click();
   await loc('.crNext').click();await loc('.crPhoto img').evaluate(i=>i.decode());
   await loc('.crJump').click();
   await loc('[data-tour=skip]').click();
   await f('section:not([hidden]) [data-letter=A]').click();
   await f('section:not([hidden]) .wrong').waitFor();
   await f('section:not([hidden]) [data-letter=B]').click();
   await f('section:not([hidden]) .key').waitFor();
   await f('.play').click();
   await f('section:not([hidden]) h2').filter({hasText:'邊緣、接取與核心'}).waitFor({timeout:17000});
   assert(await f('.next').isDisabled());
   await f('.play').click();
   await f('select').selectOption('3');
   await f('section:not([hidden]) input').fill('2');
   await f('section:not([hidden]) input').press('Enter');
   await f('section:not([hidden]) .key').waitFor();
   await f('section:not([hidden]) .source').click();
   await f('.sourceLayer img').evaluate(i=>i.decode());
   await f('.magnify').click();assert(await f('.zoom.big').isVisible());
   await f('.close').click();
   await page.waitForTimeout(400);
   await page.reload();
   await f('section:not([hidden]) .key').filter({hasText:'= 2'}).waitFor();
   await f('.menu').click();
   assert((await loc('.cnResult').first().textContent()).includes('2 / 8'));
   await loc('.cnReadBtn').first().click();
   assert.equal(await loc('.crPage').inputValue(),'1');
   await loc('.crPage').selectOption('879');
   await loc('.crPhoto img').evaluate(i=>i.decode());
   assert((await loc('.crPhoto img').getAttribute('src')).endsWith('L13_security_pre-49.jpg'));
   await loc('.crJump').click();
   await f('section:not([hidden]) h2').filter({hasText:'憑證到底證明誰'}).waitFor();
   console.log('ALL PASS real file, navigation, original files, replay, answer, zoom, reload, lecture jump');
   return;
 }
 await page.goto(url);
 await page.waitForFunction(()=>/ALL PASS|ERROR/.test(document.body.innerText),null,{timeout:95000});
 if(shot==='y'){
   await page.waitForTimeout(1000);
   await page.frames()[1].locator('body').screenshot({path:path.join(__dirname,spec+'.png'),animations:'disabled',timeout:4500});
 }
 console.log(await page.locator('body').innerText());
 }finally{await browser.close()}
})().catch(e=>{console.log('ERROR',e.stack);process.exitCode=1});
