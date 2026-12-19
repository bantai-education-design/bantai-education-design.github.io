"""Check the published Osaka pack, unified UI, hub navigation, filters, compare, detail, and responsive layouts."""
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

base = 'http://127.0.0.1:8055/tools/university-database/'
data = Path('tools/university-database/osaka/data')
core = json.load(open(data / 'osaka_core_01.json', encoding='utf-8'))['records']
sync = json.load(open(data / 'source-sync-manifest.json', encoding='utf-8'))
assert sync['source_repository'] == 'bantai-education-design/daigaku_DB'
assert sync['public_root'] == 'tools/university-database/osaka/data'
assert len(sync['files']) == 7
assert {f['file'] for f in sync['files']} == {p.name for p in data.glob('*.json') if p.name != 'source-sync-manifest.json'}
for item in sync['files']:
    raw = (data / item['file']).read_bytes()
    lf = raw.replace(b'\r\n', b'\n')
    sha_raw = hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()
    sha_lf = hashlib.sha1(b'blob %d\0' % len(lf) + lf).hexdigest()
    assert item['git_blob_sha'] in (sha_raw, sha_lf), item['file']
assert [u['id'] for u in core] == [f'u{i:06d}' for i in range(273, 296)]
manifest = json.load(open(data / 'manifest.json', encoding='utf-8'))
assert manifest['universities'] == 23 and manifest['type_counts'] == {'national': 2, 'public': 1, 'private': 20}
assert manifest['population_candidate_count'] == 56 and manifest['private_pending_count'] == 33
assert sync['expected_university_count'] == 23 and sync['expected_establishment_counts'] == manifest['type_counts']
assert all(u['prefecture'] == '大阪府' and u['sources'] for u in core)
fac = json.load(open(data / 'faculties_osaka_all.generated.json', encoding='utf-8'))
dep = json.load(open(data / 'departments_osaka_all.generated.json', encoding='utf-8'))
assert len(fac) == 62 and len(dep) == 124
assert all(any(f['university_id'] == d['university_id'] and f['id'] == d['faculty_id'] for f in fac) for d in dep)
print('[PASS] Osaka canonical JSON & blob SHA1 manifest verified.')

