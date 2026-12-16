const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const origin='http://127.0.0.1:8800';
const dir='astra-screens';
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 const errors=[];
 try {
  const page=await browser.newPage({locale:'ja-JP',reducedMotion:'no-preference'});
  page.setDefaultTimeout(5000);
  await page.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
  const screen=name=>page.screenshot({path:dir+'/'+name+'.png'});
  const nav=page.locator('#global-menu');
  const toggle=page.locator('.bt-bar .menu-toggle');
  const button=page.locator('#bt-home button.flight');
  for(const path of ['/','/books/','/products/','/columns/','/databases/','/tools/school-database/','/tools/university-database/','/about/']){
   const slug=path.slice(1,-1).replaceAll('/','-')||'home';
   try{
    await page.setViewportSize({width:1440,height:1000});
    await page.goto(origin+path,{waitUntil:'domcontentloaded'});
    await page.locator('.bt-bar').waitFor();
    assert.equal(await nav.locator('a.bt-link').count(),7);
    assert.equal(await nav.locator('[aria-current]').count(),1);
    if(path==='/'){
     await button.waitFor();
     assert.equal(await button.getAttribute('data-mode'),'playing');
     await button.click();
     assert.equal(await button.getAttribute('data-mode'),'paused');
     await button.click();
     assert.equal(await button.getAttribute('data-mode'),'playing');
     assert.equal(await page.locator('.astra-book a.buy').count(),4);
     assert.equal(await page.locator('h1').count(),1);
     assert.equal(await page.locator('.astra-hero img').evaluate(i=>i.naturalWidth),2061);
     await page.evaluate(()=>document.querySelector('.admin-entry').hidden=false);
    }
    await page.evaluate(()=>document.fonts.ready);
    if(['/','/books/','/tools/school-database/'].includes(path))await screen(slug+'-wide');
    const check=async(width)=>{
      const overflow=await page.evaluate(()=>[...document.querySelectorAll('.bt-bar,.bt-bar a,.bt-bar button,#bt-home a,#bt-home h1')].filter(el=>{
       const r=el.getBoundingClientRect();return r.width>0 && (r.left< -2 || r.right>innerWidth+2 || el.scrollWidth>el.clientWidth+3 && el.clientWidth>0)
      }).map(el=>el.textContent.trim().slice(0,32)));
      if(overflow.length)errors.push([path,width,overflow]);
    };
    await check(1440);
    await nav.locator('summary').click();
    assert(await nav.locator('a[href="/contact/"]').first().isVisible());
    await page.keyboard.press('Escape');
    for(const width of [1280,1180,1024,390,320]){
      await page.setViewportSize({width,height:870});
      if(width<1180){
        if(width===390 && path==='/')await screen('home-mobile');
        await toggle.click();
        await nav.waitFor();
        if(width===390 && ['/','/books/'].includes(path))await screen(slug+'-open');
      }
      await check(width);
      if(width<1180){
       await page.keyboard.press('Escape');
       await nav.waitFor({state:'hidden'});
      }
    }
    if(path==='/'){
     await page.emulateMedia({reducedMotion:'reduce'});
     await page.waitForSelector('button.flight[data-mode=paused]',{state:'attached'});
     await page.emulateMedia({reducedMotion:'no-preference'});
    }
    console.log('checked',path)
   }catch(e){errors.push([path,e.message.slice(0,300)]);await screen(slug+'-issue')}
  }
 }finally{await browser.close()}
 fs.writeFileSync(dir+'/results.json', JSON.stringify(errors,null,2));
 assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exitCode=1});
