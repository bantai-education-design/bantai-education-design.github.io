// Browser test: candidate pages served locally under the production origin using interception.
// Real collection is never sent. A mocked Google tag exercises the site's disable flag
// and event queue. This is a functional regression test, not GA4 ingestion proof.
const {chromium}=require('playwright');
const fs=require('node:fs/promises');
const path=require('node:path');
const assert=require('node:assert/strict');
const origin='https://bantai-education-design.github.io';
const mid='G-KPGJ0R2KXR';
const pages=['/','/books/','/tools/university-database/ekiden/','/columns/national-assessment-cbt-2027/','/sports/ekiden/hakone-2027/',...Array.from({length:6},(_,i)=>'/resources/textbook-plans/grade-'+(i+1)+'/')];
const mock=`(()=>{const q=window.dataLayer=window.dataLayer||[];const original=q.push.bind(q);function handle(args){if(window['ga-disable-G-KPGJ0R2KXR'])return;if(args[0]==='config'&&args[1]==='G-KPGJ0R2KXR'){window.__gaTestViews=(window.__gaTestViews||0)+1;}if(args[0]==='event')window.__gaTestEvents=(window.__gaTestEvents||0)+1;}q.forEach(handle);q.push=(...a)=>{a.forEach(handle);return original(...a);};})();`;
(async()=>{const browser=await chromium.launch({headless:true});try{
for(const route of pages){
 const html=await fs.readFile(path.join(process.cwd(),route.slice(1),'index.html'),'utf8');
 for(const admin of [false,true]){
 const context=await browser.newContext({serviceWorkers:'block'});
 try{
 await context.route('**/*',async req=>{const u=new URL(req.request().url());if(u.hostname==='www.googletagmanager.com'&&u.pathname==='/gtag/js')return req.fulfill({contentType:'application/javascript',body:mock});if(u.origin===origin&&u.pathname===route&&req.request().isNavigationRequest())return req.fulfill({contentType:'text/html; charset=utf-8',body:html});return req.abort();});
 const page=await context.newPage();
 await page.goto(origin+route+(admin?'?bantai_admin=true':''),{waitUntil:'load'});
 await page.waitForFunction(()=>Array.isArray(window.dataLayer)&&window.dataLayer.some(x=>x[0]==='config'));
 const state=await page.evaluate(id=>({disabled:!!window['ga-disable-'+id],stored:localStorage.getItem('bantai_admin'),query:new URL(location.href).searchParams.has('bantai_admin'),views:window.__gaTestViews||0}),mid);
 assert.equal(state.disabled,admin,route+' disable flag');assert.equal(state.query,false,route+' query cleanup');assert.equal(state.views,admin?0:1,route+' simulated page_view');if(admin)assert.equal(state.stored,'true',route+' persistent exclusion');
 if(admin){await page.goto(origin+route,{waitUntil:'load'});assert.equal(await page.evaluate(id=>!!window['ga-disable-'+id],mid),true,route+' persisted exclusion');await page.goto(origin+route+'?bantai_admin=clear',{waitUntil:'load'});assert.equal(await page.evaluate(id=>!!window['ga-disable-'+id],mid),false,route+' clear exclusion');}
 console.log(route,admin?'admin: simulated page_view=0, persistence and clear passed':'normal: simulated page_view=1');
 }finally{await context.close();}
 }
}
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
