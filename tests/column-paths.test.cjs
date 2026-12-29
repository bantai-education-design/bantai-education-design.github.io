// Run with node --test tests/column-paths.test.cjs. No network access.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const js = require('node:fs').readFileSync(require.resolve('../assets/js/analytics-events.js'), 'utf8');

function visit(path, href, excluded = false) {
  const events = [], ready = [], clicks = [];
  const location = new URL(path, 'https://bantai-education-design.github.io');
  const link = {
    href: new URL(href, location).href, textContent: 'test',
    classList: {contains: () => false},
    hasAttribute: () => false, getAttribute: key => key === 'href' ? href : null,
    addEventListener: (_, fn) => clicks.push(fn)
  };
  const main = {addEventListener: (_, fn) => clicks.push(fn)};
  const document = {
    title: 'test', addEventListener: (_, fn) => ready.push(fn),
    querySelector: selector => selector === 'main' ? main : null,
    querySelectorAll: selector => selector === 'a, button' ? [link] : []
  };
  const window = {location, gtag: (_, type, data) => events.push({type, data})};
  const localStorage = {getItem: key => key === 'bantai_admin' && excluded ? 'true' : null};
  vm.runInNewContext(js, {window, document, URL, localStorage});
  ready.forEach(fn => fn());
  clicks.forEach(fn => fn({target:{closest: () => link}}));
  return events;
}

const page = '/columns/first-music-staff-method/';
for (const [href, kind] of Object.entries({
  '/products/observation-card/':'product', '/books/tannin-handbook/':'book',
  '/columns/other/':'related_column', '/sports/ekiden/#books':'book',
  '/tools/university-database/':'database', '/sports/ekiden/':'sports'
})) {
  test(kind + ' ' + href, () => {
    const log = visit(page, href.includes('#') ? href : href+'?q=private#fragment');
    assert.equal(log.filter(e=>e.type==='column_view').length, 1);
    const next = log.filter(e=>e.type==='column_next_action');
    assert.equal(next.length, 1);
    assert.equal(next[0].data.action_type, kind);
    assert.equal(next[0].data.column_id, 'column-first-music-staff');
    assert.doesNotMatch(JSON.stringify(log), /private|#fragment|#books/);
  });
}
test('Amazon from database counted once', () => {
  const log = visit('/tools/university-database/ekiden/', 'https://www.amazon.co.jp/dp/B0HVXLYC37');
  assert.equal(log.length, 1);
  assert.equal(log[0].type, 'amazon_click');
  assert.equal(log[0].data.source_type, 'database');
});
test('no duplicate on article index, local navigation or store links', () => {
  assert.deepEqual(visit('/columns/',page),[]);
  assert.deepEqual(visit(page,'#top').map(e=>e.type),['column_view']);
  assert.deepEqual(visit(page,'https://bantai3.booth.pm/items/8479863').map(e=>e.type),['column_view','booth_click']);
});
test('administrator excluded', () => assert.deepEqual(visit(page,'/books/',true),[]));
