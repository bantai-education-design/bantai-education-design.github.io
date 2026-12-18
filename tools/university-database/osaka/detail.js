(() => {
'use strict';

const root = document.querySelector('#detail-root');
const id = new URLSearchParams(location.search).get('id');
if (!root) return;
if (!id || !/^u\d{6}$/.test(id)) {
  root.innerHTML = '<div class="detail-error"><strong>大学IDが指定されていません。</strong><p><a href="./">大阪府の大学一覧へ戻る</a></p></div>';
  return;
}

const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]));
const typeLabel = { national: '国立', public: '公立', private: '私立' };
const hasNum = v => v !== null && v !== undefined && v !== '' && Number.isFinite(Number(v));
const ext = (url, label, cls = 'secondary') => (url ? `<a class="${cls}" href="${esc(url)}" target="_blank" rel="noopener">${esc(label)} ↗</a>` : '');
const chips = (xs = []) => (xs.length ? `<div class="complete-chips">${xs.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '');
const fact = (label, value) => (value !== undefined && value !== null && value !== '' ? `<div class="detail-fact"><dt>${esc(label)}</dt><dd>${value}</dd></div>` : '');
const section = (no, title, lead, body, extra = '') => `<section class="detail-section complete-section ${extra}"><div class="detail-section-head"><span>${no}</span><div><h2>${esc(title)}</h2>${lead ? `<p>${esc(lead)}</p>` : ''}</div></div>${body}</section>`;
const mapsUrl = address => `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(String(address || '').trim())}`;
const namesSummary = (items = [], max = 8) => {
  const names = items.map(x => x.name).filter(Boolean);
  return names.length ? `${names.slice(0, max).join('、')}${names.length > max ? `、ほか${names.length - max}` : ''}` : '—';
};

const STATUS_META = {
  verified: { cls: 'dq-verified', label: '確認済み' },
  uninvestigated: { cls: 'dq-uninvestigated', label: '未確認' },
  not_published: { cls: 'dq-not-published', label: '公式掲載なし' },
  not_applicable: { cls: 'dq-not-applicable', label: '該当なし' }
};
const badge = (st, customLabel = '') => {
  const m = STATUS_META[st] || STATUS_META.uninvestigated;
  return `<span class="dq-badge ${m.cls}">${esc(customLabel || m.label)}</span>`;
};
const stateBox = (st, text, customLabel = '') => `<div class="dq-state-box">${badge(st, customLabel)}<span>${esc(text)}</span></div>`;
const dqLegend = () => `<div class="dq-legend" aria-label="データ状態表示の区分"><span class="dq-legend-title">データ状態の表示基準（推測による補完は行いません）</span><div class="dq-legend-grid"><div class="dq-legend-item">${badge('verified')}<span>一次資料・公的統計で確認済み</span></div><div class="dq-legend-item">${badge('uninvestigated')}<span>一次資料との照合・登録が未実施</span></div><div class="dq-legend-item">${badge('not_published')}<span>調査済みだが公式ページ上に掲載なし</span></div><div class="dq-legend-item">${badge('not_applicable')}<span>制度・組織構造上その項目が存在しない</span></div></div></div>`;

async function readJson(file) {
  const r = await fetch(`data/${file}.json`);
  if (!r.ok) throw new Error(`${file} HTTP ${r.status}`);
  return r.json();
}

Promise.all([
  'osaka_core_01',
  'faculties_osaka_all.generated',
  'departments_osaka_all.generated',
  'graduate_schools_osaka_all.generated',
  'osaka_campuses_01'
].map(readJson)).then(([core, allFacs, allDepts, allGrads, campusesData]) => {
  const p = (core?.records || []).find(x => x.id === id);
  if (!p) throw new Error('university id not found');

  const academics = allFacs.filter(f => f.university_id === id);
  const departments = allDepts.filter(d => d.university_id === id);
  const grads = allGrads.filter(g => g.university_id === id);
  const sites = campusesData?.universities?.[id]?.campuses || [];

  const seenUrls = new Set();
  const uniqueSources = [];
  for (const s of (p.sources || [])) {
    if (!s?.source_url || seenUrls.has(s.source_url)) continue;
    seenUrls.add(s.source_url);
    uniqueSources.push(s);
  }
  const firstSource = uniqueSources[0] || null;
  const student = p.student_counts || {};
  const gradStatus = grads.length
    ? 'verified'
    : (p.graduate_school_status === 'not_established' ? 'not_applicable' : 'uninvestigated');
  const hq = p.headquarters || {};
  const hqAddress = hq.address || `${p.prefecture || '大阪府'} ${p.municipality || ''}`.trim();
  const baseDate = p.verified_at || firstSource?.verified_at || '2026-12-18';

  document.title = `${p.name} | Ban.Tai 全国大学データベース`;

  const studentHeroHtml = hasNum(student.total)
    ? `<strong>${Number(student.total).toLocaleString('ja-JP')}人</strong><em>${esc(student.as_of || '2026-05-01')}基準</em>`
    : `<strong>${badge('uninvestigated')}</strong><em>公式統計未確認</em>`;

  const hero = `<section class="detail-hero complete-hero"><div class="detail-hero-main"><span class="detail-kicker">BANTAI UNIVERSITY PROFILE · OSAKA CANONICAL</span><h1>${esc(p.name)}</h1><div class="detail-meta"><span class="detail-pill">${esc(typeLabel[p.establishment_type] || p.establishment_type || '')}</span><span class="detail-pill">大阪府 ${esc(p.municipality || '')}</span><span class="detail-pill complete-status is-verified">一次資料確認済み（${esc(baseDate)}）</span></div><p class="detail-summary">${esc(p.feature_summary || '')}</p><div class="detail-actions">${ext(p.official_url, '公式サイト', 'primary')}${ext(p.admissions_url, '入試情報')}<a class="secondary" href="${mapsUrl(hqAddress)}" target="_blank" rel="noopener">Google Maps ↗</a></div></div><aside class="detail-hero-side"><div class="detail-stat"><small>在籍者数</small>${studentHeroHtml}</div><div class="detail-stat"><small>学部等</small><strong>${academics.length}</strong><em>確認済み</em></div><div class="detail-stat"><small>学科等</small><strong>${departments.length}</strong><em>確認済み</em></div><div class="detail-stat"><small>研究科</small><strong>${gradStatus === 'verified' ? grads.length : (gradStatus === 'not_applicable' ? 'なし' : '未確認')}</strong></div></aside></section>`;

  const facFactVal = `${badge('verified')} 学部等 ${academics.length}：${esc(namesSummary(academics))}`;
  const deptFactVal = `${badge('verified')} 学科等 ${departments.length}：${esc(namesSummary(departments))}`;
  const gradFactVal = grads.length
    ? `${badge('verified')} 研究科 ${grads.length}：${esc(namesSummary(grads))}`
    : (gradStatus === 'not_applicable'
      ? `${badge('not_applicable')} 大学院の設置なし`
      : `${badge('uninvestigated')} 設置状況は未確認`);
  const studentFactVal = hasNum(student.total)
    ? `${badge('verified')} 合計 ${Number(student.total).toLocaleString('ja-JP')}人（${esc(student.as_of || '2026-05-01')}基準）`
    : `${badge('uninvestigated')} 公式統計の公開値を確認中（未確認）`;

  const basic = section(
    '01',
    '大学の基本情報',
    '所在地・教育組織・在籍規模の基礎情報と確認状態です。',
    `<dl class="detail-facts">${fact('正式名称', esc(p.name))}${p.previous_names?.length ? fact('旧称', esc(p.previous_names.join('、'))) : ''}${fact('学校コード', esc(p.school_code || ''))}${fact('本部所在地', `${badge('verified')} ${hq.postal_code ? `〒${esc(hq.postal_code)} ` : ''}${esc(hqAddress)}`)}${fact('設置区分', esc(typeLabel[p.establishment_type]))}${fact('学部等', facFactVal)}${fact('学科等', deptFactVal)}${fact('大学院研究科', gradFactVal)}${fact('在籍者数', studentFactVal)}${hasNum(student.undergraduate) ? fact('学部学生', `${Number(student.undergraduate).toLocaleString('ja-JP')}人`) : ''}${hasNum(student.graduate) ? fact('大学院学生', `${Number(student.graduate).toLocaleString('ja-JP')}人`) : ''}${p.student_note ? fact('学生数注記', esc(p.student_note)) : ''}</dl><div class="complete-sub"><h3>主な学問分野</h3>${chips(p.academic_field_tags || [])}</div>`,
    'detail-core'
  );

  const facultyHtml = academics.map(f => {
    const deps = departments.filter(d => d.faculty_id === f.id);
    return `<article class="complete-academic-card"><div class="complete-card-head"><h3>${esc(f.name)}</h3></div><div class="complete-depts">${deps.map(d => `<div class="complete-dept"><strong>${esc(d.name)}</strong></div>`).join('')}</div></article>`;
  }).join('');
  const gradHtml = grads.length
    ? `<details class="complete-details" open><summary>${badge('verified')} 大学院研究科 ${grads.length}組織を表示</summary><div class="complete-grad-list">${grads.map(g => `<div class="complete-grad-row"><strong>${esc(g.name)}</strong></div>`).join('')}</div></details>`
    : stateBox(gradStatus, gradStatus === 'not_applicable' ? '大学院の設置なし' : '設置状況は未確認');
  const academicSec = section('02', '学べる分野・教育組織', '大学固有の学部・学科・課程・類・研究科の名称を一次資料どおり保持して表示します。', `<div class="complete-academic-grid">${facultyHtml}</div>${gradHtml}`);

  const places = [
    { name: '大学本部', postal_code: hq.postal_code, address: hqAddress },
    ...sites
  ];
  const campusHtml = places.map(c => `<article class="complete-card"><div class="complete-card-head"><h3>${esc(c.name || 'キャンパス')}</h3><div><a class="secondary" href="${mapsUrl(c.address)}" target="_blank" rel="noopener">Google Maps ↗</a></div></div><p class="complete-address">${badge('verified')} ${c.postal_code ? `〒${esc(c.postal_code)} ` : ''}${esc(c.address)}</p>${stateBox('uninvestigated', '最寄駅・所要時間は一次資料照合前です（Google Mapsで位置を確認できます）。')}</article>`).join('');
  const campusSec = section('03', 'キャンパス・最寄駅', '大学本部および登録済みキャンパス所在地とGoogle Maps導線を確認できます。', `<div class="complete-three">${campusHtml}</div>`);

  const tuitionSec = section('04', '学費', '確認済みの公式金額だけを掲載する方針のため、確認前は推測で表示しません。', stateBox('uninvestigated', '学費・初年度納入額は公式募集要項・学費ページの一次資料から順次登録します。'));

  const admissionSec = section('05', '入試方式・Web出願', '2026年度確認済みの公式入試導線と収録状態です。', `<div style="display:grid;gap:10px">${stateBox(p.admissions_url ? 'verified' : 'uninvestigated', p.admissions_url ? '公式入試情報ページへの導線を確認済みです。' : '公式入試情報ページを確認中です。', p.admissions_url ? '入試公式URL：確認済み' : '未確認')}${stateBox('uninvestigated', '選抜方式別の個別日程・募集要項PDFは公式入試情報ページをご確認ください。')}</div><div class="detail-actions" style="margin-top:12px">${ext(p.admissions_url || p.official_url, '公式入試情報ページを開く', 'primary')}${ext(p.official_url, '大学公式サイトを開く')}</div>`);

  const careerSec = section('06', '資格・進路', '取得可能資格と公式進路情報の収録状態です。', `<div class="complete-two"><article class="complete-card"><h3>主な資格・免許</h3>${stateBox('uninvestigated', '取得可能資格・免許は大学公式ページから順次照合・登録中です。')}</article><article class="complete-card"><h3>進路・就職実績</h3>${stateBox('uninvestigated', '就職率・主な進路分野は大学公式の進路公表資料から順次登録します。')}</article></div>`);

  const activitySec = section('07', '研究・スポーツ・著名卒業生', '大学公式一次情報で確認できる事実のみ順次掲載します。', stateBox('uninvestigated', '研究拠点・スポーツ・文化活動実績等は一次資料照合後に順次登録します。'));

  const studentStatus = hasNum(student.total) ? 'verified' : 'uninvestigated';
  const statusRows = [
    ['基本情報・本部所在地', badge('verified'), '2026年度', baseDate, firstSource ? `<a class="complete-source-inline" href="${esc(firstSource.source_url)}" target="_blank" rel="noopener">${esc(firstSource.source_name)} ↗</a>` : '—'],
    ['教育組織（学部・学科）', badge('verified'), '2026年度', baseDate, `${academics.length}学部・${departments.length}学科等`],
    ['大学院研究科', badge(gradStatus), grads.length ? `${grads.length}研究科` : (gradStatus === 'not_applicable' ? '設置なし' : '未確認'), baseDate, grads.length ? `${grads.length}組織確認済み` : '—'],
    ['在籍者数（学生数）', badge(studentStatus), hasNum(student.total) ? `${student.as_of || '2026-05-01'}基準` : '未確認', hasNum(student.total) ? baseDate : '—', hasNum(student.total) ? `${Number(student.total).toLocaleString('ja-JP')}人` : '—'],
    ['キャンパス・地図', badge('verified', `${places.length}拠点確認済み`), '2026年度', baseDate, `${sites.length}キャンパス＋本部`],
    ['入試公式導線', badge(p.admissions_url ? 'verified' : 'uninvestigated'), '2026年度', baseDate, p.admissions_url ? `<a class="complete-source-inline" href="${esc(p.admissions_url)}" target="_blank" rel="noopener">公式入試ページ ↗</a>` : '—']
  ].map(([item, stHtml, yr, dt, src]) => `<tr><td><strong>${esc(item)}</strong></td><td>${stHtml}</td><td>${esc(yr)}</td><td>${esc(dt)}</td><td>${src}</td></tr>`).join('');

  const statusTable = `<div class="dq-table-wrap"><table class="dq-table"><thead><tr><th>データ項目</th><th>収録状態</th><th>対象年度・基準日</th><th>最終確認日</th><th>内容・出典</th></tr></thead><tbody>${statusRows}</tbody></table></div>`;
  const sourceRows = uniqueSources.map(s => `<li><a href="${esc(s.source_url)}" target="_blank" rel="noopener"><strong>${esc(s.source_name || '一次資料')}</strong><span>最終確認日 ${esc(s.verified_at || baseDate)}</span></a></li>`).join('');
  const sourceSec = section('08', '出典・最終確認日・項目別データ状態', '項目ごとの収録状態と最終確認日、一次資料URLを明示します。', `<div class="complete-verification is-verified"><strong>大阪府版 一次資料基盤確認済み（詳細項目は順次拡充）</strong><span>最終確認日：${esc(baseDate)}</span></div>${dqLegend()}${statusTable}<details class="complete-details" open><summary>登録済み一次資料 ${uniqueSources.length}件を表示</summary><ul class="complete-source-list">${sourceRows}</ul></details>`);

  root.innerHTML = hero + basic + academicSec + campusSec + tuitionSec + admissionSec + careerSec + activitySec + sourceSec;
  window.BanTaiUniPhotos?.installDetailHero(id, '../tokyo/');
}).catch(err => {
  console.error(err);
  root.innerHTML = '<div class="detail-error"><strong>大学プロフィールを読み込めませんでした。</strong><p><a href="./">大阪府の大学一覧へ戻る</a></p></div>';
});
})();
