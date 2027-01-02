const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const seed=require('../sports/ekiden/hakone-2027/live-seed.json');
const origin='http://127.0.0.1:8800', path='/sports/ekiden/hakone-2027/';
const data={...seed,leg:seed.leg+1,checkedAt:new Date(Date.parse(seed.checkedAt)+1000).toISOString(),source:seed.source.replace('/'+seed.leg+'%','/'+(seed.leg+1)+'%'),rows:seed.rows.map(r=>({...r,seconds:r.seconds+4000}))};
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 fs.mkdirSync('hakone-live-screens',{recursive:true});
 try {
  for(const width of [390,1440]){
   const page=await browser.newPage({viewport:{width,height:950},locale:'ja-JP'});
   let fail=false;
   await page.route('**/*',route=>{
     const url=route.request().url();
     if(url==='https://raw.githubusercontent.com/bantai-education-design/bantai-education-design.github.io/hakone-2027-live-data/live.json')return route.fulfill({status:fail?503:200,contentType:'application/json',body:fail?'':JSON.stringify(data)});
     return new URL(url).origin===origin?route.continue():route.abort();
   });
   for(const entry of ['/','/sports/','/sports/ekiden/']){
     await page.goto(origin+entry,{waitUntil:'domcontentloaded'});
     const link=page.locator('a[href="'+path+'#hakone-live"]').first();
     await link.waitFor();
     assert(await link.isVisible());
     if(entry==='/') await link.scrollIntoViewIfNeeded();
     const r=await link.boundingBox();assert(r.width>0&&r.x>=-2&&r.x+r.width<=width+2);
   }
   await page.goto(origin+path+'#hakone-live',{waitUntil:'domcontentloaded'});
   await page.waitForFunction(expected=>document.querySelector('[data-live-point]').textContent.startsWith(expected+'区終了'),data.leg);
   assert.equal(await page.locator('#hakone-live tbody tr').count(),20);
   assert((await page.locator('#hakone-live tbody tr').first().innerText()).includes(data.rows[0].team));
   assert.equal(await page.locator('[data-live-source]').getAttribute('href'),data.source);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2));
   await page.locator('#hakone-live').screenshot({path:'hakone-live-screens/rank-'+width+'.png'});
   fail=true;await page.getByRole('button',{name:'順位を再取得'}).click();
   await page.waitForFunction(()=>document.querySelector('[data-live-status]').textContent.includes('取得済み'));
   assert((await page.locator('[data-live-point]').textContent()).startsWith(data.leg+'区終了'));
   console.log(width+'px: navigation, update, rows, overflow, failure fallback PASS');
   await page.close();
  }
 }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
