(() => {
'use strict';

const SEARCH_STATE_KEY = 'bantai:university-db:osaka:search-state:v1';
const FAV_KEY = 'bantai:university-db:osaka:favorites:v1';
const NOTES_KEY = 'bantai:university-db:osaka:favorite-notes:v1';
const PAGE_SIZE = 24;

const MAIN_AREAS = ['大阪市', '吹田市', '東大阪市', '堺市', '茨木市', '箕面市', '柏原市'];
const ALL_AREA_FILTERS = [...MAIN_AREAS, 'その他府内'];
const GRAD_LABELS = {
  has_grad: '大学院あり',
  not_established: '大学院の設置なし',
  unconfirmed: '設置状況は未確認'
};

const FIELD_CATEGORIES = [
  { id: 'all', label: 'すべて', re: null },
  { id: 'tech', label: '情報・AI・工学', re: /情報|AI|データ|DX|工学|理工|電気|電子|通信|ロボ|建築|数理/i },
  { id: 'health', label: '医療・看護・薬・保健', re: /医学|歯学|薬学|看護|医療|保健|リハビリ|理学療法|作業療法|臨床|助産|鍼灸|柔道整復|生命|獣医/i },
  { id: 'law_econ', label: '経済・経営・法・政治', re: /経済|経営|商学|会計|マーケ|イノベーション|MBA|法学|法律|政治|政策|行政|公共/i },
  { id: 'human_soc', label: '人文・心理・社会・福祉', re: /文学|人文|歴史|宗教|仏教|神学|心理|人間|社会|福祉|ソーシャル|観光|メディア|リベラルアーツ/i },
  { id: 'edu', label: '教育・保育・子ども', re: /教育|保育|児童|子ども|こども/i },
  { id: 'global', label: '国際・語学', re: /国際|語学|外国語|地域研究|日本研究|グローバル/i },
  { id: 'arts', label: '芸術・デザイン・音楽', re: /芸術|美術|デザイン|音楽|映像|表現|アニメ|マンガ|写真|舞台|演奏|ファッション/i },
  { id: 'sci_agri', label: '理学・農学・環境・食', re: /理学|自然科学|農学|園芸|環境|海洋|水産|獣医|動物|食|栄養|家政|生活科学/i },
  { id: 'sports', label: 'スポーツ・健康', re: /体育|スポーツ|健康|武道|ダンス/i }
];

const THEME_NAMES = {
  tech: '情報・AI・工学',
  health: '医療・保健・生命',
  arts: '芸術・デザイン',
  global: '国際・語学',
  education: '教育・子ども',
  science: '理学・環境',
  sports: 'スポーツ',
  social: '人文・社会',
  classic: '総合'
};
const THEME_RULES = [
  ['health', /医学|医療|看護|薬学|保健|歯学|鍼灸|柔道整復|生命|獣医/],
  ['arts', /芸術|美術|音楽|デザイン|映像|演劇|舞踊|表現/],
  ['tech', /情報|AI|工学|理工|通信|電気|電子|データ|DX|数理/],
  ['science', /理学|農学|環境|海洋|水産|獣医|化学|生物|科学/],
  ['global', /国際|語学|外国語|地域研究|日本研究|グローバル/],
  ['education', /教育|保育|幼児|子ども|児童/],
  ['sports', /スポーツ|体育|健康スポーツ|武道|ダンス/],
  ['social', /法学|政治|経済|経営|商学|社会|福祉|政策|観光|心理|文学|人文|宗教/]
];

const TYPE_LABEL = { national: '国立', public: '公立', private: '私立' };
const TYPE_ORDER = { national: 0, public: 1, private: 2 };
const SCALE_LABELS = { small: '小規模（1,500人未満）', medium: '中規模（1,500〜4,999人）', large: '大規模（5,000人以上）' };

const SVG_EXT = '<svg class="ui-svg-icon" width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3h7v7M13 3L6 10M11 9v4H3V5h4"/></svg>';
const SVG_MAP = '<svg class="ui-svg-icon" width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M8 14s5-4.2 5-8A5 5 0 0 0 3 6c0 3.8 5 8 5 8z"/><circle cx="8" cy="6" r="1.8"/></svg>';
const SVG_FILTER = '<svg class="ui-svg-icon" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 3.5h12L9.5 8.5v4.5l-3-1.5V8.5L2 3.5z"/></svg>';
const SVG_SORT = '<svg class="ui-svg-icon" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 3v10M5 13l-2.5-2.5M5 13l2.5-2.5M11 13V3M11 3L8.5 5.5M11 3l2.5 2.5"/></svg>';
const SVG_COMPARE = '<svg class="ui-svg-icon" width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="2" y="2.5" width="5" height="11" rx="1"/><rect x="9" y="2.5" width="5" height="11" rx="1"/></svg>';

let savedSession = null;
try {
  savedSession = JSON.parse(sessionStorage.getItem(SEARCH_STATE_KEY) || 'null');
} catch {}
if (!location.search && savedSession && savedSession.returning && savedSession.search) {
  try {
    history.replaceState(null, '', `${location.pathname}${savedSession.search}${location.hash}`);
  } catch {}
}

const params = new URLSearchParams(location.search);
const initialLimit = Math.max(
  PAGE_SIZE,
  Number(params.get('limit')) || (savedSession?.returning && savedSession?.limit ? Number(savedSession.limit) : PAGE_SIZE) || PAGE_SIZE
);
const initialView = (params.get('view') || (savedSession?.returning ? savedSession.view : '')) === 'compact' ? 'compact' : 'card';
const initialCompare = (params.get('compare') || (savedSession?.returning ? savedSession.compare : '') || '')
  .split(',')
  .map(x => x.trim())
  .filter(x => /^u\d{6}$/.test(x))
  .slice(0, 4);

const rawArea = params.get('area') || params.get('pref');
const resolvedArea = ALL_AREA_FILTERS.includes(rawArea) ? rawArea : 'all';

const state = {
  rows: [],
  manifest: null,
  q: params.get('q') || '',
  pref: resolvedArea,
  withCampus: params.get('campus') === '1' && resolvedArea !== 'all',
  type: ['national', 'public', 'private'].includes(params.get('type')) ? params.get('type') : 'all',
  grad: ['has_grad', 'not_established', 'unconfirmed'].includes(params.get('grad')) ? params.get('grad') : 'all',
  sort: ['default', 'name', 'municipality', 'type', 'students-desc', 'students-asc'].includes(params.get('sort')) ? params.get('sort') : 'default',
  field: FIELD_CATEGORIES.some(c => c.id === params.get('field')) ? params.get('field') : 'all',
  dept: params.get('dept') || '',
  scale: ['small', 'medium', 'large'].includes(params.get('scale')) ? params.get('scale') : 'all',
  view: initialView,
  limit: initialLimit,
  faculties: new Map(),
  departments: new Map(),
  graduateSchools: new Map(),
  campusIdx: new Map(),
  images: new Map(),
  compare: new Set(initialCompare),
  compareDiffOnly: params.get('diff') === '1'
};

let favorites = new Set();
let notes = {};
try { favorites = new Set(JSON.parse(localStorage.getItem(FAV_KEY) || '[]')); } catch {}
try { notes = JSON.parse(localStorage.getItem(NOTES_KEY) || '{}') || {}; } catch {}
const saveFavorites = () => { try { localStorage.setItem(FAV_KEY, JSON.stringify([...favorites])); } catch {} };
const saveNotes = () => { try { localStorage.setItem(NOTES_KEY, JSON.stringify(notes)); } catch {} };
window.getFavoriteNote = id => String(notes[id] || '');
window.setFavoriteNote = (id, text) => {
  const v = String(text || '').slice(0, 120);
  if (v.trim()) notes[id] = v;
  else delete notes[id];
  saveNotes();
};

const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]));
const normText = (v = '') => String(v ?? '').normalize('NFKC').toLowerCase().replace(/\s+/g, '');
const hasNum = v => v !== null && v !== undefined && v !== '' && Number.isFinite(Number(v));
const prefOf = row => row.prefecture || row.headquarters?.prefecture || '大阪府';
const municipality = row => row.municipality || row.headquarters?.municipality || '所在地確認中';
const studentTotal = row => (hasNum(row.student_counts?.total) ? Number(row.student_counts.total) : 0);
const formatStudents = row => (studentTotal(row) ? `${studentTotal(row).toLocaleString('ja-JP')}人` : '未確認');
const mapsUrl = (row, place = null) => {
  const addr = String(place?.address || row.headquarters?.address || `${prefOf(row)} ${municipality(row)}`).trim();
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(addr)}`;
};
const detailUrl = row => `detail.html?id=${encodeURIComponent(row.id)}`;

const grid = document.querySelector('#tokyo-grid');
const countEl = document.querySelector('#tokyo-result-count');
const input = document.querySelector('#tokyo-search-input');
const deptInput = document.querySelector('#dept-search-input');
const clearQueryBtn = document.querySelector('#clear-query-btn');
const sortSelect = document.querySelector('#sort-select');
const scaleSelect = document.querySelector('#scale-select');

function matchesAreaBucket(muni, area) {
  if (!area || area === 'all') return true;
  if (area === 'その他府内') return muni && !MAIN_AREAS.includes(muni);
  return muni === area;
}

function campusCities(row) {
  return (state.campusIdx.get(row.id)?.campuses || []).map(c => c.municipality).filter(Boolean);
}

function normalizeRecords(core, faculties, departments, graduateSchools, campusesData) {
  const campMap = campusesData?.universities || {};
  return (core?.records || []).map((r, idx) => {
    const id = r.id;
    const fList = faculties.filter(f => f.university_id === id);
    const dList = departments.filter(d => d.university_id === id);
    const gList = graduateSchools.filter(g => g.university_id === id);
    const sites = campMap[id]?.campuses || [];
    const seenUrls = new Set();
    const uniqueSources = [];
    for (const s of (r.sources || [])) {
      if (!s?.source_url || seenUrls.has(s.source_url)) continue;
      seenUrls.add(s.source_url);
      uniqueSources.push(s);
    }

    state.faculties.set(id, fList);
    state.departments.set(id, dList);
    state.graduateSchools.set(id, gList);
    state.campusIdx.set(id, {
      prefectures: [...new Set(sites.map(c => c.prefecture).filter(Boolean))],
      campuses: sites
    });

    const gradState = gList.length
      ? 'has_grad'
      : (r.graduate_school_status === 'not_established' ? 'not_established' : 'unconfirmed');

    return {
      ...r,
      orderIndex: idx,
      admissions_status: r.status === 'admissions_stopped' || r.admissions_status === 'stopped' ? 'stopped' : 'active',
      gradState,
      uniqueSources
    };
  });
}

function academicNames(row) {
  const g = state.graduateSchools.get(row.id) || [];
  const d = state.departments.get(row.id) || [];
  return [
    ...(state.faculties.get(row.id) || []).map(x => x.name),
    ...d.map(x => x.name),
    ...g.map(x => x.name)
  ];
}

function matchesField(row, fieldId = state.field) {
  if (!fieldId || fieldId === 'all') return true;
  const cat = FIELD_CATEGORIES.find(c => c.id === fieldId);
  if (!cat || !cat.re) return true;
  return [...(row.academic_field_tags || []), ...academicNames(row)].some(t => cat.re.test(t));
}

function matchesScale(row, scale = state.scale) {
  if (!scale || scale === 'all') return true;
  const n = studentTotal(row);
  if (!n) return false;
  if (scale === 'small') return n < 1500;
  if (scale === 'medium') return n >= 1500 && n < 5000;
  if (scale === 'large') return n >= 5000;
  return true;
}

function matchesDept(row, deptQuery = state.dept) {
  const dq = normText(deptQuery);
  if (!dq) return true;
  return academicNames(row).some(n => normText(n).includes(dq));
}

function searchable(row) {
  const sites = state.campusIdx.get(row.id)?.campuses || [];
  return normText([
    row.name,
    ...(row.previous_names || []),
    prefOf(row),
    municipality(row),
    row.headquarters?.address,
    ...sites.flatMap(c => [c.name, c.prefecture, c.municipality, c.address]),
    row.feature_summary,
    row.student_note,
    ...(row.academic_field_tags || []),
    ...academicNames(row)
  ].filter(Boolean).join(' '));
}

function matchReasons(row) {
  const items = activeFilterItems();
  if (!items.length) return [];
  const reasons = [];
  if (state.pref !== 'all') {
    if (matchesAreaBucket(municipality(row), state.pref)) reasons.push(`本部所在地：${municipality(row)}`);
    else if (state.withCampus) {
      const cs = (state.campusIdx.get(row.id)?.campuses || []).filter(c => matchesAreaBucket(c.municipality, state.pref)).map(c => c.name || c.municipality).slice(0, 2);
      if (cs.length) reasons.push(`キャンパス：${cs.join('・')}`);
    }
  }
  if (state.type !== 'all') reasons.push(`設置区分：${TYPE_LABEL[row.establishment_type] || ''}`);
  if (state.field && state.field !== 'all') {
    const cat = FIELD_CATEGORIES.find(c => c.id === state.field);
    if (cat && cat.re) {
      const tags = (row.academic_field_tags || []).filter(t => cat.re.test(t)).slice(0, 2);
      reasons.push(`分野：${tags.length ? tags.join('・') : cat.label}`);
    }
  }
  if (state.dept.trim()) {
    const dq = normText(state.dept);
    const us = [...new Set(academicNames(row).filter(n => normText(n).includes(dq)))].slice(0, 2);
    reasons.push(`学部・学科等：${us.length ? us.join('・') : state.dept.trim()}`);
  }
  if (state.grad !== 'all') reasons.push(`大学院：${GRAD_LABELS[state.grad] || ''}`);
  if (state.scale && state.scale !== 'all') reasons.push(`規模：在籍者数 ${formatStudents(row)}（${SCALE_LABELS[state.scale]}）`);

  const words = state.q.trim().split(/\s+/).filter(Boolean).map(normText);
  if (words.length) {
    const fields = [
      row.name,
      ...(row.previous_names || []),
      row.headquarters?.address || '',
      ...academicNames(row),
      ...(state.campusIdx.get(row.id)?.campuses || []).flatMap(s => [s.name, s.address])
    ].filter(Boolean);
    const hits = [...new Set(fields.filter(f => words.some(w => normText(f).includes(w))))];
    if (hits.length) reasons.push(`一致語：「${hits.slice(0, 3).join(' ／ ')}」`);
    else reasons.push(`条件一致：「${state.q.trim()}」`);
  }
  return reasons;
}

function matchesAll(row, ov = {}) {
  const rawQ = ov.q ?? state.q;
  const words = rawQ.trim().split(/\s+/).filter(Boolean).map(normText);
  const pref = ov.pref ?? state.pref;
  const withCampus = ov.withCampus ?? state.withCampus;
  const type = ov.type ?? state.type;
  const field = ov.field ?? state.field;
  const dept = ov.dept ?? state.dept;
  const grad = ov.grad ?? state.grad;
  const scale = ov.scale ?? state.scale;

  const areaOk = pref === 'all'
    || matchesAreaBucket(municipality(row), pref)
    || (withCampus && campusCities(row).some(c => matchesAreaBucket(c, pref)));

  return (
    areaOk &&
    (type === 'all' || row.establishment_type === type) &&
    matchesField(row, field) &&
    matchesDept(row, dept) &&
    (grad === 'all' || row.gradState === grad) &&
    matchesScale(row, scale) &&
    (!words.length || words.every(w => searchable(row).includes(w)))
  );
}

function activeFilterItems() {
  const items = [];
  if (state.q.trim()) items.push({ key: 'q', label: `キーワード: ${state.q.trim()}` });
  if (state.pref !== 'all') items.push({ key: 'pref', label: `エリア: ${state.pref}` });
  if (state.type !== 'all') items.push({ key: 'type', label: `設置区分: ${TYPE_LABEL[state.type] || state.type}` });
  if (state.field && state.field !== 'all') {
    const cat = FIELD_CATEGORIES.find(c => c.id === state.field);
    items.push({ key: 'field', label: `分野: ${cat ? cat.label : state.field}` });
  }
  if (state.dept.trim()) items.push({ key: 'dept', label: `学部・学科: ${state.dept.trim()}` });
  if (state.grad !== 'all') items.push({ key: 'grad', label: `大学院: ${GRAD_LABELS[state.grad] || state.grad}` });
  if (state.scale && state.scale !== 'all') items.push({ key: 'scale', label: `大学規模: ${SCALE_LABELS[state.scale] || state.scale}` });
  if (state.withCampus && state.pref !== 'all') items.push({ key: 'withCampus', label: `${state.pref}のキャンパスを含む` });
  return items;
}

function sortRows(rows) {
  const c = new Intl.Collator('ja');
  if (state.sort === 'default') return [...rows].sort((a, b) => a.orderIndex - b.orderIndex);
  return [...rows].sort((a, b) => {
    if (state.sort === 'municipality') {
      return c.compare(municipality(a), municipality(b)) || c.compare(a.name, b.name);
    }
    if (state.sort === 'type') {
      return ((TYPE_ORDER[a.establishment_type] ?? 9) - (TYPE_ORDER[b.establishment_type] ?? 9)) || a.orderIndex - b.orderIndex;
    }
    if (state.sort === 'students-desc') {
      return studentTotal(b) - studentTotal(a) || c.compare(a.name, b.name);
    }
    if (state.sort === 'students-asc') {
      const sa = studentTotal(a) || Number.MAX_SAFE_INTEGER;
      const sb = studentTotal(b) || Number.MAX_SAFE_INTEGER;
      return sa - sb || c.compare(a.name, b.name);
    }
    return c.compare(a.name, b.name);
  });
}

function syncUrl() {
  const p = new URLSearchParams();
  if (state.q) p.set('q', state.q);
  if (state.pref !== 'all') p.set('area', state.pref);
  if (state.type !== 'all') p.set('type', state.type);
  if (state.field && state.field !== 'all') p.set('field', state.field);
  if (state.dept) p.set('dept', state.dept);
  if (state.grad !== 'all') p.set('grad', state.grad);
  if (state.scale && state.scale !== 'all') p.set('scale', state.scale);
  if (state.withCampus && state.pref !== 'all') p.set('campus', '1');
  if (state.sort !== 'default') p.set('sort', state.sort);
  if (state.view === 'compact') p.set('view', 'compact');
  if (state.limit > PAGE_SIZE) p.set('limit', String(state.limit));
  if (state.compare.size) p.set('compare', [...state.compare].join(','));
  if (state.compareDiffOnly && state.compare.size >= 2) p.set('diff', '1');
  try {
    history.replaceState(null, '', `${location.pathname}${p.toString() ? `?${p}` : ''}${location.hash}`);
  } catch {}
}

function saveSearchSession(cardId = '', returning = false) {
  try {
    const prev = JSON.parse(sessionStorage.getItem(SEARCH_STATE_KEY) || 'null') || {};
    sessionStorage.setItem(SEARCH_STATE_KEY, JSON.stringify({
      search: location.search || '',
      scrollY: Math.round(window.scrollY || prev.scrollY || 0),
      cardId: cardId || prev.cardId || '',
      limit: state.limit,
      view: state.view,
      compare: [...state.compare].join(','),
      returning: !!returning,
      ts: Date.now()
    }));
  } catch {}
}

function finishedTheme(row) {
  const f = state.faculties.get(row.id) || [];
  const g = state.graduateSchools.get(row.id) || [];
  const text = [...(row.academic_field_tags || []), ...f.map(x => x.name), ...g.map(x => x.name), row.name || ''].join(' ');
  for (const [theme, re] of THEME_RULES) if (re.test(text)) return theme;
  return 'classic';
}

function finishedVisual(row, theme, extraHtml = '') {
  const label = TYPE_LABEL[row.establishment_type] || '';
  const themeName = THEME_NAMES[theme] || THEME_NAMES.classic;
  const imgRec = state.images.get(row.id) || null;
  if (window.BanTaiUniPhotos?.renderCardVisual) {
    return window.BanTaiUniPhotos.renderCardVisual(row, theme, extraHtml, label, themeName, imgRec, '../tokyo/');
  }
  return `<div class="card-visual finished-campus-visual" aria-label="${esc(row.name)}の案内ビジュアル"><div class="campus-scene" aria-hidden="true"><span class="campus-sun"></span><span class="campus-building"><i></i><i></i><i></i></span><span class="campus-tree tree-a"></span><span class="campus-tree tree-b"></span><span class="campus-student student-a"></span><span class="campus-student student-b"></span></div><span class="visual-label">${esc(label)}</span><span class="visual-theme">${esc(themeName)}</span>${extraHtml}</div>`;
}

function shortSummary(text = '') {
  const s = String(text || '').trim();
  return s.length > 82 ? `${s.slice(0, 80)}…` : s;
}

function rowVerifiedDate(row) {
  if (row.verified_at) return row.verified_at;
  const dates = (row.sources || []).map(s => s.verified_at).filter(Boolean).sort();
  return dates.length ? dates[dates.length - 1] : '2026-12-18';
}

function studentCardHtml(row) {
  const n = studentTotal(row);
  if (n > 0) {
    const asOf = row.student_counts?.as_of;
    return `<strong>${n.toLocaleString('ja-JP')}人</strong>${asOf ? `<span class="card-fact-sub">${esc(asOf)}基準</span>` : ''}`;
  }
  return '<strong><span class="dq-badge dq-uninvestigated">未確認</span></strong>';
}

function gradCardHtml(row, g) {
  if (g.length) {
    return `<div><small>大学院</small><strong>${g.length}研究科</strong><span class="card-fact-sub">確認済み</span></div>`;
  }
  if (row.gradState === 'not_established') {
    return '<div><small>大学院</small><strong>設置なし</strong><span class="card-fact-sub">大学院の設置なし</span></div>';
  }
  return '<div><small>大学院</small><strong><span class="dq-badge dq-uninvestigated">未確認</span></strong><span class="card-fact-sub">設置状況は未確認</span></div>';
}

function campusBadgeHtml(row) {
  const sites = state.campusIdx.get(row.id)?.campuses || [];
  const externalPrefs = [...new Set(sites.map(c => c.prefecture).filter(p => p && p !== '大阪府'))];
  if (state.pref !== 'all' && !matchesAreaBucket(municipality(row), state.pref)) {
    const cs = sites.filter(c => matchesAreaBucket(c.municipality, state.pref));
    if (cs.length) {
      return `<div class="campus-badge"><span>📍 ${esc(state.pref)}のキャンパス</span>${esc(cs.map(c => c.name || c.municipality).join('・'))}<small>本部：${esc(municipality(row))}</small></div>`;
    }
  }
  if (externalPrefs.length) {
    return `<div class="campus-badge"><span>📍 府外キャンパス</span>${esc(externalPrefs.join('・'))}にもキャンパスあり</div>`;
  }
  return '';
}

function cardActionLinks(row) {
  const detail = detailUrl(row);
  const official = row.official_url || detail;
  const admissions = row.admissions_url || row.official_url || detail;
  return `<div class="card-actions finished-card-actions"><a class="btn official-card-link" href="${esc(official)}"${row.official_url ? ' target="_blank" rel="noopener"' : ''}>公式サイト ${SVG_EXT}</a><a class="btn primary admissions-card-link" href="${esc(admissions)}"${(row.admissions_url || row.official_url) ? ' target="_blank" rel="noopener"' : ''}>入試情報 ${SVG_EXT}</a><a class="btn map-card-link" href="${esc(mapsUrl(row))}" target="_blank" rel="noopener">${SVG_MAP} 地図 ${SVG_EXT}</a></div>`;
}

function cardExpandableDetails(row, f, d, g) {
  const sites = state.campusIdx.get(row.id)?.campuses || [];
  const hq = row.headquarters || {};
  const facHtml = f.map(x => {
    const deps = d.filter(dep => dep.faculty_id === x.id).map(dep => dep.name).join('、');
    return `<div class="card-more-group"><strong>${esc(x.name)}</strong><div class="finished-fields">${deps ? esc(deps) : '学科等情報なし'}</div></div>`;
  }).join('');

  const gradHtml = g.length
    ? `<ul class="card-more-stations">${g.map(x => `<li><b>${esc(x.name)}</b></li>`).join('')}</ul>`
    : `<p style="margin:4px 0;font-size:.82rem;color:#475569">${row.gradState === 'not_established' ? '大学院の設置なし' : '設置状況は未確認'}</p>`;

  const placeItems = [
    { name: '大学本部', postal_code: hq.postal_code, address: hq.address || `${prefOf(row)} ${municipality(row)}` },
    ...sites
  ];
  const campHtml = `<ul class="card-more-stations">${placeItems.map(pl => `<li><b>${esc(pl.name || 'キャンパス')}</b> ${pl.postal_code ? `〒${esc(pl.postal_code)} ` : ''}${esc(pl.address || '')} <a href="${esc(mapsUrl(row, pl))}" target="_blank" rel="noopener">地図 ↗</a></li>`).join('')}</ul>`;

  const srcHtml = `<ol style="margin:6px 0 0;padding-left:18px;font-size:.78rem">${(row.uniqueSources || []).map(s => `<li><a href="${esc(s.source_url)}" target="_blank" rel="noopener">${esc(s.source_name || '一次資料')} ↗</a> <small>確認日 ${esc(s.verified_at || '')}</small></li>`).join('')}</ol>`;

  return `<details class="card-more-details"><summary>＋ 学部・学科(${d.length})・大学院・キャンパス・出典(${row.uniqueSources.length})</summary><div class="card-more-body">${facHtml}<div class="card-more-group"><strong>大学院</strong>${gradHtml}</div><div class="card-more-group"><strong>本部・キャンパス・地図</strong>${campHtml}</div>${row.student_note ? `<p style="margin:6px 0;font-size:.78rem;color:#475569">${esc(row.student_note)}</p>` : ''}<div class="card-more-group"><strong>一次資料出典</strong>${srcHtml}</div></div></details>`;
}

function renderCard(row) {
  const f = state.faculties.get(row.id) || [];
  const d = state.departments.get(row.id) || [];
  const g = state.graduateSchools.get(row.id) || [];
  const fields = (row.academic_field_tags || []).slice(0, 3);
  const compared = state.compare.has(row.id);
  const isFav = favorites.has(row.id);
  const theme = finishedTheme(row);
  const summary = shortSummary(row.feature_summary || '大学の特色・学び・基本情報を詳細ページで確認できます。');
  const reasons = matchReasons(row);
  const reasonHtml = reasons.length ? `<div class="card-match-reasons" aria-label="検索条件との一致理由"><strong>一致した条件</strong><span>${reasons.map(r => esc(r)).join(' ／ ')}</span></div>` : '';
  const fieldHtml = fields.length ? `<div class="finished-fields">${fields.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '';
  const academicUnits = [...f.slice(0, 2).map(x => x.name), ...d.slice(0, 1).map(x => x.name)].filter(Boolean);
  const academicHtml = academicUnits.length ? `<div class="finished-fields academic-units">${academicUnits.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '';
  const expandHtml = cardExpandableDetails(row, f, d, g);
  const organizationText = `学部 ${f.length} / 学科等 ${d.length}`;
  const vDate = rowVerifiedDate(row);
  const oldNameHtml = row.previous_names?.length ? `<p class="card-old-name">旧称：${esc(row.previous_names.join('、'))}</p>` : '';
  const favBtn = `<button type="button" class="favorite-toggle${isFav ? ' active' : ''}" data-fav-toggle="${esc(row.id)}" aria-pressed="${isFav}" aria-label="${esc(row.name)}を${isFav ? 'お気に入りから外す' : 'お気に入りに追加'}" title="${esc(row.name)}を${isFav ? 'お気に入りから外す' : 'お気に入りに追加'}">${isFav ? '♥' : '♡'}</button>`;
  const memoHtml = (isFav || notes[row.id])
    ? `<div class="favorite-note-box"><label class="favorite-note-label"><span>📝 個人メモ（端末保存）</span><input type="text" class="favorite-note-input" maxlength="120" data-fav-card-note="${esc(row.id)}" value="${esc(notes[row.id] || '')}" placeholder="志望理由・気になる学部・キャンパスなどをメモ"></label></div>`
    : '';
  const studentCompact = studentTotal(row) > 0 ? `学生数 ${formatStudents(row)}` : '学生数 未確認';
  const gradCompact = g.length ? `研究科 ${g.length}` : (row.gradState === 'not_established' ? '大学院なし' : '大学院 未確認');

  if (state.view === 'compact') {
    const typeText = esc(TYPE_LABEL[row.establishment_type] || '');
    return `<article class="university-card tokyo-card finished-university-card finished-card-mounted is-compact-card theme-${theme}${isFav ? ' is-favorite' : ''}" data-type="${esc(row.establishment_type)}" data-id="${esc(row.id)}" data-detail-url="${esc(detailUrl(row))}" data-card-ready="true" tabindex="0" role="link" aria-label="${esc(row.name)}の詳細を見る"><div class="card-body compact-card-body"><div class="compact-card-main"><div class="finished-card-top compact-card-top"><span class="compact-type-pill type-${esc(row.establishment_type)}">${typeText}</span><span class="status-pill tag active">募集継続</span><span class="place-pill">大阪府 ${esc(municipality(row))}</span><span class="compact-meta-fact">${studentCompact}</span><span class="compact-meta-fact">${esc(organizationText)}</span><span class="compact-meta-fact">${esc(gradCompact)}</span>${favBtn}</div><h3>${esc(row.name)}</h3>${oldNameHtml}${campusBadgeHtml(row)}${reasonHtml}<div class="compact-tags-row">${fieldHtml}${academicHtml}</div>${expandHtml}${memoHtml}</div><div class="compact-card-side"><a class="btn card-detail-open" href="${esc(detailUrl(row))}">大学の詳細を見る →</a>${cardActionLinks(row)}<button class="compare-toggle ${compared ? 'active' : ''}" type="button" data-compare="${esc(row.id)}">${compared ? '✓ 比較候補に追加済み' : '＋ 比較候補に追加'}</button></div></div></article>`;
  }

  return `<article class="university-card tokyo-card finished-university-card finished-card-mounted theme-${theme}${isFav ? ' is-favorite' : ''}" data-type="${esc(row.establishment_type)}" data-id="${esc(row.id)}" data-detail-url="${esc(detailUrl(row))}" data-card-ready="true" tabindex="0" role="link" aria-label="${esc(row.name)}の詳細を見る">${finishedVisual(row, theme, favBtn)}<div class="card-body"><div class="finished-card-top"><span class="status-pill tag active">${esc(TYPE_LABEL[row.establishment_type] || '')} · 募集継続</span><span class="place-pill">大阪府 ${esc(municipality(row))}</span></div><h3>${esc(row.name)}</h3>${oldNameHtml}${campusBadgeHtml(row)}${reasonHtml}<p class="finished-summary">${esc(summary)}</p>${fieldHtml}${academicHtml}${expandHtml}<div class="finished-facts has-tuition"><div><small>学生数</small>${studentCardHtml(row)}</div><div><small>教育組織</small><strong>${esc(organizationText)}</strong><span class="card-fact-sub">最終確認 ${esc(vDate)}</span></div>${gradCardHtml(row, g)}</div><div class="finished-card-footer"><a class="btn card-detail-open" href="${esc(detailUrl(row))}">大学の詳細を見る →</a>${cardActionLinks(row)}<button class="compare-toggle ${compared ? 'active' : ''}" type="button" data-compare="${esc(row.id)}">${compared ? '✓ 比較候補に追加済み' : '＋ 比較候補に追加'}</button>${memoHtml}</div></div></article>`;
}

function renderActiveFilters() {
  const listEl = document.querySelector('#active-filters-list');
  const clearAllBtn = document.querySelector('#clear-filters');
  const advBadge = document.querySelector('#advanced-active-count');
  const items = activeFilterItems();
  if (clearQueryBtn) clearQueryBtn.hidden = !state.q;
  if (clearAllBtn) clearAllBtn.disabled = items.length === 0;
  const advCount = [state.dept.trim(), state.grad !== 'all', state.scale !== 'all', state.withCampus && state.pref !== 'all'].filter(Boolean).length;
  if (advBadge) {
    advBadge.hidden = advCount === 0;
    advBadge.textContent = `${advCount}件選択中`;
  }
  if (!listEl) return;
  if (!items.length) {
    listEl.innerHTML = `<span class="no-active-filters">選択中の条件：なし（全${state.rows.length || 23}校を表示中）</span>`;
    return;
  }
  listEl.innerHTML = `<span class="active-filters-title">選択中の条件：</span>${items.map(it => `<button type="button" class="active-filter-chip" data-clear-filter="${esc(it.key)}" aria-label="条件「${esc(it.label)}」を解除">${esc(it.label)} <span aria-hidden="true">×</span></button>`).join('')}`;
}

function emptyStateHtml() {
  const items = activeFilterItems();
  const relaxBtns = items.map(it => {
    const ov = {};
    if (it.key === 'q') ov.q = '';
    else if (it.key === 'pref') { ov.pref = 'all'; ov.withCampus = false; }
    else if (it.key === 'type') ov.type = 'all';
    else if (it.key === 'field') ov.field = 'all';
    else if (it.key === 'dept') ov.dept = '';
    else if (it.key === 'grad') ov.grad = 'all';
    else if (it.key === 'scale') ov.scale = 'all';
    else if (it.key === 'withCampus') ov.withCampus = false;
    const n = state.rows.filter(r => matchesAll(r, ov)).length;
    return `<button type="button" class="btn empty-relax-btn" data-clear-filter="${esc(it.key)}">「${esc(it.label)}」を外す（${n}校）</button>`;
  }).join('');
  return `<div class="empty empty-guide" role="region" aria-label="検索結果0件の案内"><strong>条件に一致する大学が見つかりませんでした（0校 / 全${state.rows.length || 23}校）</strong><p>現在選択している条件の一部を外すか、すべての条件を解除して再度お探しください。</p><div class="empty-actions">${relaxBtns}<button type="button" class="btn primary empty-reset-btn" data-clear-filter="all">すべての条件を解除する（全${state.rows.length || 23}校を表示）</button></div></div>`;
}

function renderPagination(totalMatching, shownCount) {
  const bar = document.querySelector('#pagination-bar');
  if (!bar) return;
  if (!totalMatching || totalMatching <= PAGE_SIZE) {
    bar.hidden = true;
    bar.innerHTML = '';
    return;
  }
  bar.hidden = false;
  const remaining = Math.max(0, totalMatching - shownCount);
  const nextBatch = Math.min(PAGE_SIZE, remaining);
  const pct = Math.min(100, Math.round((shownCount / totalMatching) * 100));
  const moreBtn = remaining > 0 ? `<button type="button" id="load-more-btn" class="btn primary pagination-more-btn">さらに表示（次の${nextBatch}校 ／ 残り${remaining}校）</button>` : '';
  const allBtn = remaining > PAGE_SIZE ? `<button type="button" id="show-all-btn" class="btn pagination-all-btn">該当${totalMatching}校をすべて表示</button>` : '';
  const collapseBtn = shownCount > PAGE_SIZE ? `<button type="button" id="collapse-list-btn" class="btn pagination-collapse-btn">最初の${PAGE_SIZE}校表示に戻す</button>` : '';
  bar.innerHTML = `<div class="pagination-status"><span>該当 <strong>${totalMatching}</strong>校のうち <strong>1〜${shownCount}</strong>校を表示中</span><div class="pagination-track" aria-hidden="true"><i style="width:${pct}%"></i></div></div><div class="pagination-actions">${moreBtn}${allBtn}${collapseBtn}</div>`;
}

function syncViewModeUI() {
  grid?.classList.toggle('is-compact-view', state.view === 'compact');
  document.querySelectorAll('#view-mode-switch [data-view-mode]').forEach(b => {
    const on = b.dataset.viewMode === state.view;
    b.classList.toggle('active', on);
    b.setAttribute('aria-pressed', String(on));
  });
}

function syncCampusToggle() {
  const box = document.querySelector('#campus-toggle-input');
  const txt = document.querySelector('#campus-filter-slot .campus-toggle-text');
  const cnt = document.querySelector('#campus-filter-slot .campus-toggle-count');
  if (!box) return;
  const extra = state.pref === 'all' ? 0 : state.rows.filter(r => !matchesAreaBucket(municipality(r), state.pref) && campusCities(r).some(c => matchesAreaBucket(c, state.pref))).length;
  box.disabled = state.pref === 'all';
  box.checked = state.withCampus && state.pref !== 'all';
  if (txt) {
    txt.textContent = state.pref === 'all'
      ? 'エリアを選ぶと、他市本部でその市にキャンパスがある大学も含めて検索できます'
      : `${state.pref}にキャンパスがある大学も含める`;
  }
  if (cnt) {
    cnt.textContent = state.pref !== 'all' && extra ? `（他市本部の大学 ＋${extra}校）` : '';
  }
}

function syncHeaderFav() {
  const b = document.querySelector('.header-fav');
  if (!b) return;
  const compact = matchMedia('(max-width:620px)').matches;
  const active = document.body.classList.contains('show-favorites-only');
  b.innerHTML = compact ? `♥ <span class="fav-count">${favorites.size}</span>` : `${active ? '♥' : '♡'} お気に入り <span class="fav-count">${favorites.size}</span>`;
  b.setAttribute('aria-label', `お気に入り大学 ${favorites.size}校`);
  b.setAttribute('aria-pressed', String(active));
  b.title = `お気に入り大学 ${favorites.size}校`;
}

function syncAreaRows() {
  document.querySelectorAll('#ref-area-list [data-summary-type]').forEach(btn => {
    const on = state.type === btn.dataset.summaryType;
    btn.classList.toggle('is-active', on);
    btn.setAttribute('aria-pressed', String(on));
  });
}

function ensureMobileDock() {
  let dock = document.querySelector('#mobile-bottom-dock');
  if (!dock) {
    dock = document.createElement('nav');
    dock.id = 'mobile-bottom-dock';
    dock.className = 'mobile-bottom-dock';
    dock.setAttribute('aria-label', 'スマートフォン用クイック操作バー');
    dock.innerHTML = `<button type="button" class="mobile-dock-btn" id="mobile-dock-filter">${SVG_FILTER}<span>絞り込み</span><b id="mobile-dock-filter-count" hidden>0</b></button><button type="button" class="mobile-dock-btn" id="mobile-dock-sort">${SVG_SORT}<span>並び替え</span></button><button type="button" class="mobile-dock-btn is-compare" id="mobile-dock-compare">${SVG_COMPARE}<span>比較</span><b id="mobile-dock-compare-count">0/4</b></button>`;
    document.body.appendChild(dock);
    dock.querySelector('#mobile-dock-filter').addEventListener('click', () => {
      document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setTimeout(() => document.querySelector('#tokyo-search-input')?.focus({ preventScroll: true }), 300);
    });
    dock.querySelector('#mobile-dock-sort').addEventListener('click', () => {
      if (sortSelect) {
        sortSelect.scrollIntoView({ behavior: 'smooth', block: 'center' });
        setTimeout(() => sortSelect.focus({ preventScroll: true }), 300);
      }
    });
    dock.querySelector('#mobile-dock-compare').addEventListener('click', e => {
      if (state.compare.size >= 2) {
        window.__lastModalTrigger = e.currentTarget;
        openCompare();
      } else {
        document.querySelector('#compare')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  }
  const fCount = activeFilterItems().length;
  const fb = dock.querySelector('#mobile-dock-filter-count');
  if (fb) {
    fb.hidden = fCount === 0;
    fb.textContent = String(fCount);
  }
  const cb = dock.querySelector('#mobile-dock-compare-count');
  if (cb) cb.textContent = `${state.compare.size}/4`;
  dock.querySelector('#mobile-dock-compare')?.classList.toggle('is-ready', state.compare.size >= 2);
}

function render() {
  const favOnly = document.body.classList.contains('show-favorites-only');
  let allRows = sortRows(state.rows.filter(r => matchesAll(r)));
  if (favOnly) allRows = allRows.filter(r => favorites.has(r.id));
  const shownRows = favOnly ? allRows : allRows.slice(0, state.limit);
  if (countEl) {
    countEl.textContent = allRows.length > shownRows.length
      ? `該当 ${allRows.length}校（${shownRows.length}校を表示中） / 全${state.rows.length}校`
      : `該当 ${allRows.length}校 / 全${state.rows.length}校`;
  }
  syncViewModeUI();
  syncCampusToggle();
  syncAreaRows();
  renderActiveFilters();
  if (grid) {
    grid.innerHTML = shownRows.length ? shownRows.map(renderCard).join('') : emptyStateHtml();
    grid.setAttribute('aria-busy', 'false');
  }
  renderPagination(allRows.length, shownRows.length);
  ensureMobileDock();
  syncUrl();
}

function activate(container, key, value) {
  container?.querySelectorAll('.filter-chip').forEach(b => {
    const on = b.dataset[key] === value;
    b.classList.toggle('active', on);
    b.setAttribute('aria-pressed', String(on));
  });
}

function clearSingleFilter(key) {
  if (key === 'all') {
    reset();
    return;
  }
  state.limit = PAGE_SIZE;
  if (key === 'q') {
    state.q = '';
    if (input) input.value = '';
  } else if (key === 'pref') {
    state.pref = 'all';
    state.withCampus = false;
    activate(document.querySelector('#pref-filters'), 'pref', 'all');
  } else if (key === 'type') {
    state.type = 'all';
    activate(document.querySelector('#type-filters'), 'type', 'all');
  } else if (key === 'field') {
    state.field = 'all';
    activate(document.querySelector('#field-filters'), 'fieldChip', 'all');
  } else if (key === 'dept') {
    state.dept = '';
    if (deptInput) deptInput.value = '';
  } else if (key === 'grad') {
    state.grad = 'all';
    activate(document.querySelector('#grad-filters'), 'grad', 'all');
  } else if (key === 'scale') {
    state.scale = 'all';
    if (scaleSelect) scaleSelect.value = 'all';
  } else if (key === 'withCampus') {
    state.withCampus = false;
  }
  render();
}

function reset() {
  state.q = '';
  state.field = 'all';
  state.dept = '';
  state.grad = 'all';
  state.scale = 'all';
  state.withCampus = false;
  state.limit = PAGE_SIZE;
  state.pref = 'all';
  state.type = 'all';
  state.sort = 'default';
  if (input) input.value = '';
  if (deptInput) deptInput.value = '';
  if (scaleSelect) scaleSelect.value = 'all';
  if (sortSelect) sortSelect.value = 'default';
  activate(document.querySelector('#pref-filters'), 'pref', 'all');
  activate(document.querySelector('#type-filters'), 'type', 'all');
  activate(document.querySelector('#field-filters'), 'fieldChip', 'all');
  activate(document.querySelector('#grad-filters'), 'grad', 'all');
  render();
}

function applyGuidedSearch(cfg = {}) {
  state.limit = PAGE_SIZE;
  state.q = '';
  if (input) input.value = '';
  state.dept = '';
  if (deptInput) deptInput.value = '';
  state.field = cfg.field || 'all';
  activate(document.querySelector('#field-filters'), 'fieldChip', state.field);
  state.pref = cfg.pref || 'all';
  activate(document.querySelector('#pref-filters'), 'pref', state.pref);
  state.withCampus = Boolean(cfg.withCampus && state.pref !== 'all');
  state.type = cfg.type || 'all';
  activate(document.querySelector('#type-filters'), 'type', state.type);
  state.grad = cfg.grad || 'all';
  activate(document.querySelector('#grad-filters'), 'grad', state.grad);
  state.scale = cfg.scale || 'all';
  if (scaleSelect) scaleSelect.value = state.scale;
  render();
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function selectedRows() {
  return [...state.compare].map(id => state.rows.find(r => r.id === id)).filter(Boolean);
}

const cmpBadge = (st, txt) => {
  const cls = {
    verified: 'dq-verified',
    uninvestigated: 'dq-uninvestigated',
    not_published: 'dq-not-published',
    not_applicable: 'dq-not-applicable'
  }[st] || 'dq-uninvestigated';
  return `<span class="dq-badge ${cls}">${esc(txt)}</span>`;
};

function updateCompare() {
  const rows = selectedRows();
  const slots = document.querySelector('#compare-items');
  const label = document.querySelector('#compare-count');
  const open = document.querySelector('#open-compare');
  if (label) label.textContent = String(rows.length);
  if (open) open.disabled = rows.length < 2;
  const html = rows.map(r => `<div class="compare-slot-v2 is-filled"><strong>${esc(r.name)}</strong><small>${esc(TYPE_LABEL[r.establishment_type] || '')} · 大阪府 ${esc(municipality(r))}</small><button type="button" data-remove-compare="${esc(r.id)}" aria-label="${esc(r.name)}を比較候補から外す">外す</button></div>`);
  while (html.length < 4) html.push('<div class="compare-slot-v2">＋ 大学を追加（最大4校）</div>');
  if (slots) slots.innerHTML = html.join('');
  ensureMobileDock();
  syncUrl();
}

function toggleCompare(id) {
  if (state.compare.has(id)) state.compare.delete(id);
  else if (state.compare.size < 4) state.compare.add(id);
  else return;
  updateCompare();
  render();
  if (document.querySelector('#compare-dialog')?.open) {
    if (state.compare.size < 2) document.querySelector('#compare-dialog').close();
    else openCompare();
  }
}

function buildCompareRecord(r) {
  const id = r.id;
  const f = state.faculties.get(id) || [];
  const d = state.departments.get(id) || [];
  const g = state.graduateSchools.get(id) || [];
  const fields = r.academic_field_tags || [];
  const fieldsNorm = fields.join('、') || 'uninvestigated';
  const fieldsHtml = fields.length
    ? `<div class="cmp-tags">${fields.map(x => `<span>${esc(x)}</span>`).join('')}</div>`
    : `${cmpBadge('uninvestigated', '未確認')}`;

  const facNames = f.map(x => x.name).filter(Boolean);
  const gradNames = g.map(x => x.name).filter(Boolean);
  const acadNorm = `fac:${facNames.join(',')}:dept:${d.length}:grad:${r.gradState}:${gradNames.length}`;
  const gradSummary = g.length
    ? ` ／ 研究科 ${g.length}`
    : (r.gradState === 'not_established' ? ' ／ 大学院の設置なし' : ' ／ 大学院設置状況は未確認');
  const acadHtml = `<div><strong>学部 ${facNames.length} ／ 学科等 ${d.length}</strong>${gradSummary}</div><div class="cmp-sub">${esc(facNames.slice(0, 6).join('、'))}${facNames.length > 6 ? `、ほか${facNames.length - 6}` : ''}</div>`;

  const campList = state.campusIdx.get(id)?.campuses || [];
  const campNorm = campList.length ? campList.map(c => `${c.name}:${c.municipality}`).join('|') : `大阪府:${municipality(r)}`;
  const campHtml = campList.length
    ? `<div>${cmpBadge('verified', `${campList.length}拠点確認済み`)}</div><ul class="cmp-list">${campList.slice(0, 4).map(c => `<li><strong>${esc(c.name || 'キャンパス')}</strong><span>（${esc(c.prefecture || '')} ${esc(c.municipality || '')}）</span></li>`).join('')}${campList.length > 4 ? `<li>ほか${campList.length - 4}拠点</li>` : ''}</ul>`
    : `<div>${cmpBadge('verified', '本部確認済み')} 大阪府 ${esc(municipality(r))}</div>`;

  const admUrl = r.admissions_url || '';
  const admNorm = `adm:${!!admUrl}`;
  const admHtml = `<div>${cmpBadge(admUrl ? 'verified' : 'uninvestigated', admUrl ? '入試導線：確認済み' : '入試導線：未確認')}</div><div class="cmp-links">${admUrl ? `<a class="cmp-link primary" href="${esc(admUrl)}" target="_blank" rel="noopener">公式入試情報 ↗</a>` : ''}</div><div class="cmp-sub" style="margin-top:4px">${cmpBadge('uninvestigated', '個別日程・学費：一次資料から順次整備中')}</div>`;

  const stCount = studentTotal(r);
  const stCountNorm = stCount ? String(stCount) : 'uninvestigated';
  const stCountHtml = stCount
    ? `<div>${cmpBadge('verified', '確認済み')} <strong>${stCount.toLocaleString('ja-JP')}人</strong></div><div class="cmp-sub">${esc(r.student_counts?.as_of || '2026-05-01')}基準</div>`
    : `${cmpBadge('uninvestigated', '未確認')}`;

  const vDate = rowVerifiedDate(r);
  const favMemo = window.getFavoriteNote(id);

  return {
    id,
    name: r.name,
    type: { norm: r.establishment_type, html: `<strong>${esc(TYPE_LABEL[r.establishment_type] || '')}</strong> ／ 募集継続` },
    fields: { norm: fieldsNorm, html: fieldsHtml },
    academic: { norm: acadNorm, html: acadHtml },
    campus: { norm: campNorm, html: campHtml },
    admissions: { norm: admNorm, html: admHtml },
    students: { norm: stCountNorm, html: stCountHtml },
    verified: { norm: vDate, html: `<div><strong>最終確認：${esc(vDate)}</strong></div><div class="cmp-links"><a class="cmp-link" href="detail.html?id=${encodeURIComponent(id)}">詳細・一次資料出典を見る →</a>${r.official_url ? `<a class="cmp-link" href="${esc(r.official_url)}" target="_blank" rel="noopener">大学公式 ↗</a>` : ''}</div>` },
    memo: { norm: favMemo, html: `<div class="cmp-memo-box"><textarea class="cmp-memo-input" rows="2" maxlength="120" data-fav-note-input="${esc(id)}" placeholder="志望理由・気になる点などの個人メモ（自動保存）">${esc(favMemo)}</textarea></div>` }
  };
}

function compareTable() {
  const rows = selectedRows();
  const data = rows.map(buildCompareRecord);
  const spec = [
    ['設置区分・募集状態', 'type'],
    ['学びの分野', 'fields'],
    ['学部・学科・大学院', 'academic'],
    ['キャンパス所在地', 'campus'],
    ['入試導線', 'admissions'],
    ['在籍学生数', 'students'],
    ['最終確認日・詳細導線', 'verified'],
    ['自分の比較メモ（端末保存）', 'memo']
  ];
  let shownCount = 0;
  const bodyRows = spec.map(([label, key]) => {
    const norms = data.map(d => d[key].norm);
    const isDiff = new Set(norms).size > 1;
    if (state.compareDiffOnly && !isDiff && key !== 'verified' && key !== 'memo') return '';
    shownCount++;
    return `<tr class="${isDiff ? 'is-diff-row' : 'is-same-row'}"><th><span>${esc(label)}</span>${isDiff ? '<em class="cmp-diff-tag">違いあり</em>' : '<em class="cmp-same-tag">共通</em>'}</th>${data.map(d => `<td>${d[key].html}</td>`).join('')}</tr>`;
  }).filter(Boolean).join('');

  const shareUrl = `${location.origin}${location.pathname}?compare=${encodeURIComponent(rows.map(r => r.id).join(','))}${state.compareDiffOnly ? '&diff=1' : ''}`;
  const toolbar = `<div class="compare-toolbar"><label class="compare-diff-toggle"><input type="checkbox" id="compare-diff-checkbox" ${state.compareDiffOnly ? 'checked' : ''}><span>異なる項目だけ表示</span></label><div class="compare-toolbar-actions"><button type="button" class="btn" id="copy-compare-url-btn" data-share-url="${esc(shareUrl)}">共有URLをコピー</button><button type="button" class="btn" id="print-compare-btn">印刷・PDF保存</button></div></div><p class="compare-status-note">※ 空欄を推測で埋めず、「確認済み」「未確認」「設置なし」の状態を明示しています。独自の点数付けや大学ランキングは行いません。</p>`;
  return `${toolbar}<div class="compare-table-scroll"><table class="compare-table"><thead><tr><th>比較項目（${shownCount}項目）</th>${rows.map(r => `<th><div class="cmp-th-head"><strong>${esc(r.name)}</strong><button type="button" class="cmp-th-remove" data-remove-compare="${esc(r.id)}">外す ×</button></div></th>`).join('')}</tr></thead><tbody>${bodyRows}</tbody></table></div>`;
}

function openCompare() {
  if (state.compare.size < 2) return;
  const dlg = document.querySelector('#compare-dialog');
  const wrap = document.querySelector('#compare-table-wrap');
  if (!dlg || !wrap) return;
  if (!dlg.open) dlg.showModal();
  wrap.innerHTML = compareTable();
  syncUrl();
}

function updateSummaryAndDiscovery() {
  const rows = state.rows;
  const total = rows.length;
  const manifest = state.manifest || {};
  const cnt = t => rows.filter(r => r.establishment_type === t).length;

  const cov = document.querySelector('#coverage');
  if (cov && Number.isInteger(manifest.private_pending_count)) {
    cov.textContent = `ⓘ 公開済み ${manifest.universities}校／登録候補${manifest.population_candidate_count}校（国公立3校、私立${cnt('private')}校。私立${manifest.private_pending_count}校は調査中）`;
  }

  document.querySelectorAll('.discovery-card[data-field]').forEach(btn => {
    const s = btn.querySelector('strong');
    if (!s) return;
    const n = rows.filter(r => matchesField(r, btn.dataset.field)).length;
    s.dataset.count = `${n} 大学`;
  });

  const set = (sel, v) => { const el = document.querySelector(sel); if (el) el.textContent = v; };
  set('#ref-area-total-num', String(total));
  set('#quality-official', `${rows.filter(r => r.official_url).length}/${total}`);
  set('#quality-location', `${rows.filter(r => municipality(r) !== '所在地確認中').length}/${total}`);
  set('#quality-address', `本部所在地を確認 ${rows.filter(r => r.headquarters?.address).length}/${total}校。`);
  set('#quality-admissions', `${rows.filter(r => r.admissions_url).length}/${total}`);
  set('#quality-complete', `${total}/${manifest.population_candidate_count || 56}`);
}

function setupGuidedDiscovery() {
  const sec = document.querySelector('#guided-discovery');
  if (!sec) return;
  const guided = { field: 'all', pref: 'all', withCampus: false, type: 'all', grad: 'all', scale: 'all' };
  const toggleBtn = sec.querySelector('#guided-toggle-btn');
  const body = sec.querySelector('#guided-body');
  const fSel = sec.querySelector('#guided-field');
  const pSel = sec.querySelector('#guided-pref');
  const cBox = sec.querySelector('#guided-campus');
  const tSel = sec.querySelector('#guided-type');
  const gSel = sec.querySelector('#guided-grad');
  const sSel = sec.querySelector('#guided-scale');

  function buildReasons(row) {
    const reasons = [];
    if (guided.field !== 'all') {
      const cat = FIELD_CATEGORIES.find(c => c.id === guided.field);
      const tags = (row.academic_field_tags || []).filter(t => cat?.re?.test(t)).slice(0, 2);
      reasons.push(`学びたい分野：${tags.length ? tags.join('・') : (cat?.label || guided.field)}`);
    }
    if (guided.pref !== 'all') {
      if (matchesAreaBucket(municipality(row), guided.pref)) reasons.push(`本部所在地：${municipality(row)}`);
      else if (guided.withCampus) {
        const cs = (state.campusIdx.get(row.id)?.campuses || []).filter(c => matchesAreaBucket(c.municipality, guided.pref)).map(c => c.name || c.municipality).slice(0, 2);
        reasons.push(`キャンパス：${cs.join('・')}`);
      }
    }
    if (guided.type !== 'all') reasons.push(`設置区分：${TYPE_LABEL[row.establishment_type] || ''}`);
    if (guided.grad !== 'all') reasons.push(`大学院：${GRAD_LABELS[guided.grad] || ''}`);
    if (guided.scale !== 'all') reasons.push(`大学規模：在籍者数 ${formatStudents(row)}（${SCALE_LABELS[guided.scale] || ''}）`);
    return reasons;
  }

  function updatePreview() {
    if (!state.rows.length) return;
    const ov = { q: '', dept: '', field: guided.field, pref: guided.pref, withCampus: guided.withCampus, type: guided.type, grad: guided.grad, scale: guided.scale };
    const matches = state.rows.filter(r => matchesAll(r, ov));
    const countNode = sec.querySelector('#guided-match-count');
    const applyBtn = sec.querySelector('#guided-apply-btn');
    const listEl = sec.querySelector('#guided-preview-list');
    const hasAny = guided.field !== 'all' || guided.pref !== 'all' || guided.type !== 'all' || guided.grad !== 'all' || guided.scale !== 'all';

    if (countNode) countNode.textContent = hasAny ? `選んだ条件に一致する大学：${matches.length}校 / 全${state.rows.length}校` : `全${state.rows.length}校が対象です（気になる質問を1つ以上選んでください）`;
    if (applyBtn) {
      applyBtn.textContent = `この条件で一覧を見る（${matches.length}校）`;
      applyBtn.disabled = matches.length === 0;
    }
    if (!listEl) return;
    if (!hasAny) {
      listEl.innerHTML = '<p class="guided-empty-hint">例えば「Q1：医療・看護・薬・保健」＋「Q2：大阪市」などを選ぶと、該当する大学と一致理由がここに表示されます。</p>';
      return;
    }
    if (!matches.length) {
      listEl.innerHTML = '<p class="guided-empty-hint">すべての条件を同時に満たす大学は0校でした。条件を1つ緩めてお試しください。</p>';
      return;
    }
    listEl.innerHTML = matches.slice(0, 4).map(r => `<article class="guided-preview-card"><div class="guided-preview-top"><span class="guided-preview-type">${esc(TYPE_LABEL[r.establishment_type] || '')}</span><span class="guided-preview-place">大阪府 ${esc(municipality(r))}</span></div><h3><a href="${esc(detailUrl(r))}">${esc(r.name)}</a></h3><div class="guided-preview-reasons"><strong>一致した理由：</strong><span>${buildReasons(r).map(x => esc(x)).join(' ／ ')}</span></div></article>`).join('') + (matches.length > 4 ? `<p class="guided-more-note">ほか ${matches.length - 4}校が一致しています。「この条件で一覧を見る」から全件確認できます。</p>` : '');
  }

  toggleBtn?.addEventListener('click', () => {
    const opening = body.hidden;
    body.hidden = !opening;
    toggleBtn.setAttribute('aria-expanded', String(opening));
    toggleBtn.textContent = opening ? '案内フォームを閉じる' : '案内フォームを開く';
    if (opening) updatePreview();
  });

  const sync = () => {
    guided.field = fSel.value;
    guided.pref = pSel.value;
    cBox.disabled = guided.pref === 'all';
    if (guided.pref === 'all') cBox.checked = false;
    guided.withCampus = cBox.checked;
    guided.type = tSel.value;
    guided.grad = gSel.value;
    guided.scale = sSel.value;
    updatePreview();
  };
  [fSel, pSel, cBox, tSel, gSel, sSel].forEach(el => el?.addEventListener('change', sync));

  sec.querySelector('#guided-reset-btn')?.addEventListener('click', () => {
    fSel.value = 'all'; pSel.value = 'all'; cBox.checked = false; cBox.disabled = true; tSel.value = 'all'; gSel.value = 'all'; sSel.value = 'all';
    sync();
  });
  sec.querySelector('#guided-apply-btn')?.addEventListener('click', () => applyGuidedSearch({ ...guided }));
}

function setupTopButton() {
  let b = document.querySelector('button.scroll-top-button');
  if (!b) {
    b = document.createElement('button');
    b.type = 'button';
    b.className = 'scroll-top-button';
    b.setAttribute('aria-label', 'ページ上部へ戻る');
    b.title = 'ページ上部へ戻る';
    b.innerHTML = '<span aria-hidden="true">↑</span><small>上へ</small>';
    Object.assign(b.style, {
      position: 'fixed', right: '22px', bottom: '22px', zIndex: '80',
      display: 'flex', alignItems: 'center', gap: '7px', padding: '10px 14px',
      border: '1px solid rgba(255,255,255,.7)', borderRadius: '999px',
      background: '#082844', color: '#fff', fontWeight: '900',
      boxShadow: '0 8px 24px rgba(6,27,46,.28)', cursor: 'pointer',
      opacity: '0', visibility: 'hidden', transform: 'translateY(8px)',
      transition: 'opacity .18s ease,transform .18s ease,visibility .18s ease'
    });
    if (matchMedia('(max-width:620px)').matches) {
      b.style.right = '12px';
      b.style.bottom = '74px';
      b.style.padding = '9px 11px';
      b.querySelector('small').style.display = 'none';
    }
    b.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
    document.body.appendChild(b);
  }
  const sync = () => {
    const show = window.scrollY > 520;
    b.style.opacity = show ? '1' : '0';
    b.style.visibility = show ? 'visible' : 'hidden';
    b.style.transform = show ? 'translateY(0)' : 'translateY(8px)';
    b.style.pointerEvents = show ? 'auto' : 'none';
  };
  window.addEventListener('scroll', sync, { passive: true });
  sync();
}

function setupDialogFocusReturn() {
  document.addEventListener('click', e => {
    const openCmp = e.target.closest('#open-compare');
    if (openCmp) { window.__lastModalTrigger = openCmp; return; }
    const polBtn = e.target.closest('.policy-button');
    if (polBtn) { window.__lastModalTrigger = polBtn; }
  }, true);
  for (const dlg of document.querySelectorAll('#compare-dialog, #policy-dialog')) {
    dlg.addEventListener('close', () => {
      const t = window.__lastModalTrigger;
      if (t && typeof t.focus === 'function' && t.isConnected) requestAnimationFrame(() => t.focus());
    });
  }
}

let scrollRestored = false;
function restoreScrollIfReturning() {
  if (scrollRestored || !savedSession) return;
  const navType = performance.getEntriesByType?.('navigation')?.[0]?.type;
  if (!savedSession.returning && navType !== 'back_forward') return;
  scrollRestored = true;
  const targetY = Number(savedSession.scrollY) || 0;
  const targetId = savedSession.cardId;
  try {
    savedSession.returning = false;
    sessionStorage.setItem(SEARCH_STATE_KEY, JSON.stringify(savedSession));
  } catch {}
  requestAnimationFrame(() => {
    if (targetY > 0) window.scrollTo({ top: targetY, behavior: 'instant' });
    if (targetId) {
      const cardEl = grid?.querySelector(`.tokyo-card[data-id="${CSS.escape(targetId)}"]`);
      if (cardEl) {
        if (targetY <= 0) cardEl.scrollIntoView({ behavior: 'instant', block: 'center' });
        cardEl.focus({ preventScroll: true });
      }
    }
  });
}

if (input) input.value = state.q;
if (deptInput) deptInput.value = state.dept;
if (sortSelect) sortSelect.value = state.sort;
if (scaleSelect) scaleSelect.value = state.scale;
activate(document.querySelector('#pref-filters'), 'pref', state.pref);
activate(document.querySelector('#type-filters'), 'type', state.type);
activate(document.querySelector('#field-filters'), 'fieldChip', state.field);
activate(document.querySelector('#grad-filters'), 'grad', state.grad);
if (state.dept || state.grad !== 'all' || state.scale !== 'all' || state.withCampus) {
  const adv = document.querySelector('#advanced-filters');
  if (adv) adv.open = true;
}

syncHeaderFav();
setupGuidedDiscovery();
setupTopButton();
setupDialogFocusReturn();

async function readJson(file) {
  const response = await fetch(`data/${file}.json`);
  if (!response.ok) throw new Error(`${file} HTTP ${response.status}`);
  return response.json();
}

Promise.all([
  ...[
    'osaka_core_01',
    'faculties_osaka_all.generated',
    'departments_osaka_all.generated',
    'graduate_schools_osaka_all.generated',
    'osaka_campuses_01',
    'manifest'
  ].map(readJson),
  window.BanTaiUniPhotos ? window.BanTaiUniPhotos.loadRegistry('../tokyo/') : Promise.resolve(new Map())
])
  .then(([core, faculties, departments, graduateSchools, campusesData, manifest, photoMap]) => {
    state.images = photoMap || new Map();
    if (core.records.length !== manifest.universities ||
        faculties.length !== manifest.faculties ||
        departments.length !== manifest.departments ||
        graduateSchools.length !== manifest.graduate_schools) {
      throw new Error('大阪府のデータ件数が一致しません');
    }
    const typeCounts = core.records.reduce((counts, u) => {
      counts[u.establishment_type] = (counts[u.establishment_type] || 0) + 1;
      return counts;
    }, {});
    if (['national', 'public', 'private'].some(t => (typeCounts[t] || 0) !== (manifest.type_counts[t] || 0)) ||
        new Set(core.records.map(u => u.id)).size !== core.records.length) {
      throw new Error('大阪府の設置区分または大学IDが一致しません');
    }
    state.manifest = manifest;
    state.rows = normalizeRecords(core, faculties, departments, graduateSchools, campusesData);
    const validIds = new Set(state.rows.map(r => r.id));
    for (const cid of [...state.compare]) if (!validIds.has(cid)) state.compare.delete(cid);
    updateSummaryAndDiscovery();
    updateCompare();
    render();
    restoreScrollIfReturning();
    if (location.hash && /^#u\d{6}$/.test(location.hash)) {
      const target = grid?.querySelector(`.tokyo-card[data-id="${CSS.escape(location.hash.slice(1))}"]`);
      target?.scrollIntoView({ behavior: 'instant', block: 'center' });
    }
    if (params.get('compare') && state.compare.size >= 2 && !savedSession?.returning) openCompare();
  })
  .catch(err => {
    console.error('Osaka university DB load failed', err);
    if (input) input.disabled = true;
    if (deptInput) deptInput.disabled = true;
    if (sortSelect) sortSelect.disabled = true;
    if (scaleSelect) scaleSelect.disabled = true;
    document.querySelectorAll('.filter-chip, .discovery-card').forEach(el => { el.disabled = true; });
    const reloadUrl = esc(location.pathname || './');
    if (countEl) countEl.innerHTML = `大学データを読み込めません。<a href="${reloadUrl}">再読み込み</a>`;
    if (grid) {
      grid.innerHTML = `<div class="empty">大学データを読み込めません。<a href="${reloadUrl}">再読み込み</a></div>`;
      grid.setAttribute('aria-busy', 'false');
    }
  });

document.querySelector('.header-fav')?.addEventListener('click', () => {
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth' });
  document.body.classList.toggle('show-favorites-only');
  syncHeaderFav();
  render();
});

document.querySelector('#tokyo-search')?.addEventListener('submit', e => {
  e.preventDefault();
  state.q = input?.value || '';
  state.limit = PAGE_SIZE;
  render();
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

input?.addEventListener('input', () => {
  state.q = input.value;
  state.limit = PAGE_SIZE;
  render();
});

clearQueryBtn?.addEventListener('click', () => {
  state.q = '';
  state.limit = PAGE_SIZE;
  if (input) { input.value = ''; input.focus(); }
  render();
});

deptInput?.addEventListener('input', () => {
  state.dept = deptInput.value;
  state.limit = PAGE_SIZE;
  render();
});

scaleSelect?.addEventListener('change', () => {
  state.scale = scaleSelect.value;
  state.limit = PAGE_SIZE;
  render();
});

document.querySelector('#campus-toggle-input')?.addEventListener('change', e => {
  state.withCampus = e.target.checked;
  state.limit = PAGE_SIZE;
  render();
});

document.querySelectorAll('[data-query]').forEach(b => b.addEventListener('click', () => {
  state.q = b.dataset.query || '';
  state.limit = PAGE_SIZE;
  if (input) input.value = state.q;
  render();
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}));

document.querySelectorAll('.discovery-card[data-field]').forEach(b => b.addEventListener('click', () => {
  state.field = b.dataset.field || 'all';
  state.limit = PAGE_SIZE;
  activate(document.querySelector('#field-filters'), 'fieldChip', state.field);
  render();
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
}));

document.querySelector('#ref-area-list')?.addEventListener('click', e => {
  const row = e.target.closest('[data-summary-type]');
  if (!row) return;
  const t = row.dataset.summaryType;
  state.type = state.type === t ? 'all' : t;
  state.limit = PAGE_SIZE;
  activate(document.querySelector('#type-filters'), 'type', state.type);
  render();
  document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

document.querySelector('#pref-filters')?.addEventListener('click', e => {
  const b = e.target.closest('[data-pref]');
  if (!b) return;
  state.pref = b.dataset.pref;
  if (state.pref === 'all') state.withCampus = false;
  state.limit = PAGE_SIZE;
  activate(e.currentTarget, 'pref', state.pref);
  render();
});

document.querySelector('#type-filters')?.addEventListener('click', e => {
  const b = e.target.closest('[data-type]');
  if (!b) return;
  state.type = b.dataset.type;
  state.limit = PAGE_SIZE;
  activate(e.currentTarget, 'type', state.type);
  render();
});

document.querySelector('#field-filters')?.addEventListener('click', e => {
  const b = e.target.closest('[data-field-chip]');
  if (!b) return;
  state.field = b.dataset.fieldChip;
  state.limit = PAGE_SIZE;
  activate(e.currentTarget, 'fieldChip', state.field);
  render();
});

document.querySelector('#grad-filters')?.addEventListener('click', e => {
  const b = e.target.closest('[data-grad]');
  if (!b) return;
  state.grad = b.dataset.grad;
  state.limit = PAGE_SIZE;
  activate(e.currentTarget, 'grad', state.grad);
  render();
});

sortSelect?.addEventListener('change', () => {
  state.sort = sortSelect.value;
  render();
});

document.querySelector('#view-mode-switch')?.addEventListener('click', e => {
  const b = e.target.closest('[data-view-mode]');
  if (!b) return;
  state.view = b.dataset.viewMode === 'compact' ? 'compact' : 'card';
  render();
});

document.querySelector('#pagination-bar')?.addEventListener('click', e => {
  if (e.target.closest('#load-more-btn')) {
    const prevCount = grid?.querySelectorAll('.tokyo-card').length || 0;
    state.limit += PAGE_SIZE;
    render();
    const nextCard = grid?.querySelectorAll('.tokyo-card')[prevCount];
    if (nextCard) nextCard.focus({ preventScroll: true });
  } else if (e.target.closest('#show-all-btn')) {
    const prevCount = grid?.querySelectorAll('.tokyo-card').length || 0;
    state.limit = Math.max(state.rows.length, 60);
    render();
    const nextCard = grid?.querySelectorAll('.tokyo-card')[prevCount];
    if (nextCard) nextCard.focus({ preventScroll: true });
  } else if (e.target.closest('#collapse-list-btn')) {
    state.limit = PAGE_SIZE;
    render();
    document.querySelector('#search')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
});

document.querySelector('#clear-filters')?.addEventListener('click', reset);

document.querySelector('#active-filters-list')?.addEventListener('click', e => {
  const b = e.target.closest('[data-clear-filter]');
  if (b) clearSingleFilter(b.dataset.clearFilter);
});

const INTERACTIVE_SEL = 'a,button,input,select,textarea,summary,details,[role="button"]';
grid?.addEventListener('click', e => {
  const clr = e.target.closest('[data-clear-filter]');
  if (clr) { clearSingleFilter(clr.dataset.clearFilter); return; }
  const fav = e.target.closest('[data-fav-toggle]');
  if (fav) {
    e.preventDefault();
    e.stopPropagation();
    const id = fav.dataset.favToggle;
    if (favorites.has(id)) favorites.delete(id);
    else favorites.add(id);
    saveFavorites();
    syncHeaderFav();
    render();
    return;
  }
  const cmp = e.target.closest('[data-compare]');
  if (cmp) { toggleCompare(cmp.dataset.compare); return; }
  const card = e.target.closest('.tokyo-card[data-detail-url]');
  if (!card || e.target.closest(INTERACTIVE_SEL)) return;
  saveSearchSession(card.dataset.id, true);
  location.href = card.dataset.detailUrl;
});

grid?.addEventListener('keydown', e => {
  if (e.key !== 'Enter' && e.key !== ' ') return;
  const card = e.target.closest('.tokyo-card[data-detail-url]');
  if (!card || e.target.closest(INTERACTIVE_SEL)) return;
  e.preventDefault();
  saveSearchSession(card.dataset.id, true);
  location.href = card.dataset.detailUrl;
});

grid?.addEventListener('input', e => {
  const inp = e.target.closest('[data-fav-card-note]');
  if (inp) window.setFavoriteNote(inp.dataset.favCardNote, inp.value);
});

document.addEventListener('click', e => {
  const a = e.target.closest('a[href*="detail.html"]');
  if (a) {
    const m = a.getAttribute('href')?.match(/[?&]id=([^&#]+)/);
    saveSearchSession(m ? decodeURIComponent(m[1]) : '', true);
  }
}, true);

let scrollTimer = null;
window.addEventListener('scroll', () => {
  if (scrollTimer) clearTimeout(scrollTimer);
  scrollTimer = setTimeout(() => saveSearchSession(), 150);
}, { passive: true });

document.querySelector('#compare-items')?.addEventListener('click', e => {
  const b = e.target.closest('[data-remove-compare]');
  if (b) toggleCompare(b.dataset.removeCompare);
});
document.querySelector('#clear-compare')?.addEventListener('click', () => {
  state.compare.clear();
  updateCompare();
  render();
});
document.querySelector('#open-compare')?.addEventListener('click', openCompare);

document.querySelector('#compare-table-wrap')?.addEventListener('change', e => {
  if (e.target.id === 'compare-diff-checkbox') {
    state.compareDiffOnly = e.target.checked;
    document.querySelector('#compare-table-wrap').innerHTML = compareTable();
    syncUrl();
  }
});

document.querySelector('#compare-table-wrap')?.addEventListener('click', e => {
  const rm = e.target.closest('[data-remove-compare]');
  if (rm) { toggleCompare(rm.dataset.removeCompare); return; }
  const copyBtn = e.target.closest('#copy-compare-url-btn');
  if (copyBtn) {
    const url = copyBtn.dataset.shareUrl || location.href;
    navigator.clipboard?.writeText(url).catch(() => {});
    copyBtn.textContent = '✓ 共有URLをコピーしました';
    setTimeout(() => { if (copyBtn.isConnected) copyBtn.textContent = '共有URLをコピー'; }, 2200);
    return;
  }
  if (e.target.closest('#print-compare-btn')) window.print();
});

document.querySelector('#compare-table-wrap')?.addEventListener('input', e => {
  const ta = e.target.closest('[data-fav-note-input]');
  if (ta) window.setFavoriteNote(ta.dataset.favNoteInput, ta.value);
});
})();
