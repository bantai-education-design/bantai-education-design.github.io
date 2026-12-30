const assert = require('node:assert/strict');
const fs = require('node:fs');

// Serve real markup and the tracker in isolation. No requests reach GA4 or shops.
module.exports = async browser => {
  const page = await browser.newPage();
  const origin = 'https://reader.test';
  const tracker = '/assets/js/analytics-events.js';
  const cases = [
    ...["national-assessment-cbt-2027","teacher-salary-shortage-20261018","game-life-beyond-screen-20261204","national-assessment-2026-evidence-writing-20261220","teacher-ratio-team-school-20261219","schoolyard-outdoor-play-20261229"].map(slug=>['/columns/'+slug+'/','main a[data-reading-position]','column_next_action']),
    ['/', 'a[href^="/books/"]', 'home_book_click'],
    ['/', 'a[href^="/products/"]', 'home_product_click'],
    ['/', 'a.buy[href*="amazon.co.jp"]', 'amazon_click'],
    ['/products/', 'a[href="/products/houganshi/"]', 'product_detail_click'],
    ['/products/class-canvas/', 'a[href*="booth.pm/items/"]', 'booth_click'],
    ['/products/education-planning/monitor-download/', 'a[href*="booth.pm/items/"]', 'booth_click']
  ];
  await page.route('**/*', route => {
    const u = new URL(route.request().url());
    if (u.origin !== origin) return route.abort();
    if (u.pathname === tracker) return route.fulfill({path: '.' + tracker});
    if (cases.some(([path]) => path === u.pathname)) {
      return route.fulfill({contentType:'text/html',body:fs.readFileSync('.'+u.pathname+'index.html','utf8')});
    }
    return route.abort();
  });
  try {
    for (const [path, selector, name] of cases) {
      await page.goto(origin + path, {waitUntil:'domcontentloaded'});
      const result = await page.evaluate(({selector,name}) => {
        const events = [];
        window.gtag = (kind,key,params) => { if (kind==='event' && key===name) events.push(params); };
        document.addEventListener('click', e => e.preventDefault(), true);
        const links = [...document.querySelectorAll(selector)];
        for (const link of links) {
          link.href += (link.hash ? '' : '?test=private#fragment');
          link.click();
        }
        if(name==='column_next_action' && links.some((link,i)=>
          events[i]?.reading_position!==link.dataset.readingPosition || events[i]?.action_type!=='related_column'
        )) throw new Error('Incorrect recommendation attribution');
        const count = events.length;
        localStorage.setItem('bantai_admin','true');
        for (const link of links) link.click();
        localStorage.removeItem('bantai_admin');
        return {links:links.length,count,total:events.length,clean:events.every(e=>!/[?#]/.test(e.link_url))};
      }, {selector,name});
      assert(result.links>0, path+selector);
      assert.deepEqual(result,{links:result.links,count:result.links,total:result.links,clean:true},path+name);
      console.log('checked',path,name,result.count);
    }
  } finally { await page.close(); }
};
