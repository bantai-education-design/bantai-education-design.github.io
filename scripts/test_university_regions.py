from playwright.sync_api import sync_playwright
from pathlib import Path
Path("regions-previews").mkdir(exist_ok=True)
pw=sync_playwright().start()
b=pw.chromium.launch()
base='http://127.0.0.1:8055/tools/university-database/'
p=b.new_page(locale="ja-JP",viewport={"width":1320,"height":920})
p.set_default_timeout(12000)
p.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
errors=[]
p.on('pageerror',lambda e:errors.append(str(e)))
def visit(path,w):
 p.set_viewport_size(dict(width=w,height=900))
 p.goto(base+path)
 p.wait_for_selector('#tokyo-grid .finished-card-mounted')
 p.wait_for_selector('#mobile-dock-compare',state='attached')
 p.wait_for_timeout(500)
 print(path,w,p.locator('#tokyo-result-count').inner_text(),p.evaluate("document.documentElement.scrollWidth"),errors[:2],flush=True)
def shot(n):
 p.screenshot(path="regions-previews/"+n+".png")
def click(q):
 p.locator(q).first.click()

for w in (1320,768,375,320):
 for region,n,name in [('north',92,'北海道大学'),('tokyo',272,'東京大学')]:
  visit(region+'/',w)
  shot(region+str(w))
  assert p.evaluate('state.rows.length')==n
  assert p.evaluate('document.documentElement.scrollWidth')<=w
  assert not errors, errors
  click('.discovery-card[data-field="health"]')
  assert p.evaluate('state.field')=='health'
  click('#clear-filters')
  p.fill('#tokyo-search-input',name)
  assert p.locator('#tokyo-grid h3').first.inner_text()==name
  p.locator('.tokyo-card').first.scroll_into_view_if_needed()
  shot('cards-'+region+str(w))
  click('.card-detail-open')
  if region=='tokyo' and 'detail.html' in p.url:
   p.get_by_text(name,exact=False).first.wait_for(state='attached')
   assert name in p.locator('body').inner_text(timeout=12000) or p.get_by_text(name,exact=False).first.is_visible()
   shot('details-'+region+str(w))
   p.go_back()
   p.wait_for_selector('#tokyo-grid .finished-card-mounted')
  else:
   p.wait_for_selector('#university-detail-dialog[open]')
   shot('details-'+region+str(w))
  if region=='north':
   assert '出典・確認日' in p.inner_text('#university-detail-dialog')
   assert '817,800円' in p.inner_text('#university-detail-dialog')
  if p.locator('#university-detail-dialog[open]').count(): click('.detail-close')
  p.wait_for_timeout(250)
  click('#clear-filters')
  click('[data-type="national"].filter-chip')
  click('.tokyo-card .favorite-toggle')
  p.locator('.compare-toggle').first.click()
  p.locator('.compare-toggle').nth(1).click()
  click('#open-compare')
  p.wait_for_selector('#compare-dialog[open] table')
  shot('compare-'+region+str(w))
  assert not errors, errors
for slug,n in {"hokkaido":38,"aomori":10,"iwate":6,"miyagi":15,"akita":7,"yamagata":8,"fukushima":8}.items():
 visit(slug+'/',390)
 assert p.evaluate('state.rows.filter(visible).length')==n
 assert not errors, errors
visit('north/?limit=92',1280)
assert p.locator('.tokyo-card').count()==92
p.fill('#tokyo-search-input','unmatched-string-00000')
assert p.locator('.tokyo-card').count()==0
p.route('**/north/profiles.json',lambda r:r.abort())
p.goto(base+'north/')
p.wait_for_selector('#tokyo-grid .empty')
assert not errors, errors
b.close()
pw.stop()