Path('osaka-previews').mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for w, h in [(1366, 960), (1024, 768), (768, 1024), (390, 844), (375, 812), (320, 780)]:
        p = browser.new_page(viewport={'width': w, 'height': h}, locale='ja-JP')
        p.route('**/*', lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1') else route.abort())
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)

        p.goto(base, wait_until='networkidle')
        assert p.locator('[data-total-stat] strong').inner_text() == '272'
        assert p.locator('[data-pref-stat]').count() == 7
        assert p.locator('[data-total-stat] span').inner_text().startswith('関東1都6県')
        assert '近畿123校（うち大阪府の23校）、中国53校、四国19校、九州・沖縄83校、計781校' in p.locator('.uni-lead').inner_text()
        assert p.locator('.uni-kinki-panel').is_visible()
        assert '大阪府23校' in p.locator('.uni-cta-ghost').inner_text()
        p.screenshot(path=f'osaka-previews/hub{w}.png')

        p.locator('.uni-cta-ghost').click()
        p.wait_for_selector('.tokyo-card[data-card-ready="true"]')
        p.evaluate('document.fonts.ready')
        p.screenshot(path=f'osaka-previews/os{w}.png', full_page=True)
        assert p.locator('body').evaluate('e=>e.scrollWidth') <= w, f'Overflow on osaka index @ {w}px'
        assert p.locator('.tokyo-card[data-card-ready="true"]').count() == 23
        assert '私立33校は調査中' in p.locator('#coverage').inner_text()

        if w == 1366:
            for u in core:
                card = p.locator(f'.tokyo-card[data-id="{u["id"]}"]')
                assert card.locator('h3').inner_text() == u['name']
                assert card.locator('.official-card-link').get_attribute('href') == u['official_url']
                assert card.locator('.admissions-card-link').get_attribute('href') == u['admissions_url']
                card.locator('.card-more-details summary').click()
                assert u['headquarters']['address'] in card.inner_text()
                expected = list(dict.fromkeys(s['source_url'] for s in u['sources']))
                links = card.locator('.card-more-details ol a').evaluate_all("a=>a.map(x=>x.getAttribute('href'))")
                assert links == expected, (u['id'], links, expected)
            p.screenshot(path=f'osaka-previews/details{w}.png')
            assert p.locator('.card-more-details summary').count() == 23
            assert p.locator('.card-more-details a[href*="google.com/maps/"]').count() == 68
            assert '設置状況は未確認' in p.locator('.tokyo-card[data-id="u000280"]').inner_text()
            assert '大学院の設置なし' in p.locator('.tokyo-card[data-id="u000278"]').inner_text()
            assert '未確認' in p.locator('.tokyo-card[data-id="u000275"] .finished-facts').inner_text()
            assert '23,462人' in p.locator('.tokyo-card[data-id="u000273"] .finished-facts').inner_text()
            assert '4,312人' in p.locator('.tokyo-card[data-id="u000274"] .finished-facts').inner_text()

            for q, names in [
                ('大阪大学', ['大阪大学']),
                ('森之宮', ['大阪公立大学']),
                ('情報工学科', ['大阪大学', '大阪公立大学']),
                ('箕面', ['大阪大学', '大阪青山大学']),
                ('天王寺', ['大阪教育大学']),
                ('京都大学', []),
                ('大阪公立大学　看護', ['大阪公立大学']),
                ('常磐会学園大学', ['大阪常磐会大学']),
                ('大阪河﨑リハビリテーション大学', ['和泉大学']),
                ('和歌山', ['和泉大学']),
            ]:
                p.fill('#tokyo-search-input', q)
                assert p.locator('.tokyo-card h3').all_inner_texts() == names, (q, p.locator('#tokyo-result-count').inner_text())

            p.click('#clear-filters')
            assert p.locator('.tokyo-card').count() == 23

            p.click('#type-filters [data-type="national"]')
            assert p.locator('.tokyo-card').count() == 2
            p.click('#type-filters [data-type="public"]')
            assert p.locator('.tokyo-card h3').inner_text() == '大阪公立大学'
            p.click('#type-filters [data-type="private"]')
            assert p.locator('.tokyo-card').count() == 20
            p.fill('#tokyo-search-input', '診療放射線')
            assert p.locator('.tokyo-card').count() == 2
            p.click('#clear-filters')
            assert p.locator('.tokyo-card').count() == 23

            # Field discovery + compact mode + favorites + guided discovery
            p.click('.discovery-card[data-field="tech"]')
            assert '該当' in p.locator('#tokyo-result-count').inner_text()
            p.click('#clear-filters')
            p.click('#view-mode-switch [data-view-mode="compact"]')
            assert p.locator('#tokyo-grid.is-compact-view').count() == 1
            p.click('#view-mode-switch [data-view-mode="card"]')

            p.locator('.tokyo-card [data-fav-toggle]').first.click()
            assert '1' in p.locator('.header-fav .fav-count').inner_text()

            p.click('#guided-toggle-btn')
            p.select_option('#guided-field', 'health')
            p.select_option('#guided-pref', '大阪市')
            assert p.locator('#guided-preview-list .guided-preview-card').count() >= 1
            p.click('#guided-apply-btn')
            assert '大阪市' in p.locator('#active-filters-list').inner_text()
            p.click('#clear-filters')

            # Compare modal check
            p.goto(f'{base}osaka/?compare=u000273,u000275', wait_until='networkidle')
            p.wait_for_selector('#compare-dialog[open]')
            cmp_text = p.locator('#compare-table-wrap').inner_text()
            assert '大阪大学' in cmp_text and '大阪公立大学' in cmp_text
            assert '入学料 0円' not in cmp_text
            p.screenshot(path='osaka-previews/compare1366.png')
            p.click('.compare-dialog-close')

        assert p.locator('body').evaluate('e=>e.scrollWidth') <= w
        print(w, errors)
        assert not errors
        p.close()

    # Detail pages verification + desktop/mobile screenshots
    for uid, expected_name, must_contain in [
        ('u000273', '大阪大学', ['23,462人', '吹田市山田丘1-1', '11学部', '出典・最終確認日']),
        ('u000275', '大阪公立大学', ['森之宮キャンパス', '未確認', '出典・最終確認日']),
        ('u000278', '大阪行岡医療大学', ['大学院の設置なし']),
        ('u000280', '大阪信愛学院大学', ['設置状況は未確認']),
    ]:
        dp = browser.new_page(viewport={'width': 1366, 'height': 960}, locale='ja-JP')
        dp_errs = []
        dp.on('pageerror', lambda e: dp_errs.append(str(e)))
        dp.on('response', lambda r: dp_errs.append((r.status, r.url)) if r.status >= 400 else None)
        dp.route('**/*', lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1') else route.abort())
        dp.goto(f'{base}osaka/detail.html?id={uid}', wait_until='networkidle')
        dp.wait_for_selector('.detail-hero h1')
        body = dp.locator('#detail-root').inner_text()
        assert expected_name in body
        for s in must_contain:
            assert s in body, (uid, s)
        assert dp.locator('.complete-section').count() == 8
        assert dp.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        assert not dp_errs
        if uid == 'u000273':
            dp.screenshot(path='osaka-previews/detail_u000273_1366.png', full_page=True)
        dp.close()
    print('[PASS] Osaka detail pages verified (8 unified sections).')

    # Error handling check (503 on osaka_core_01.json)
    page = browser.new_page()
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(base.split('/tools/')[0] + '/') else r.abort())
    page.route('**/osaka/data/osaka_core_01.json', lambda r: r.fulfill(status=503))
    page.goto(base + 'osaka/')
    page.wait_for_selector('#tokyo-result-count a')
    assert page.locator('.tokyo-card').count() == 0
    assert page.locator('#tokyo-search-input').is_disabled()
    page.close()
    browser.close()
print('[PASS] All Osaka unified UI tests passed.')
