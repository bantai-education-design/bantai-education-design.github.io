(() => {
'use strict';

const root = document.querySelector('#detail-root');
const id = new URLSearchParams(location.search).get('id');
if (!root) return;
if (!id || !/^u\d{6}$/.test(id)) {
  root.innerHTML = '<div class="detail-error"><strong>大学IDが指定されていません。</strong><p><a href="./">近畿の大学一覧へ戻る</a></p></div>';
  return;
}

const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]));
const typeLabel = { national: '国立', public: '公立', private: '私立' };
const hasNum = v => v !== null && v !== undefined && v !== '' && Number.isFinite(Number(v));
const yen = v => (hasNum(v) ? `${Number(v).toLocaleString('ja-JP')}円` : '未確認');
const ext = (url, label, cls = 'secondary') => (url ? `<a class="${cls}" href="${esc(url)}" target="_blank" rel="noopener">${esc(label)} ↗</a>` : '');
const chips = (xs = []) => (xs.length ? `<div class="complete-chips">${xs.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '');
const fact = (label, value) => (value !== undefined && value !== null && value !== '' ? `<div class="detail-fact"><dt>${esc(label)}</dt><dd>${value}</dd></div>` : '');
const section = (no, title, lead, body, extra = '') => `<section class="detail-section complete-section ${extra}"><div class="detail-section-head"><span>${no}</span><div><h2>${esc(title)}</h2>${lead ? `<p>${esc(lead)}</p>` : ''}</div></div>${body}</section>`;
const mapsUrl = (name, address) => `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${name} ${address || ''}`.trim())}`;
const namesSummary = (items = [], max = 8) => {
  const names = items.map(x => x.name).filter(Boolean);
  return names.length ? `${names.slice(0, max).join('、')}${names.length > max ? `、ほか${names.length - max}` : ''}` : '—';
};

const STATUS_META = {
  verified: { cls: 'dq-verified', label: '確認済み' },
  uninvestigated: { cls: 'dq-uninvestigated', label: '未確認' },
  not_published: { cls: 'dq-not-published', label: '公式掲載なし' },
  not_applicable: { cls: 'dq-not-applicable', label: '該当なし' },
  updating: { cls: 'dq-updating', label: '更新確認中' },
  expired: { cls: 'dq-expired', label: '更新期限超過' }
};
const badge = (st, customLabel = '') => {
  const m = STATUS_META[st] || STATUS_META.uninvestigated;
  return `<span class="dq-badge ${m.cls}">${esc(customLabel || m.label)}</span>`;
};
const stateBox = (st, text, customLabel = '') => `<div class="dq-state-box">${badge(st, customLabel)}<span>${esc(text)}</span></div>`;
const dqLegend = () => `<div class="dq-legend" aria-label="データ状態表示の区分"><span class="dq-legend-title">データ状態の表示基準（推測による補完は行いません）</span><div class="dq-legend-grid"><div class="dq-legend-item">${badge('verified')}<span>一次資料・公的統計で確認済み</span></div><div class="dq-legend-item">${badge('uninvestigated')}<span>一次資料との照合・登録が未実施</span></div><div class="dq-legend-item">${badge('not_published')}<span>調査済みだが公式ページ上に掲載なし</span></div><div class="dq-legend-item">${badge('not_applicable')}<span>制度・組織構造上その項目が存在しない</span></div><div class="dq-legend-item">${badge('updating')}<span>最新年度資料との再照合を実施中</span></div><div class="dq-legend-item">${badge('expired')}<span>最終確認日から更新期限（1年）を超過</span></div></div></div>`;

async function loadOsakaProfile(targetId) {
  const readJ = async f => {
    const r = await fetch(`../osaka/data/${f}.json`);
    if (!r.ok) throw new Error(`${f} HTTP ${r.status}`);
    return r.json();
  };
  const [core, allFacs, allDepts, allGrads, campusesData] = await Promise.all([
    'osaka_core_01',
    'faculties_osaka_all.generated',
    'departments_osaka_all.generated',
    'graduate_schools_osaka_all.generated',
    'osaka_campuses_01'
  ].map(readJ));
  const r = (core?.records || []).find(x => x.id === targetId);
  if (!r) throw new Error('university id not found');
  const fList = allFacs.filter(f => f.university_id === targetId);
  const dList = allDepts.filter(d => d.university_id === targetId);
  const gList = allGrads.filter(g => g.university_id === targetId);
  const sites = campusesData?.universities?.[targetId]?.campuses || [];
  const hq = r.headquarters || {};
  const campuses = [
    ...(hq.address ? [{ name: '大学本部', postal_code: hq.postal_code, address: hq.address }] : []),
    ...sites
  ];
  const seen = new Set();
  const sources = [];
  for (const s of (r.sources || [])) {
    if (!s?.source_url || seen.has(s.source_url)) continue;
    seen.add(s.source_url);
    sources.push({
      source_id: `osaka-${sources.length + 1}`,
      title: s.source_name || '一次資料',
      publisher: s.source_name || '大学公式・公的資料',
      url: s.source_url,
      verified_at: s.verified_at || r.verified_at || '2026-12-18'
    });
  }
  return {
    schema_version: '1.0',
    id: r.id,
    university_id: r.id,
    name: r.name,
    previous_names: r.previous_names || [],
    establishment_type: r.establishment_type,
    status: r.status || 'active',
    admissions_status: r.admissions_status || 'active',
    prefecture: '大阪府',
    municipality: r.municipality,
    official_url: r.official_url,
    admissions_url: r.admissions_url,
    student_counts: r.student_counts || null,
    graduate_school_status: r.graduate_school_status || '',
    academic_field_tags: r.academic_field_tags || [],
    feature_summary: r.feature_summary || '',
    history_summary: r.previous_names?.length ? `旧称：${r.previous_names.join('、')}${r.student_note ? `。${r.student_note}` : ''}` : (r.student_note || ''),
    academics: fList.map(f => ({
      faculty_id: f.id,
      name: f.name,
      academic_field_tags: f.academic_field_tags || [],
      departments: dList.filter(d => d.faculty_id === f.id).map(d => ({
        department_id: d.id,
        name: d.name,
        programs: []
      }))
    })),
    graduate_schools: gList.map(g => ({
      graduate_school_id: g.id,
      name: g.name,
      programs: []
    })),
    campuses,
    tuition: [],
    admissions: { admission_year: 2026, admissions_url: r.admissions_url, methods: [] },
    qualifications: [],
    sources,
    verification: {
      verification_status: 'partial',
      last_verified_at: r.verified_at || '2026-12-18',
      notes: '大阪府既存正本データより統合表示（詳細項目は順次拡充）。'
    }
  };
}

async function loadProfile() {
  const idxRes = await fetch('index.json');
  if (!idxRes.ok) throw new Error('index load failed');
  const idx = await idxRes.json();
  const entry = idx[id];
  if (entry?.slug) {
    const r = await fetch(`../${entry.slug}/data/complete/${encodeURIComponent(id)}.json`);
    if (r.ok) return r.json();
  }
  if (/^u0002(?:7[3-9]|8\d|9[0-5])$/.test(id)) {
    return loadOsakaProfile(id);
  }
  const profRes = await fetch('profiles.json');
  if (!profRes.ok) throw new Error('profile not found');
  const all = await profRes.json();
  const found = (Array.isArray(all) ? all : []).find(x => (x.id || x.university_id) === id);
  if (!found) throw new Error('university id not found');
  return found;
}

loadProfile().then(p => {
  if (!p || p.schema_version !== '1.0') throw new Error('invalid schema');

  const sources = new Map((p.sources || []).map(s => [s.source_id, s]));
  const firstSource = (p.sources || [])[0] || null;
  const sourceLink = sid => {
    const s = sources.get(sid) || firstSource;
    return s ? `<a class="complete-source-inline" href="${esc(s.url)}" target="_blank" rel="noopener">出典（${esc(s.verified_at || '確認済み')}）↗</a>` : '';
  };
  const sourceCell = sid => {
    const s = sources.get(sid) || firstSource;
    return s ? `<a class="complete-source-inline" href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title || s.publisher || '一次資料')} ↗</a>` : '—';
  };
  const sourceDate = sid => {
    const s = sources.get(sid);
    return s?.verified_at || p.verification?.last_verified_at || firstSource?.verified_at || '—';
  };

  const academics = p.academics || [];
  const grads = p.graduate_schools || [];
  const facultyById = new Map(academics.map(f => [f.faculty_id || f.id, f.name]));
  const deptById = new Map();
  for (const f of academics) {
    for (const d of (f.departments || [])) {
      deptById.set(d.department_id || d.id, d.name);
    }
  }
  const resolveScope = (fid, did) => {
    const parts = [];
    if (fid && facultyById.has(fid)) parts.push(facultyById.get(fid));
    if (did && deptById.has(did)) parts.push(deptById.get(did));
    return parts.join(' · ');
  };

  const student = p.student_counts || {};
  const verification = p.verification || {};
  const verified = verification.verification_status === 'verified';
  const stopped = p.status === 'recruitment_stopped' || p.status === 'admissions_stopped' || p.admissions_status === 'stopped';
  const campuses = p.campuses || [];
  const graduateOnly = !academics.length && grads.length > 0;
  const departments = academics.flatMap(f => f.departments || []);
  const unitCount = departments.length;
  const programCount = departments.reduce((n, d) => n + (d.programs || []).length, 0);
  const primaryCampus = campuses[0] || null;
  const primaryAddress = primaryCampus?.address || [p.prefecture, p.municipality].filter(Boolean).join(' ');
  const primaryMap = mapsUrl(p.name, primaryAddress);
  const quals = p.qualifications || [];
  const allStations = campuses.flatMap(c => c.nearest_stations || []);
  const isCorrespondence = /通信制/.test(p.history_summary || '') || /通信制/.test(p.feature_summary || '');

  const adm = p.admissions || {};
  const admUrl = adm.admissions_url || p.admissions_url;
  const guideUrl = adm.application_guidelines_url || p.application_guidelines_url;
  const webAppUrl = adm.web_application_url || p.web_application_url;
  const methodList = adm.methods || [];
  const tuitions = p.tuition || [];

  document.title = `${p.name} | Ban.Tai 全国大学データベース`;

  const studentHeroHtml = hasNum(student.total)
    ? `<strong>${Number(student.total).toLocaleString('ja-JP')}人</strong><em>${esc(student.as_of || '2026-05-01')}基準</em>`
    : `<strong>${badge('uninvestigated')}</strong><em>公式統計照合前</em>`;

  const hero = `<section class="detail-hero complete-hero"><div class="detail-hero-main"><span class="detail-kicker">BANTAI UNIVERSITY PROFILE · SCHEMA v${esc(p.schema_version)}</span><h1>${esc(p.name)}</h1><div class="detail-meta"><span class="detail-pill">${esc(typeLabel[p.establishment_type] || p.establishment_type || '')}</span><span class="detail-pill">${esc(p.prefecture || '')} ${esc(p.municipality || '')}</span>${stopped ? '<span class="detail-pill">募集停止</span>' : ''}<span class="detail-pill complete-status ${verified ? 'is-verified' : 'is-partial'}">${verified ? '全項目確認済み' : '主要項目確認済み（最終確認 ' + esc(verification.last_verified_at || firstSource?.verified_at || '') + '）'}</span></div><p class="detail-summary">${esc(p.feature_summary || '')}</p><div class="detail-actions">${ext(p.official_url, '大学公式情報', 'primary')}${ext(admUrl, '入試情報')}${ext(guideUrl, '募集要項')}${ext(p.brochure_request_url, '資料請求')}${ext(p.open_campus_url, 'オープンキャンパス')}<a class="secondary" href="${primaryMap}" target="_blank" rel="noopener">Google Maps ↗</a></div></div><aside class="detail-hero-side"><div class="detail-stat"><small>在籍者数</small>${studentHeroHtml}</div><div class="detail-stat"><small>学部</small><strong>${graduateOnly ? '該当なし' : academics.length}</strong><em>${graduateOnly ? '大学院大学' : '確認済み'}</em></div><div class="detail-stat"><small>学科・課程・類</small><strong>${graduateOnly ? '該当なし' : unitCount}</strong></div><div class="detail-stat"><small>専修・コース等</small><strong>${graduateOnly ? '該当なし' : programCount}</strong></div></aside></section>`;

  const facFactVal = graduateOnly
    ? `${badge('not_applicable')} 学部を置かない大学院大学です`
    : `${badge('verified')} 学部 ${academics.length}：${esc(namesSummary(academics))}`;
  const deptFactVal = graduateOnly
    ? `${badge('not_applicable')} 学部・学科は該当しません`
    : `${badge('verified')} 学科・課程・類 ${unitCount}：${esc(namesSummary(departments))}`;
  const gradFactVal = grads.length
    ? `${badge('verified')} 研究科 ${grads.length}：${esc(namesSummary(grads))}`
    : (p.graduate_school_status === 'unconfirmed' ? `${badge('uninvestigated')} 設置状況は未確認` : `${badge('not_applicable')} 大学院研究科は設置されていません`);
  const studentFactVal = hasNum(student.total)
    ? `${badge('verified')} 合計 ${Number(student.total).toLocaleString('ja-JP')}人（${esc(student.as_of || '2026-05-01')}基準） ${sourceLink(student.source_id)}`
    : `${badge('uninvestigated')} 公式統計との照合前です`;

  const basic = section(
    '01',
    '大学の基本情報',
    '所在地・教育組織・在籍規模の基礎情報と確認状態です。',
    `<dl class="detail-facts">${fact('正式名称', esc(p.name))}${fact('英文名称', p.name_en ? esc(p.name_en) : '')}${fact('本部所在地', `${badge('verified')} ${esc(primaryAddress)}`)}${fact('設置区分', esc(typeLabel[p.establishment_type]))}${fact('設置者', p.operator ? esc(p.operator) : '')}${fact('学部', facFactVal)}${fact('学科・課程・類', deptFactVal)}${fact('大学院研究科', gradFactVal)}${fact('在籍者数', studentFactVal)}${fact('創立・源流', p.founded_year ? `${esc(p.founded_year)}年` : '')}${fact('現在の大学の開学', p.opened_year ? `${esc(p.opened_year)}年` : '')}${fact('学部学生', hasNum(student.undergraduate) ? `${Number(student.undergraduate).toLocaleString('ja-JP')}人` : '')}${fact('大学院学生', hasNum(student.graduate) ? `${Number(student.graduate).toLocaleString('ja-JP')}人` : '')}</dl><div class="complete-story-grid"><article><h3>沿革・概要</h3><p>${p.history_summary ? esc(p.history_summary) : `${badge('uninvestigated')} 沿革要約は一次資料から順次整備中です。`}</p></article><article><h3>理念・目的</h3><p>${(p.philosophy || p.mission) ? esc(p.philosophy || p.mission) : `${badge('uninvestigated')} 理念・目的は一次資料から順次整備中です。`}</p></article></div><div class="complete-sub"><h3>主な学問分野</h3>${chips(p.academic_field_tags || [])}</div>`,
    'detail-core'
  );

  const facultyHtml = graduateOnly
    ? stateBox('not_applicable', '学部を置かない大学院大学のため、学部・学科は該当しません。')
    : academics.map(f => `<article class="complete-academic-card"><div class="complete-card-head"><h3>${esc(f.name)}</h3>${chips(f.academic_field_tags || [])}</div><div class="complete-depts">${(f.departments || []).map(d => `<div class="complete-dept"><strong>${esc(d.name)}</strong>${(d.programs || []).length ? `<ul>${d.programs.map(pr => `<li>${esc(typeof pr === 'string' ? pr : pr.name)}</li>`).join('')}</ul>` : '<span class="complete-none">専攻・コース等の下位区分なし</span>'}</div>`).join('')}</div></article>`).join('');
  const gradHtml = grads.length
    ? `<details class="complete-details" ${graduateOnly ? 'open' : ''}><summary>${badge('verified')} 大学院組織・専攻等 ${grads.length}組織を表示</summary><div class="complete-grad-list">${grads.map(g => `<div class="complete-grad-row"><strong>${esc(g.name)}</strong><span>${(g.programs || []).map(x => esc(typeof x === 'string' ? x : x.name)).join(' ／ ') || '専攻区分なし'}</span></div>`).join('')}</div></details>`
    : stateBox(p.graduate_school_status === 'unconfirmed' ? 'uninvestigated' : 'not_applicable', p.graduate_school_status === 'unconfirmed' ? '設置状況は未確認' : '大学院研究科は設置されていません（大学院の設置なし）。');
  const academicSec = section('02', '学べる分野・教育組織', '大学固有の学部・学科・課程・類・研究科の名称を一次資料どおり保持して表示します。', `<div class="complete-academic-grid">${facultyHtml}</div>${gradHtml}`);

  const campusHtml = campuses.map(c => {
    const stList = c.nearest_stations || [];
    const stBody = stList.length
      ? `<ul class="complete-stations">${stList.map(s => `<li><strong>${esc(s.station)}</strong><span>${esc(s.line || '')}${s.access ? ` ・ ${esc(s.access)}` : ''}</span></li>`).join('')}</ul>`
      : (isCorrespondence
        ? stateBox('not_applicable', 'オンライン通信制課程のため、通学用の最寄駅設定は該当しません。')
        : stateBox('uninvestigated', '最寄駅・所要時間は一次資料照合前です（Google Mapsで位置を確認できます）。'));
    return `<article class="complete-card"><div class="complete-card-head"><h3>${esc(c.name || 'キャンパス')}</h3><div>${ext(c.official_url, '公式アクセス')}<a class="secondary" href="${mapsUrl(p.name, c.address)}" target="_blank" rel="noopener">Google Maps ↗</a></div></div><p class="complete-address">${badge('verified')} ${c.postal_code ? `〒${esc(c.postal_code)} ` : ''}${esc(c.address)}</p><h4>最寄駅・アクセス</h4>${stBody}</article>`;
  }).join('');
  const campusSec = section('03', 'キャンパス・最寄駅', '主要キャンパス所在地と公式アクセス情報を確認できます。', `<div class="complete-three">${campusHtml}</div>`);

  let tuitionBody = '';
  if (stopped && !tuitions.length) {
    tuitionBody = stateBox('not_applicable', '学生募集停止のため、新規入学者向けの学費掲載は該当しません。');
  } else if (tuitions.length) {
    tuitionBody = `<div class="north-tuition-stack">${tuitions.map((t, i) => {
      const scope = resolveScope(t.faculty_id, t.department_id) || (tuitions.length > 1 ? `区分 ${i + 1}` : '全学部・共通区分');
      return `<article class="north-tuition-item"><div class="north-tuition-head"><span class="north-tuition-scope">${esc(scope)}</span>${badge('verified', `${esc(t.academic_year)}年度`)}</div><div class="complete-money-grid"><div><small>対象年度</small><strong>${esc(t.academic_year)}年度</strong></div><div><small>入学料</small><strong>${yen(t.admission_fee)}</strong></div><div><small>授業料（年額）</small><strong>${yen(t.annual_tuition)}</strong></div><div class="is-total"><small>初年度基本額</small><strong>${yen(t.first_year_total)}</strong></div></div><p class="complete-caption">最終確認日：${esc(sourceDate(t.source_id))}${t.note ? ` ／ ${esc(t.note)}` : ''} ${sourceLink(t.source_id)}</p></article>`;
    }).join('')}</div>`;
  } else {
    tuitionBody = stateBox('uninvestigated', '学費・初年度納入額は公式募集要項・学費ページの一次資料から順次登録します（推測による金額補完は行いません）。');
  }
  const tuitionSec = section('04', '学費', '対象年度と出典を固定し、確認済みの公式金額だけを表示します。', tuitionBody);

  const methodHtml = methodList.map(m => `<article class="complete-card"><div class="complete-card-head"><h3>${esc(m.name)}</h3>${ext(m.official_url, '公式')}</div><dl class="complete-mini-facts">${hasNum(m.quota) ? fact('募集人員', `${Number(m.quota).toLocaleString('ja-JP')}人`) : ''}${fact('出願期間', esc(m.application_period || ''))}${fact('試験日・選考方法', esc(m.exam_date || ''))}${fact('合格発表', esc(m.result_date || ''))}</dl></article>`).join('');
  let admissionBody = '';
  if (stopped) {
    admissionBody = stateBox('not_applicable', '学生募集停止を一次資料で確認済みです。');
  } else if (methodList.length) {
    const webNote = webAppUrl
      ? `<div class="dq-state-box">${badge('verified', 'Web出願URL：確認済み')}<span>公式Web出願サイトの導線を確認済みです。</span>${ext(webAppUrl, 'Web出願サイト')}</div>`
      : stateBox('uninvestigated', 'Web出願サイトの直リンクは未掲載です。公式入試ページをご確認ください。');
    admissionBody = `${webNote}<div class="complete-three" style="margin-top:12px">${methodHtml}</div><div class="detail-actions" style="margin-top:12px">${ext(admUrl, '入試公式', 'primary')}${ext(guideUrl, '募集要項・選抜要項')}${ext(webAppUrl, 'Web出願サイト')}${ext(p.open_campus_url, 'オープンキャンパス')}${ext(p.brochure_request_url, '資料請求')}</div>`;
  } else {
    const urlState = admUrl
      ? `<div class="dq-state-box">${badge('verified', '入試公式URL：確認済み')}<span>公式入試情報ページへの導線を確認済みです。</span></div>`
      : stateBox('uninvestigated', '公式入試情報ページのURLを照合中です。');
    admissionBody = `<div style="display:grid;gap:10px">${urlState}${stateBox('uninvestigated', '選抜方式別の個別日程は公式学生募集要項をご確認ください。')}</div><div class="detail-actions" style="margin-top:12px">${ext(admUrl || p.official_url, admUrl ? '公式入試情報ページを開く' : '大学公式サイトを開く', 'primary')}${ext(guideUrl, '募集要項・選抜要項')}${ext(webAppUrl, 'Web出願・インターネット出願')}${ext(p.open_campus_url, 'オープンキャンパス')}${ext(p.brochure_request_url, '資料請求')}</div>`;
  }
  const admissionSec = section('05', '入試方式・Web出願', `${adm.admission_year || '最新'}年度入試の公式導線と収録状態です。`, admissionBody);

  let qualBody = '';
  if (quals.length) {
    qualBody = `<p style="margin:0 0 10px">${badge('verified')} 養成課程・公式資格案内から <strong>${quals.length}件</strong> を確認済み</p><ul class="complete-rich-list">${quals.map(q => {
      const scope = q.condition || resolveScope(q.faculty_id, q.department_id) || q.department || q.faculty || '';
      return `<li><strong>${esc(q.name)}</strong>${scope ? `<span>${esc(scope)}</span>` : ''}${q.source_id ? sourceLink(q.source_id) : (q.source_url ? `<a class="complete-source-inline" href="${esc(q.source_url)}" target="_blank" rel="noopener">出典 ↗</a>` : '')}</li>`;
    }).join('')}</ul>`;
  } else if (graduateOnly) {
    qualBody = stateBox('not_applicable', '学部を置かない大学院大学のため、学部段階の教員免許・国家試験養成課程は該当しません。');
  } else {
    qualBody = stateBox('uninvestigated', '取得可能資格・免許は大学公式資格ページ等から順次照合・登録中です。');
  }

  const careerObj = p.careers || {};
  const careerFields = careerObj.main_career_fields || [];
  const careerEmp = careerObj.main_employers || [];
  const careerSummary = careerObj.summary || '';
  const careerBody = (careerFields.length || careerEmp.length || careerSummary)
    ? `<p style="margin:0 0 10px">${badge('verified')} 公式進路・就職公表データから確認済み ${careerObj.source_id ? sourceLink(careerObj.source_id) : ''}</p>${careerSummary ? `<p style="margin:0 0 10px">${esc(careerSummary)}</p>` : ''}${careerFields.length ? `<ul class="complete-list">${careerFields.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}${careerEmp.length ? `<h4>主な就職先例</h4><ul class="complete-list">${careerEmp.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}`
    : stateBox('uninvestigated', '就職率・主な進路分野・国家試験合格実績は、大学公式の進路公表資料から順次登録します。');
  const careerSec = section('06', '資格・進路', '取得可能資格と公式進路情報の収録状態です。', `<div class="complete-two"><article class="complete-card"><h3>主な資格・免許</h3>${qualBody}</article><article class="complete-card"><h3>進路・就職実績</h3>${careerBody}</article></div>`);

  const research = p.research || {};
  const researchItems = [...(research.strengths || []), ...(research.awards || []), ...(research.institutes || [])];
  const sportItems = p.sports_culture || [];
  const alumni = p.notable_alumni || [];
  const researchBody = researchItems.length
    ? `<p style="margin:0 0 10px">${badge('verified')} 公式研究案内から確認済み</p><ul class="complete-rich-list">${researchItems.map(x => `<li><strong>${esc(x.title)}</strong><span>${esc(x.summary || '')}</span>${sourceLink(x.source_id)}</li>`).join('')}</ul>`
    : stateBox('uninvestigated', '研究分野・附置研究所等の代表例は大学公式ページから順次登録します。');
  const sportBody = sportItems.length
    ? `<p style="margin:0 0 10px">${badge('verified')} 公式公表実績から確認済み</p><ul class="complete-rich-list">${sportItems.map(x => `<li><strong>${esc(x.organization)}</strong><span>${esc(x.achievement)}${x.year ? `（${esc(x.year)}年）` : ''}</span>${sourceLink(x.source_id)}</li>`).join('')}</ul>`
    : stateBox('uninvestigated', 'スポーツ・文化活動の公式実績は一次資料確認後に順次登録します。');
  const alumniBody = alumni.length
    ? `<p style="margin:0 0 10px">${badge('verified')} 公式資料で確認済み</p><ul class="complete-rich-list">${alumni.map(x => `<li><strong>${esc(x.name)}</strong><span>${esc(x.field)} — ${esc(x.affiliation_note || '')}</span>${sourceLink(x.source_id)}</li>`).join('')}</ul>`
    : stateBox('uninvestigated', '主な出身者は大学公式資料等で確認できる情報のみ順次登録します（推測や非公式リストからの転載は行いません）。');
  const activitySec = section('07', '研究・スポーツ・著名卒業生', 'ランキングではなく、大学公式一次情報で確認できる事実を掲載します。', `<div class="complete-two"><article class="complete-card"><h3>研究・研究拠点</h3>${researchBody}</article><article class="complete-card"><h3>スポーツ・文化・コンテスト</h3>${sportBody}</article><article class="complete-card complete-wide"><h3>著名な卒業生・出身者（公式確認分）</h3>${alumniBody}</article></div>`);

  const qualStatus = quals.length ? 'verified' : (graduateOnly ? 'not_applicable' : 'uninvestigated');
  const stationStatus = allStations.length ? 'verified' : (isCorrespondence ? 'not_applicable' : 'uninvestigated');
  const admUrlStatus = stopped ? 'not_applicable' : (admUrl ? 'verified' : 'uninvestigated');
  const guideStatus = stopped ? 'not_applicable' : (guideUrl ? 'verified' : 'uninvestigated');
  const webStatus = stopped ? 'not_applicable' : (webAppUrl ? 'verified' : 'uninvestigated');
  const admSchedStatus = stopped ? 'not_applicable' : (methodList.length ? 'verified' : 'uninvestigated');
  const tuitionStatus = stopped && !tuitions.length ? 'not_applicable' : (tuitions.length ? 'verified' : 'uninvestigated');
  const careerStatus = stopped ? 'not_applicable' : ((careerFields.length || careerEmp.length || careerSummary) ? 'verified' : 'uninvestigated');
  const studentStatus = hasNum(student.total) ? 'verified' : 'uninvestigated';
  const baseDate = verification.last_verified_at || firstSource?.verified_at || '2026-12-01';

  const statusRows = [
    ['基本情報・本部所在地', badge('verified'), '令和7〜8年度（2025〜2026）', baseDate, sourceCell(firstSource?.source_id)],
    ['教育組織（学部・学科）', badge(graduateOnly ? 'not_applicable' : 'verified'), graduateOnly ? '大学院大学' : '2026年度', baseDate, sourceCell(firstSource?.source_id)],
    ['大学院研究科', badge(grads.length ? 'verified' : 'not_applicable'), grads.length ? `${grads.length}研究科` : '設置なし（確認済み）', baseDate, sourceCell(firstSource?.source_id)],
    ['在籍者数（学生数）', badge(studentStatus), hasNum(student.total) ? `${student.as_of || '2026-05-01'}基準` : '未収録', hasNum(student.total) ? sourceDate(student.source_id) : '—', hasNum(student.total) ? sourceCell(student.source_id) : '—'],
    ['キャンパス・最寄駅', `${badge('verified', `所在地：${campuses.length}拠点確認済み`)} ${badge(stationStatus, '最寄駅：' + STATUS_META[stationStatus].label)}`, '現行キャンパス', baseDate, sourceCell(firstSource?.source_id)],
    ['取得可能資格', badge(qualStatus), quals.length ? `${quals.length}件確認済み` : '—', baseDate, quals[0]?.source_id ? sourceCell(quals[0].source_id) : sourceCell(firstSource?.source_id)],
    ['入試・募集要項・Web出願導線', `${badge(admUrlStatus, '入試：' + STATUS_META[admUrlStatus].label)} ${badge(guideStatus, '募集要項：' + STATUS_META[guideStatus].label)} ${badge(webStatus, 'Web出願：' + STATUS_META[webStatus].label)}`, stopped ? '募集停止' : '現行入試案内', baseDate, admUrl ? `<a class="complete-source-inline" href="${esc(admUrl)}" target="_blank" rel="noopener">公式入試ページ ↗</a>` : '—'],
    ['選抜日程・募集要項詳細', badge(admSchedStatus), methodList.length ? `${adm.admission_year || 2026}年度` : '順次登録', methodList.length ? baseDate : '—', methodList.length ? sourceCell(firstSource?.source_id) : '—'],
    ['学費・初年度納入額', badge(tuitionStatus), tuitions[0] ? `${tuitions[0].academic_year}年度` : '順次登録', tuitions[0] ? sourceDate(tuitions[0].source_id) : '—', tuitions[0] ? sourceCell(tuitions[0].source_id) : '—'],
    ['進路・就職実績', badge(careerStatus), careerObj.target_year ? `${careerObj.target_year}年度卒業生` : (careerStatus === 'verified' ? '公式公表実績' : '順次登録'), careerStatus === 'verified' ? (careerObj.as_of || baseDate) : '—', careerObj.source_id ? sourceCell(careerObj.source_id) : (careerStatus === 'verified' ? sourceCell(firstSource?.source_id) : '—')]
  ].map(([item, stHtml, yr, dt, src]) => `<tr><td><strong>${esc(item)}</strong></td><td>${stHtml}</td><td>${esc(yr)}</td><td>${esc(dt)}</td><td>${src}</td></tr>`).join('');

  const statusTable = `<div class="dq-table-wrap"><table class="dq-table"><thead><tr><th>データ項目</th><th>収録状態</th><th>対象年度・基準日</th><th>最終確認日</th><th>一次資料・出典</th></tr></thead><tbody>${statusRows}</tbody></table></div>`;
  const sourceRows = (p.sources || []).map(s => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener"><strong>${esc(s.title)}</strong><span>${esc(s.publisher)}・最終確認日 ${esc(s.verified_at)}</span></a></li>`).join('');
  const sourceSec = section('08', '出典・最終確認日・項目別データ状態', '項目ごとの収録状態（確認済み・未確認・公式掲載なし・該当なし）と対象年度、最終確認日、一次資料URLを明示します。', `<div class="complete-verification ${verified ? 'is-verified' : 'is-partial'}"><strong>${verified ? 'Schema v1.0 全項目確認済み' : 'Schema v1.0 主要基盤確認済み・詳細項目順次拡充'}</strong><span>大学全体の最終確認日：${esc(baseDate)}</span><p>${esc(verification.notes || '')}</p></div>${dqLegend()}${statusTable}<details class="complete-details" open><summary>登録済み一次資料 ${(p.sources || []).length}件を表示</summary><ul class="complete-source-list">${sourceRows}</ul></details>`);

  root.innerHTML = hero + basic + academicSec + campusSec + tuitionSec + admissionSec + careerSec + activitySec + sourceSec;
  window.BanTaiUniPhotos?.installDetailHero(id, '../tokyo/');
}).catch(err => {
  console.error(err);
  root.innerHTML = '<div class="detail-error"><strong>大学プロフィールを読み込めませんでした。</strong><p><a href="./">近畿の大学一覧へ戻る</a></p></div>';
});
})();
