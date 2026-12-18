"""Check the published Osaka pack, hub navigation, filters, and responsive layouts."""
import hashlib

from playwright.sync_api import sync_playwright
import json
from pathlib import Path
base='http://127.0.0.1:8055/tools/university-database/'
data=Path('tools/university-database/osaka/data')
core=json.load(open(data/'osaka_core_01.json'))['records']
sync=json.load(open(data/'source-sync-manifest.json'))
assert sync['source_repository']=='bantai-education-design/daigaku_DB'
assert sync['public_root']==str(data)
assert len(sync['files'])==7
assert {f['file'] for f in sync['files']}=={p.name for p in data.glob('*.json') if p.name!='source-sync-manifest.json'}
for item in sync['files']:
    b=(data/item['file']).read_bytes()
    assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==item['git_blob_sha'],item['file']
assert [u['id'] for u in core]==[f'u{i:06d}' for i in range(273,296)]
manifest=json.load(open(data/'manifest.json'))
assert manifest['universities']==23 and manifest['type_counts']=={'national':2,'public':1,'private':20}
assert manifest['population_candidate_count']==56 and manifest['private_pending_count']==33
assert sync['expected_university_count']==23 and sync['expected_establishment_counts']==manifest['type_counts']
assert all(u['prefecture']=='大阪府' and u['sources'] for u in core)
fac=json.load(open(data/'faculties_osaka_all.generated.json'))
dep=json.load(open(data/'departments_osaka_all.generated.json'))
assert len(fac)==62 and len(dep)==124
assert all(any(f['university_id']==d['university_id'] and f['id']==d['faculty_id'] for f in fac) for d in dep)
Path('osaka-previews').mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for w,h in [(1366,960),(1024,768),(768,1024),(390,844),(375,812),(320,780)]:
        p=browser.new_page(viewport={'width':w,'height':h},locale='ja-JP')
        p.route('**/*',lambda route:route.continue_() if route.request.url.startswith('http://127.0.0.1') else route.abort())
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
        p.goto(base,wait_until="networkidle")
        assert p.locator('[data-total-stat] strong').inner_text()=='272'
        assert p.locator('[data-pref-stat]').count()==7
        assert p.locator('[data-total-stat] span').inner_text().startswith('関東1都6県')
        assert '大阪府の23校、計387校' in p.locator('.uni-lead').inner_text()
        assert '大阪府23校' in p.locator('.uni-cta-ghost').inner_text()
        p.screenshot(path=f'osaka-previews/hub{w}.png')
        p.locator('.uni-cta-ghost').click()
        p.wait_for_selector('.os-school')
        p.evaluate('document.fonts.ready')
        p.screenshot(path=f'osaka-previews/os{w}.png',full_page=True)
        assert p.locator('body').evaluate('e=>e.scrollWidth')<=w
        assert p.locator('.os-school').count()==23
        assert '私立33校は調査中' in p.locator('#coverage').inner_text()
        for u in core:
            card=p.locator('#'+u['id'])
            assert card.locator('h3').inner_text()==u['name']
            assert card.locator('.os-links a').evaluate_all('a=>a.map(x=>x.href)')==[u['official_url'],u['admissions_url']]
            for s in card.locator('summary').all():s.click()
            assert u['headquarters']['address'] in card.inner_text()
            expected=list(dict.fromkeys(s['source_url'] for s in u['sources']))
            links=card.locator('ol a').evaluate_all("a=>a.map(x=>x.getAttribute('href'))")
            assert links==expected,(u['id'],links,expected)
        p.screenshot(path=f'osaka-previews/details{w}.png')
        assert p.locator('.os-group').count()==62
        assert p.locator('.os-school details:nth-of-type(2) p').count()==55
        assert '設置状況は未確認' in p.locator('#u000280 details:nth-of-type(2)').inner_text()
        assert '大学院の設置なし' in p.locator('#u000278 details:nth-of-type(2)').inner_text()
        assert p.locator('a[href*="google.com/maps/"]').count()==68
        assert p.locator('body').evaluate('e=>e.scrollWidth')<=w
        assert '未確認' in p.locator('#u000275 .os-students').inner_text()
        assert '23,462人' in p.locator('#u000273 .os-students').inner_text()
        assert '4,312人' in p.locator('#u000274 .os-students').inner_text()
        for q,names in [('大阪大学',['大阪大学']),('森之宮',['大阪公立大学']),('情報工学科',['大阪大学','大阪公立大学']),('箕面',['大阪大学','大阪青山大学']),('天王寺',['大阪教育大学']),('京都大学',[]),('大阪公立大学　看護',['大阪公立大学']),('常磐会学園大学',['大阪常磐会大学']),('大阪河﨑リハビリテーション大学',['和泉大学']),('和歌山',['和泉大学'])]:
            p.fill('#query',q)
            assert p.locator('.os-school:visible h3').all_inner_texts()==names,(q,p.locator('#result').inner_text())
        p.select_option('#kind','national')
        assert p.is_visible('#empty')
        p.click('#reset')
        p.select_option('#kind','public')
        assert p.locator('.os-school:visible h3').inner_text()=='大阪公立大学'
        p.click('#reset')
        assert p.locator('.os-school:visible').count()==23
        p.select_option('#kind','private')
        assert p.locator('.os-school:visible').count()==20
        p.fill('#query','診療放射線')
        assert p.locator('.os-school:visible').count()==2
        p.click('#reset')
        assert p.locator('.os-school:visible').count()==23
        print(w,errors)
        assert not errors
        p.close()
    page=browser.new_page()
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base.split('/tools/')[0]+'/') else r.abort())
    page.route('**/osaka/data/osaka_core_01.json',lambda r:r.fulfill(status=503))
    page.goto(base+'osaka/')
    page.wait_for_selector('#result a')
    assert page.locator('.os-school').count()==0
    assert page.locator('#query').is_disabled()
    page.close()
    browser.close()
