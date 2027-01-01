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
  await require('./check-reader-clicks.cjs')(browser);
  const page=await browser.newPage({locale:'ja-JP',reducedMotion:'no-preference'});
  page.setDefaultTimeout(5000);
  await page.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
  async function useJapaneseFont(target=page){
     const fontDir=process.env.NODE_PATH?.split(':')[0];
     if(fontDir){
       const family='noto-sans-jp';
       const file=fontDir+'/@fontsource/'+family+'/files/'+family+'-japanese-400-normal.woff2';
       if(fs.existsSync(file)){
         const data=fs.readFileSync(file).toString('base64');
         await target.addStyleTag({content:`@font-face{font-family:TestJP;src:url(data:font/woff2;base64,${data})}body,body *{font-family:TestJP,sans-serif!important}`});
         await target.evaluate(()=>document.fonts.load('16px TestJP','日本語'));
       }
     }
  }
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
     assert.equal(await page.locator('.admin-entry,a[href="/admin/"]').count(),0);
    }
    await page.evaluate(()=>document.fonts.ready);
    if(['/','/books/','/tools/school-database/'].includes(path))await screen(slug+'-wide');
    const check=async(width)=>{
      if(path==='/' && [390,1440].includes(width)){
        await page.waitForLoadState('load');
        await page.evaluate(async()=>{
          for(const image of document.querySelectorAll('main img:not([data-clone] img)')){
            if(!image.closest('.column-carousel-track')) image.loading='eager';
          }
          await Promise.all([...document.querySelectorAll('main img[loading=eager]')].map(img=>img.decode().catch(()=>{})));
          await document.fonts.ready;
        });
        await page.waitForSelector('.front-stories a img');
        assert.equal(await page.locator('.front-stories a').count(),3);
        assert.equal(await page.locator('main a[href^="#"]').evaluateAll(links=>links.filter(a=>!document.getElementById(a.hash.slice(1))).length),0);
        const size=await page.evaluate(()=>({width:innerWidth,height:document.documentElement.scrollHeight,sections:document.querySelectorAll('main section').length}));
        console.log('HOME_METRICS',JSON.stringify(size));

      }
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
     // The runner has no system Japanese fonts. Embed the installed test fonts
     // only on this page, keeping the public build and network isolation intact.
     await useJapaneseFont();
     for(const width of [390,1440]){
       await page.setViewportSize({width,height:870});
       await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
       await page.evaluate(()=>document.fonts.ready);
       await check(width);
       console.log('HOME_REVIEW',width,await page.evaluate(()=>document.documentElement.scrollHeight));
       await page.screenshot({path:dir+'/home-full-'+width+'.png',fullPage:true});
     }
     await page.emulateMedia({reducedMotion:'reduce'});
     await page.waitForSelector('button.flight[data-mode=paused]',{state:'attached'});
     await page.emulateMedia({reducedMotion:'no-preference'});
    }
    console.log('checked',path)
   }catch(e){errors.push([path,e.message.slice(0,300)]);await screen(slug+'-issue')}
  }
  // Long-reading navigation: actual standalone articles plus the catalog's legacy dialog.
  await page.emulateMedia({reducedMotion:'reduce'});
  for(const width of [1440,390,320]){
   try{
    await page.setViewportSize({width,height:800});
    for(const article of ['kizuna-mitori-20261221','figure-skating-score-guide-20261213','school-workstyle-culture-20261209']){
     await page.goto(origin+'/columns/'+article+'/',{waitUntil:'domcontentloaded'});
     const dock=page.locator('body > .bt-reading-nav--article');
     await dock.waitFor();
     await page.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));
     const rect=await dock.boundingBox();
     assert(rect.x>=0&&rect.x+rect.width<=width+1&&rect.y>=0&&rect.y+rect.height<=801);
     assert(rect.width<=40 && rect.height<=128, article+' dock is not compact: '+JSON.stringify(rect));
     assert.equal(await dock.locator('a[href="/search/"]').count(),0);
     if(article==='figure-skating-score-guide-20261213') assert.equal(await page.locator('a[data-site-search-entry][href="/search/"]').count(),1);
     assert.equal(await dock.getByRole('link',{name:'ホーム',exact:true}).count(),1);
     assert.equal(await dock.getByRole('link',{name:'コラム一覧',exact:true}).count(),1);
     assert.equal(await dock.getByRole('link',{name:'ページの先頭へ',exact:true}).count(),1);
     // At mid-scroll no article paragraph text may intrude into the fixed controls.
     for(const fraction of [.3,.6]){
      await page.evaluate(f=>{
       const ps=[...document.querySelectorAll('main p,article p')].filter(p=>p.textContent.trim().length>30);
       const p=ps[Math.floor((ps.length-1)*f)];
       if(p) p.scrollIntoView({block:'center',behavior:'instant'});
       else window.scrollTo({top:(document.documentElement.scrollHeight-innerHeight)*f,behavior:'instant'});
      },fraction);
      const overlapping=await page.evaluate(()=>{
       const d=document.querySelector('.bt-reading-nav--article').getBoundingClientRect();
       return [...document.querySelectorAll('main p,article p')].some(p=>{
        const r=document.createRange();r.selectNodeContents(p);
        return [...r.getClientRects()].some(b=>b.width>0&&b.height>0&&b.left<d.right&&b.right>d.left&&b.top<d.bottom&&b.bottom>d.top);
       });
      });
      assert(!overlapping,'article text intersects navigation');
     }
     if(article==='figure-skating-score-guide-20261213'&&width!==320)await screen('reading-mid-'+width);
     await dock.locator('a[href="/columns/"]').click({trial:true});
     await dock.locator('a[href="/"]').click({trial:true});
     if(article==='kizuna-mitori-20261221'&&width!==320)await screen('reading-article-'+width);
     await dock.locator('a[href="#"]').click();
     await page.waitForFunction(()=>scrollY<5);
    }
    await page.goto(origin+'/columns/',{waitUntil:'domcontentloaded'});
    await page.locator('.bt-bar').waitFor();
    await page.waitForSelector('.column-card');
    await page.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));
    const top=page.locator('.bt-reading-nav--page a');
    await top.waitFor();
    const topRect=await top.boundingBox();assert(topRect.width<=40&&topRect.height<=40,'page top button is not compact');
    if(width<1180){
     await toggle.click();
     await nav.locator('a[href="/books/"]').click({trial:true});
     await page.keyboard.press('Escape');
    }
    await top.click();
    await page.waitForFunction(()=>scrollY<5);
    const id=await page.evaluate(async()=> (await (await fetch('/data/columns.json')).json()).find(a=>a.content&&!a.url).id);
    await page.evaluate(id=>window.openColumnModal(id),id);
    const dialog=page.locator('.column-modal-dialog');
    await dialog.waitFor();
    await dialog.evaluate(el=>el.scrollTop=el.scrollHeight);
    const toolbar=await page.locator('.bt-modal-tools').boundingBox();assert(toolbar.height<=48,'modal toolbar is too tall');
    await page.locator('[data-column-close]').click({trial:true});
    if(width!==320)await screen('reading-dialog-'+width);
    await page.locator('[data-column-top]').click();
    await page.waitForFunction(()=>document.querySelector('.column-modal-dialog').scrollTop<5);
    await dialog.evaluate(el=>el.scrollTop=el.scrollHeight);
    await page.locator('[data-column-close]').click();
    await page.locator('#column-modal').waitFor({state:'hidden'});
    console.log('checked long-reading controls',width);
   }catch(e){errors.push(['long-reading',width,e.message.slice(0,300)]);await screen('reading-issue-'+width)}
  }
  for(const width of [360,1280]){
    await page.setViewportSize({width,height:850});
    for(const [path,id] of [['/sports/ekiden/hakone-2027/','book'],['/columns/national-assessment-cbt-2027/','family-explanation'],['/tools/university-database/ekiden/','race-reading']]){
      await page.goto(origin+path+'#'+id,{waitUntil:'load'});
      await useJapaneseFont();
      const heading=page.locator('#'+id);
      await heading.waitFor();
      if(id==='race-reading'){
        const output=page.locator('#gap-demo output');
        const input=page.locator('#gap-demo input').last();
        for(const [value,expected] of [['12','33秒縮まりました。'],['50','5秒広がりました。'],['45','差は変わりません。'],['','0〜9999の整数を入力してください。'],['12','33秒縮まりました。']]){
          await input.fill(value);
          assert.equal(await output.textContent(),expected);
        }
      }
      if(id==='family-explanation'){
        assert.equal(await page.locator('a[data-task-product]').count(),1);
        assert.equal(await page.locator('a[href="/books/tannin-handbook/#preview"]').count(),1);
      }
      await heading.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
      await screen('reader-'+id+'-'+width);
      console.log('reader verified',path,width);
    }
  }
  for(const width of [360,1280]){
    await page.setViewportSize({width,height:870});
    for(const grade of [1,2,3,4,5,6]){
      await page.goto(origin+'/resources/textbook-plans/grade-'+grade+'/',{waitUntil:'domcontentloaded'});
      await useJapaneseFont();
      const box=page.locator('.plan-teacher');
      assert.deepEqual(await box.locator('a').evaluateAll(nodes=>nodes.map(a=>a.getAttribute('href'))),[
        '/products/education-planning/#official-pv','/products/education-planning/monitor-download/#normal']);
      assert(await box.evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      if(grade===4){
        await box.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
        await screen('plans-grade-'+width);
      }
    }
    for(const [path,section] of [['/products/education-planning/','download'],['/products/education-planning/monitor-download/','normal']]){
      await page.goto(origin+path,{waitUntil:'domcontentloaded'});
      await useJapaneseFont();
      if(section==='download'){
        assert.equal(await page.locator('#official-pv video').count(),1);
        assert.equal(await page.locator('#download a[href*="booth.pm"]').count(),3);
      }
      await page.locator('#'+section).evaluate(el=>el.scrollIntoView({behavior:'instant'}));
      await screen('plans-'+section+'-'+width);
    }
  }
  // The nationwide and Kanto pages both need a keyboard route into and out of results.
  for(const width of [360,1280,320]){
    await page.setViewportSize({width,height:800});
    for(const mode of ['search','tokyo']){
      const national=mode==='search', base='/tools/university-database/'+mode+'/';
      const query=national?'#xs-q':'#tokyo-search-input';
      const grid=national?'#xs-list':'#tokyo-grid';
      const title=national?'#xs-count':'#db-found';
      const key='uni-'+mode+'-'+width;
      try{
        await page.goto(origin+base);
        await useJapaneseFont();
        await page.waitForSelector(grid+'[aria-busy="false"]',{timeout:15000});
        await screen(key);
        assert.match(await page.innerText(title),national?/781校/:/272校/);
        if(width<620){
          await page.click('.db-toggle');
          assert(await page.isVisible('.dbnav a[href$="/north/"]'));
          await page.click('.db-skip');
          assert(!await page.isVisible('.dbnav a[href$="/north/"]'));
          assert(await page.locator(query).evaluate(e=>e===document.activeElement));
        }
        await page.fill(query,'東京大学');
        await page.press(query,'Enter');
        await page.waitForSelector(grid+' >> text=東京大学',{timeout:3500});
        await screen(key+'-found');
        assert(await page.locator(title).evaluate(e=>e===document.activeElement && e.getBoundingClientRect().top>=0 && e.getBoundingClientRect().bottom<innerHeight));
        await page.click('.db-return');
        await page.fill(query,'該当なし確認xyz987');
        await page.click(national?'.xs-entry button[type=submit]':'#tokyo-search button[type=submit]');
        assert.match(await page.innerText(title),/(^| )0校/);
        await page.click('.db-return');
        if(national){
          if(width<620)await page.click('#xs-options summary');
          await page.click('#xs-reset');
          await page.click('#xs-region [data-value="関東"]');
          await page.click('#xs-show');
        }else{
          await page.click('#clear-filters');
          await page.click('#db-show');
        }
        assert.match(await page.innerText(title),/272校/);
        assert(await page.locator(title).evaluate(e=>e===document.activeElement));
      }catch(e){errors.push([key,e.message.slice(0,340)]);await screen(key+'-issue')}
    }
  }
  for(const width of [360,1280]){
    await page.setViewportSize({width,height:850});
    for(const [from,to,asin] of [
      ['/sports/ekiden/hakone-2027/','/sports/ekiden/#ekiden-sample','B0HVXLYC37'],
      ['/sports/sumo/','/books/#sumo-sample','B0HX1QZFCH']
    ]){
      const id=to.split('#')[1];
      try{
        await page.goto(origin+from);
        await page.locator('a[href="'+to+'"]').first().click();
        await page.waitForURL(origin+to);
        await useJapaneseFont();
        const sample=page.locator('#'+id);
        await sample.waitFor();
        if(id==='sumo-sample'){
          await page.waitForSelector('#sumo-sample[open] h4');
        }else{
          assert.equal(await page.locator('#ekiden-sample + p + div figure').count(),2);
        }
        await screen(id+'-'+width);
        assert(await sample.evaluate(el=>{
          const r=el.getBoundingClientRect();
          return r.top>=0 && r.top<innerHeight/2 && r.right<=innerWidth+1;
        }));
        const buy=page.locator('a[href="https://www.amazon.co.jp/dp/'+asin+'"]').last();
        assert(await buy.evaluate((el,id)=>!!(document.getElementById(id).compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING),id));
        assert(await buy.isVisible());
      }catch(e){errors.push([id,width,e.message.slice(0,320)]);await screen(id+'-issue-'+width)}
    }
  }
  for(const width of [360,1280]){
    await page.setViewportSize({width,height:800});
    for(const slug of ["national-assessment-cbt-2027","teacher-salary-shortage-20261018","game-life-beyond-screen-20261204","national-assessment-2026-evidence-writing-20261220","teacher-ratio-team-school-20261219","schoolyard-outdoor-play-20261229"]){
      const path='/columns/'+slug+'/';
      await page.goto(origin+path,{waitUntil:'domcontentloaded'});
      await useJapaneseFont();
      const links=page.locator('main a[data-reading-position]');
      const urls=await links.evaluateAll(nodes=>nodes.map(el=>el.getAttribute('href')));
      assert(urls.length>=2 && new Set(urls).size===urls.length && !urls.includes(path),slug);
      for(const url of urls){
        assert(/^\/columns\/[a-z0-9-]+\/$/.test(url) && fs.existsSync('.'+url+'index.html'),url);
      }
      const first=links.first();
      await first.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
      await first.click({trial:true});
      assert(await links.evaluateAll(nodes=>nodes.every(el=>{
        const r=el.getBoundingClientRect();
        return r.width>0 && r.left>=-1 && r.right<=innerWidth+1;
      })),slug);
      await screen('next-'+slug+'-'+width);
      await first.click();
      await page.waitForURL(origin+urls[0]);
      await page.locator('h1').first().waitFor();
    }
  }
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:850});
    await page.goto(origin+'/databases/',{waitUntil:'domcontentloaded'});
    await useJapaneseFont();
    const scenes=page.locator('.db-choice-visual img[src$="-scene.webp"]');
    assert.equal(await scenes.count(),6);
    assert.equal(await scenes.count(),await page.locator('.db-choice-visual img').count());
    for(const img of await scenes.all()){
      await img.scrollIntoViewIfNeeded();
      await img.evaluate(el=>el.decode());
      assert(await img.evaluate(el=>el.naturalWidth===896 && el.naturalHeight===364 &&
        Math.abs(el.clientHeight-el.clientWidth*130/320)<2 && el.getBoundingClientRect().right<=innerWidth+1));
    }
    await scenes.first().evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
    await screen('database-art-'+width);
    for(const index of (width===390?[1,2,3,4,5]:[3])){
      await scenes.nth(index).evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
      await screen('database-art-'+index+'-'+width);
    }
    await page.locator('.db-choice--kyosai').click();
    const cards=page.locator('#cardsGrid .kdb-card');
    const groups=page.locator('#cardsGrid details.kdb-pick-region');
    await groups.first().locator('summary').waitFor();
    assert.equal(await groups.count(),6);
    assert.equal(await page.locator('#cardsGrid .kdb-card:visible').count(),0);
    for(const group of await groups.all()){
      await group.locator('summary').click();
      await group.locator('.kdb-card').first().waitFor();
    }
    const examItems=JSON.parse(fs.readFileSync('tools/kyosai-database/data/index.json','utf8')).items;
    assert.equal(await cards.count(),examItems.length);
    let logoCount=0;
    for(const item of examItems){
      const card=page.locator('#cardsGrid .kdb-card[data-item-id="'+item.id+'"]');
      const ids=item.id==='pref-12'?[item.id,'pref-12-city']:item.id==='pref-34'?[item.id,'city-34100']:[item.id];
      assert.equal(await card.locator('.kdb-municipal-logo').count(),ids.length,item.name);
      for(const id of ids){
        const img=card.locator('img[src="./assets/logos/'+id+'.png"]');
        await img.scrollIntoViewIfNeeded();
        await img.evaluate(el=>el.decode());
        assert(await img.evaluate(el=>el.naturalWidth===640&&el.naturalHeight===640));
        logoCount++;
      }
      assert.equal(await card.locator('.kdb-official-btn').getAttribute('href'),item.officialUrl);
    }
    assert.equal(logoCount,67); // 47 prefectures and 20 designated cities
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await cards.first().evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}));
    await screen('kyosai-logos-'+width);
    await page.locator('[data-region="中部"]').click();
    assert.equal(await cards.count(),14);
    await useJapaneseFont();
    await cards.first().evaluate(el=>window.scrollBy({top:el.getBoundingClientRect().top-100,behavior:'instant'}));
    await screen('kyosai-chubu-'+width);
    await page.locator('#compareQuickPicks button').filter({hasText:'愛知県'}).first().click();
    await page.locator('#compareQuickPicks button').filter({hasText:'名古屋市'}).first().click();
    await page.locator('#openCompareTopBtn').click();
    await page.locator('#compareDialog[open]').waitFor();
    assert.match(await page.locator('.kdb-date-alert').innerText(),/愛知県・名古屋市/);
    await screen('kyosai-chubu-compare-'+width);
    await page.locator('#compareCloseBtn').click();
    await page.locator('#clearCompareTopBtn').click();
    await page.locator('[data-region="近畿"]').click();
    assert.equal(await cards.count(),10);
    assert.equal(await cards.locator('.kdb-pill-type').filter({hasText:'北海道'}).count(),0);
    await cards.first().evaluate(el=>window.scrollBy({top:el.getBoundingClientRect().top-100,behavior:'instant'}));
    await screen('kyosai-kinki-'+width);
    await page.locator('#compareQuickPicks button').filter({hasText:'大阪府'}).first().click();
    await page.locator('#compareQuickPicks button').filter({hasText:'大阪市'}).first().click();
    await page.locator('#openCompareTopBtn').click();
    await page.locator('#compareDialog[open]').waitFor();
    assert.match(await page.locator('.kdb-date-alert').innerText(),/大阪府・大阪市/);
    await screen('kyosai-kinki-compare-'+width);
    await page.locator('#compareCloseBtn').click();
    await page.locator('#clearCompareTopBtn').click();
    await page.locator('[data-region="中国・四国"]').click();
    assert.equal(await cards.count(),10);
    assert.equal(await cards.locator('.kdb-pill-type').filter({hasText:'北海道'}).count(),0);
    await cards.first().evaluate(el=>window.scrollBy({top:el.getBoundingClientRect().top-100,behavior:'instant'}));
    await screen('kyosai-chugoku-shikoku-'+width);
    await page.locator('#compareQuickPicks button[data-compare-id="pref-32"]').click();
    await page.locator('#compareQuickPicks button[data-compare-id="pref-35"]').click();
    await page.locator('#openCompareTopBtn').click();
    await page.locator('#compareDialog[open]').waitFor();
    assert.match(await page.locator('.kdb-date-alert').innerText(),/島根県・山口県/);
    await screen('kyosai-chugoku-shikoku-compare-'+width);
    await page.locator('#compareCloseBtn').click();
    await page.locator('#clearCompareTopBtn').click();
    await page.locator('#typeSelect').selectOption('designated_city');
    assert.equal(await cards.count(),2);
    await page.locator('#searchInput').fill('広島市');
    await page.waitForFunction(()=>document.querySelectorAll('#cardsGrid .kdb-card').length===1);
    await page.locator('.kdb-card .kdb-detail-btn').click();
    assert.match(await page.locator('#detailDialog[open]').innerText(),/広島県・広島市/);
    assert.equal(await page.locator('#dialogEmblems img').count(),2);
    for(const img of await page.locator('#dialogEmblems img').all()) await img.evaluate(el=>el.decode());
    await screen('kyosai-chugoku-shikoku-joint-'+width);
    await page.locator('#dialogCloseBtn').click();
    await page.locator('#typeSelect').selectOption('all');
    await page.locator('#searchInput').fill('');
    await page.locator('[data-region="関東"]').click();
    assert.equal(await cards.count(),11);
    assert.equal(await page.locator('#compareQuickPicks button').count(),11);
    await page.locator('#typeSelect').selectOption('designated_city');
    assert.equal(await cards.count(),5);
    await page.locator('#searchInput').fill('千葉市');
    await page.waitForFunction(()=>document.querySelectorAll('#cardsGrid .kdb-card').length===1);
    await page.locator('.kdb-card .kdb-detail-btn').click();
    assert.match(await page.locator('#detailDialog[open]').innerText(),/千葉県・千葉市/);
    assert.equal(await page.locator('#dialogEmblems img').count(),2);
    for(const img of await page.locator('#dialogEmblems img').all()) await img.evaluate(el=>el.decode());
    await screen('kyosai-joint-logos-'+width);
    await page.locator('#dialogCloseBtn').click();
    await page.goto(origin+'/',{waitUntil:'domcontentloaded'});
    await page.locator('a[href*="region=chugoku-shikoku"]').first().click();
    await page.locator('[data-region="中国・四国"][aria-pressed="true"]').waitFor();
    assert.equal(await cards.count(),10);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await page.goto(origin+'/',{waitUntil:'domcontentloaded'});
    await page.locator('a[href*="region=kinki"]').first().click();
    await page.locator('[data-region="近畿"][aria-pressed="true"]').waitFor();
    assert.equal(await cards.count(),10);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await page.goto(origin+'/',{waitUntil:'domcontentloaded'});
    await page.locator('a[href*="region=kanto"]').first().click();
    await page.locator('[data-region="関東"][aria-pressed="true"]').waitFor();
    await useJapaneseFont();
    assert.equal(await cards.count(),11);
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await page.locator('#choose').evaluate(el=>el.scrollIntoView({behavior:'instant'}));
    await screen('kyosai-filter-'+width);
    await page.locator('#jumpResults').click();
    await page.waitForFunction(()=>document.querySelector('#cardsGrid').getBoundingClientRect().top<115 && document.querySelector('#cardsGrid').getBoundingClientRect().top>75);
    await screen('kyosai-cards-'+width);
    await page.locator('[data-sample-ids^="pref-14,"]').click();
    await page.locator('#compareDialog[open]').waitFor();
    for(const name of ['神奈川県','横浜市','川崎市','相模原市']) assert((await page.locator('#compareDialog').innerText()).includes(name));
    assert.match(await page.locator('.kdb-date-alert').innerText(),/横浜市・相模原市/);
    for(const id of ['pref-14','city-14100','city-14130','city-14150']){
      const img=page.locator('#compareTableWrap img[src="./assets/logos/'+id+'.png"]');
      assert.equal(await img.count(),1);
      await img.evaluate(el=>el.decode());
    }
    await screen('kyosai-compare-'+width);
    await page.locator('#compareCloseBtn').click();
  }
  // Verify the dated offer without depending on the runner's real date.
  const offerScript=fs.readFileSync('assets/js/ekiden-offer.js','utf8');
  for(const [date,active] of [['2026-12-31T14:59:59Z',false],['2026-12-31T15:00:00Z',true],['2027-01-03T14:59:59Z',true],['2027-01-03T15:00:00Z',false]]){
    const label={textContent:'Kindle版｜価格はAmazonでご確認ください'},seasonal={hidden:true};
    require('node:vm').runInNewContext(offerScript,{Date:{now:()=>Date.parse(date),parse:Date.parse},setTimeout:()=>{},document:{
      querySelectorAll:q=>q==='[data-ekiden-price]'?[label]:[seasonal]}});
    assert.equal(label.textContent.includes('99円'),active);
    assert.equal(seasonal.hidden,!active);
  }
  const offerPage=await browser.newPage({locale:'ja-JP'});
  await offerPage.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
  await offerPage.addInitScript(()=>{Date.now=()=>Date.parse('2027-01-01T12:00:00+09:00')});
  for(const width of [360,1280]){
    await offerPage.setViewportSize({width,height:850});
    for(const [slug,path] of [['home','/'],['hakone','/sports/ekiden/hakone-2027/'],['columns','/columns/'],['db','/tools/university-database/ekiden/'],['ekiden','/sports/ekiden/'],['books','/books/']]){
      await offerPage.goto(origin+path,{waitUntil:'domcontentloaded'});
      await useJapaneseFont(offerPage);
      const price=offerPage.locator('[data-ekiden-price]').first();
      await price.waitFor();
      assert.match(await price.innerText(),/99円/);
      const card=offerPage.locator('.bt-ekiden-offer');
      if(await card.count()){
        await card.locator('img').evaluate(el=>el.decode());
        const box=await card.boundingBox();
        assert(box.x>=-1 && box.x+box.width<=width+1,slug+' offer overflow');
        assert.equal(await card.locator('a[href="https://www.amazon.co.jp/dp/B0HVXLYC37"]').count(),1);
        assert.equal(await card.locator('a[href="/sports/ekiden/#ekiden-sample"]').count(),1);
        const buy=card.locator('.bt-ekiden-buy');
        assert.equal(await buy.evaluate(el=>getComputedStyle(el).color),'rgb(255, 255, 255)');
        assert((await buy.boundingBox()).height<=68,slug+' button too tall');
        await card.screenshot({path:dir+'/ekiden-offer-'+slug+'-'+width+'.png'});
      }else{
        if(slug==='ekiden'){
          const buy=offerPage.locator('.bt-ekiden-hero-copy .button');
          assert((await buy.boundingBox()).width>=100 && (await buy.boundingBox()).height<=75,'hero purchase button too narrow or tall');
        }
        await price.scrollIntoViewIfNeeded();
        await offerPage.screenshot({path:dir+'/ekiden-offer-'+slug+'-'+width+'.png'});
      }
    }
  }
  await offerPage.close();
  const seasonScript=fs.readFileSync('assets/js/season-2027.js','utf8');
  for(const [date,before,after] of [['2026-12-31T14:59:59Z',true,false],['2026-12-31T15:00:00Z',false,false],['2027-01-03T15:00:00Z',false,true]]){
    const label={textContent:'Kindle版'},race={textContent:''},recap={hidden:true};
    require('node:vm').runInNewContext(seasonScript,{Date:{now:()=>Date.parse(date),parse:Date.parse},document:{
      querySelector:()=>race,querySelectorAll:q=>q==='[data-before-release]'?[label]:[recap]}});
    assert.equal(label.textContent.includes('発売予定'),before);
    assert.equal(race.textContent.includes('振り返る'),after);
    assert.equal(recap.hidden,!after);
  }
 }finally{await browser.close()}
 fs.writeFileSync(dir+'/results.json', JSON.stringify(errors,null,2));
 assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exitCode=1});
