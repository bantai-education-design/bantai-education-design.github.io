(() => {
'use strict';

const SEARCH_STATE_KEY = 'bantai:university-db:kinki:search-state:v1';
const FAV_KEY = 'bantai:university-db:kinki:favorites:v1';
const NOTES_KEY = 'bantai:university-db:kinki:favorite-notes:v1';
const PAGE_SIZE = 24;

const PREF_ORDER = ['三重県', '滋賀県', '京都府', '大阪府', '兵庫県', '奈良県', '和歌山県'];
const PREF_CODES = {
  mie: '三重県',
  shiga: '滋賀県',
  kyoto: '京都府',
  osaka: '大阪府',
  hyogo: '兵庫県',
  nara: '奈良県',
  wakayama: '和歌山県'
};
const PREF_SLUGS = Object.fromEntries(Object.entries(PREF_CODES).map(([slug, name]) => [name, slug]));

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

const QUAL_GROUP_RULES = [
  ['医師', /医師/],
  ['歯科医師', /歯科医師/],
  ['薬剤師', /薬剤師/],
  ['獣医師', /獣医師/],
  ['看護師', /看護師/],
  ['保健師', /保健師/],
  ['助産師', /助産師/],
  ['理学療法士', /理学療法士/],
  ['作業療法士', /作業療法士/],
  ['言語聴覚士', /言語聴覚士/],
  ['診療放射線技師', /診療放射線技師/],
  ['臨床検査技師', /臨床検査技師/],
  ['臨床工学技士', /臨床工学技士/],
  ['歯科衛生士', /歯科衛生士/],
  ['管理栄養士', /管理栄養士/],
  ['栄養士', /栄養士/],
  ['保育士', /保育士/],
  ['幼稚園教諭', /幼稚園教諭/],
  ['小学校教諭', /小学校/],
  ['中学校・高等学校教諭', /中学校|高等学校教諭|中学|高校教諭/],
  ['特別支援学校教諭', /特別支援学校教諭/],
  ['養護教諭', /養護教諭/],
  ['栄養教諭', /栄養教諭/],
  ['社会福祉士', /社会福祉士/],
  ['精神保健福祉士', /精神保健福祉士/],
  ['介護福祉士', /介護福祉士/],
  ['公認心理師', /公認心理師/],
  ['図書館司書', /司書/],
  ['学芸員', /学芸員/],
  ['建築士', /建築士/],
  ['義肢装具士', /義肢装具士/],
  ['食品衛生管理者・監視員', /食品衛生管理者|食品衛生監視員/],
  ['登録日本語教員', /日本語教員/]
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
const ADM_GUIDE_LABELS = {
  web: 'Web出願URL確認済み',
  guidelines: '募集要項URL確認済み',
  opencampus: 'オープンキャンパスURL確認済み'
};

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

const rawPref = params.get('pref');
const resolvedPref = PREF_CODES[rawPref] || (Object.values(PREF_CODES).includes(rawPref) ? rawPref : 'all');

const state = {
  rows: [],
  q: params.get('q') || '',
  pref: resolvedPref,
  withCampus: params.get('campus') === '1' && resolvedPref !== 'all',
  type: ['national', 'public', 'private'].includes(params.get('type')) ? params.get('type') : 'all',
  status: ['active', 'stopped'].includes(params.get('status')) ? params.get('status') : 'all',
  sort: ['name', 'municipality', 'type', 'students-desc', 'students-asc'].includes(params.get('sort')) ? params.get('sort') : 'name',
  field: FIELD_CATEGORIES.some(c => c.id === params.get('field')) ? params.get('field') : 'all',
  qual: params.get('qual') || '',
  dept: params.get('dept') || '',
  scale: ['small', 'medium', 'large'].includes(params.get('scale')) ? params.get('scale') : 'all',
  admGuide: ['web', 'guidelines', 'opencampus'].includes(params.get('adm')) ? params.get('adm') : 'all',
  view: initialView,
  limit: initialLimit,
  faculties: new Map(),
  departments: new Map(),
  graduateSchools: new Map(),
  campusIdx: new Map(),
  qualIdx: new Map(),
  accessIdx: new Map(),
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
const formatYen = v => (hasNum(v) ? `${Number(v).toLocaleString('ja-JP')}円` : '未確認');
const prefOf = row => row.prefecture || row.headquarters?.prefecture || '';
const municipality = row => row.municipality || row.headquarters?.municipality || '所在地確認中';
const studentTotal = row => (hasNum(row.student_counts?.total) ? Number(row.student_counts.total) : 0);
const formatStudents = row => (studentTotal(row) ? `${studentTotal(row).toLocaleString('ja-JP')}人` : '—');
const mapsUrl = row => {
  const addr = String(row.headquarters?.address || `${prefOf(row)} ${municipality(row)}`).trim();
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${row.name} ${addr}`.trim())}`;
};
const detailUrl = row => `detail.html?id=${encodeURIComponent(row.id)}`;
const campusPrefs = row => state.campusIdx.get(row.id)?.prefectures || [];
const qualGroups = row => [...new Set((state.qualIdx.get(row.id) || []).flatMap(x => x.groups || []))];

const grid = document.querySelector('#tokyo-grid');
const countEl = document.querySelector('#tokyo-result-count');
const input = document.querySelector('#tokyo-search-input');
const deptInput = document.querySelector('#dept-search-input');
const clearQueryBtn = document.querySelector('#clear-query-btn');
const sortSelect = document.querySelector('#sort-select');

function extractQualGroups(name = '') {
  const matched = [];
  for (const [label, re] of QUAL_GROUP_RULES) {
    if (re.test(name)) matched.push(label);
  }
  return matched;
}

function normalizeProfiles(rawList) {
  return (Array.isArray(rawList) ? rawList : []).map(r => {
    const id = r.id || r.university_id;
    const isStopped = r.status === 'admissions_stopped' || r.status === 'recruitment_stopped' || r.admissions_status === 'stopped';
    const adm = r.admissions || {};
    const campuses = Array.isArray(r.campuses) ? r.campuses : [];
    const primaryCampus = campuses[0] || {};
    const hqAddress = r.headquarters?.address || primaryCampus.address || [r.prefecture, r.municipality].filter(Boolean).join(' ');

    const faculties = [];
    const departments = [];
    for (const f of (r.academics || [])) {
      faculties.push({ id: f.faculty_id || f.id, university_id: id, name: f.name, academic_field_tags: f.academic_field_tags || [] });
      for (const d of (f.departments || [])) {
        departments.push({ id: d.department_id || d.id, university_id: id, faculty_id: f.faculty_id || f.id, name: d.name, programs: d.programs || [] });
      }
    }
    const graduateSchools = (r.graduate_schools || []).map((g, gi) => ({
      id: g.graduate_school_id || g.id || `${id}-g${gi}`,
      university_id: id,
      name: g.name,
      programs: g.programs || [],
      academic_field_tags: g.academic_field_tags || []
    }));

    state.faculties.set(id, faculties);
    state.departments.set(id, departments);
    state.graduateSchools.set(id, graduateSchools);

    const uniqueCampPrefs = [...new Set(campuses.map(c => c.prefecture).filter(Boolean))];
    state.campusIdx.set(id, { prefectures: uniqueCampPrefs, campuses });

    const seenStations = new Set();
    const stations = [];
    for (const c of campuses) {
      for (const s of (c.nearest_stations || [])) {
        const key = `${s.station || ''}|${s.access || ''}`;
        if (!s.station || seenStations.has(key)) continue;
        seenStations.add(key);
        stations.push(s);
      }
    }
    state.accessIdx.set(id, { stations });

    const quals = (r.qualifications || []).map(q => ({
      ...q,
      groups: extractQualGroups(q.name || '')
    }));
    state.qualIdx.set(id, quals);

    return {
      ...r,
      id,
      university_id: id,
      admissions_status: isStopped ? 'stopped' : 'active',
      admissions_url: r.admissions_url || adm.admissions_url || '',
      application_guidelines_url: r.application_guidelines_url || adm.application_guidelines_url || '',
      web_application_url: r.web_application_url || adm.web_application_url || '',
      headquarters: {
        ...(r.headquarters || {}),
        address: hqAddress,
        prefecture: r.prefecture || primaryCampus.prefecture || '',
        municipality: r.municipality || primaryCampus.municipality || ''
      }
    };
  });
}

function academicNames(row) {
  const g = state.graduateSchools.get(row.id) || [];
  const d = state.departments.get(row.id) || [];
  return [
    ...(state.faculties.get(row.id) || []).map(x => x.name),
    ...d.map(x => x.name),
    ...d.flatMap(x => (x.programs || []).map(p => (typeof p === 'string' ? p : p?.name)).filter(Boolean)),
    ...g.flatMap(x => [x.name, ...(x.programs || []).map(p => (typeof p === 'string' ? p : p?.name)).filter(Boolean)])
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

function matchesAdmGuide(row, adm = state.admGuide) {
  if (!adm || adm === 'all') return true;
  if (adm === 'web') return !!row.web_application_url;
  if (adm === 'guidelines') return !!row.application_guidelines_url;
  if (adm === 'opencampus') return !!row.open_campus_url;
  return true;
}

function matchesDept(row, deptQuery = state.dept) {
  const dq = normText(deptQuery).trim();
  if (!dq) return true;
  return academicNames(row).some(n => normText(n).includes(dq));
}

function searchable(row) {
  return normText([
    row.name,
    row.name_kana,
    row.name_en,
    ...(row.previous_names || []),
    prefOf(row),
    municipality(row),
    ...(state.campusIdx.get(row.id)?.campuses || []).flatMap(c => [c.name, c.prefecture, c.municipality, c.address]),
    ...(state.qualIdx.get(row.id) || []).map(x => x.name),
    ...(state.accessIdx.get(row.id)?.stations || []).flatMap(s => [s.station, String(s.station || '').replace(/駅$/, ''), s.line]),
    row.headquarters?.address,
    row.founder,
    row.operator,
    row.philosophy,
    row.feature_summary,
    ...(row.academic_field_tags || []),
    ...academicNames(row)
  ].filter(Boolean).join(' '));
}

function matchesAll(row, ov = {}) {
  const rawQ = String(ov.q ?? state.q);
  const words = rawQ.trim().split(/\s+/).filter(Boolean).map(normText);
  const pref = ov.pref ?? state.pref;
  const withCampus = ov.withCampus ?? state.withCampus;
  const type = ov.type ?? state.type;
  const field = ov.field ?? state.field;
  const qual = ov.qual ?? state.qual;
  const dept = ov.dept ?? state.dept;
  const scale = ov.scale ?? state.scale;
  const admGuide = ov.admGuide ?? state.admGuide;
  const status = ov.status ?? state.status;

  return (
    (!qual || qualGroups(row).includes(qual)) &&
    (pref === 'all' || prefOf(row) === pref || (withCampus && campusPrefs(row).includes(pref))) &&
    (type === 'all' || row.establishment_type === type) &&
    matchesField(row, field) &&
    matchesDept(row, dept) &&
    matchesScale(row, scale) &&
    matchesAdmGuide(row, admGuide) &&
    (status === 'all' || row.admissions_status === status) &&
    (!words.length || words.every(w => searchable(row).includes(w)))
  );
}

function activeFilterItems() {
  const items = [];
  if (state.q.trim()) items.push({ key: 'q', label: `キーワード: ${state.q.trim()}` });
  if (state.pref !== 'all') items.push({ key: 'pref', label: `府県: ${state.pref}` });
  if (state.type !== 'all') items.push({ key: 'type', label: `設置区分: ${TYPE_LABEL[state.type] || state.type}` });
  if (state.field && state.field !== 'all') {
    const cat = FIELD_CATEGORIES.find(c => c.id === state.field);
    items.push({ key: 'field', label: `分野: ${cat ? cat.label : state.field}` });
  }
  if (state.qual) items.push({ key: 'qual', label: `資格: ${state.qual}` });
  if (state.dept.trim()) items.push({ key: 'dept', label: `学部・学科: ${state.dept.trim()}` });
  if (state.scale && state.scale !== 'all') items.push({ key: 'scale', label: `大学規模: ${SCALE_LABELS[state.scale] || state.scale}` });
  if (state.admGuide && state.admGuide !== 'all') items.push({ key: 'admGuide', label: `入試・イベント導線: ${ADM_GUIDE_LABELS[state.admGuide] || state.admGuide}` });
  if (state.withCampus && state.pref !== 'all') items.push({ key: 'withCampus', label: `${state.pref}のキャンパス所在地を含む` });
  if (state.status !== 'all') items.push({ key: 'status', label: `募集状態: ${state.status === 'stopped' ? '募集停止' : '募集継続'}` });
  return items;
}

function matchReasons(row) {
  const items = activeFilterItems();
  if (!items.length) return [];
  const reasons = [];
  if (state.pref !== 'all') {
    if (prefOf(row) === state.pref) reasons.push(`所在地：${state.pref} ${municipality(row)}`);
    else if (state.withCampus && campusPrefs(row).includes(state.pref)) {
      const cs = (state.campusIdx.get(row.id)?.campuses || []).filter(c => c.prefecture === state.pref).map(c => c.name || 'キャンパス').slice(0, 2);
      reasons.push(`キャンパス：${state.pref}${cs.length ? `（${cs.join('・')}）` : ''}`);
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
  if (state.qual) {
    const qs = (state.qualIdx.get(row.id) || []).filter(x => x.groups.includes(state.qual)).map(x => x.name).slice(0, 2);
    reasons.push(`資格：${qs.length ? qs.join('・') : state.qual}`);
  }
  if (state.dept.trim()) {
    const dq = normText(state.dept).trim();
    const us = [...new Set(academicNames(row).filter(n => normText(n).includes(dq)))].slice(0, 2);
    reasons.push(`学部・学科等：${us.length ? us.join('・') : state.dept.trim()}`);
  }
  if (state.scale && state.scale !== 'all') reasons.push(`規模：在籍者数 ${formatStudents(row)}（${SCALE_LABELS[state.scale]}）`);
  if (state.admGuide && state.admGuide !== 'all') reasons.push(`公式導線：${ADM_GUIDE_LABELS[state.admGuide]}`);
  if (state.status !== 'all') reasons.push(`募集状態：${row.admissions_status === 'stopped' ? '募集停止' : '募集継続'}`);

  const q = normText(state.q);
  if (q) {
    const rawQ = state.q.trim();
    const units = academicNames(row);
    const hitUnit = units.find(n => normText(n).includes(q));
    const hitTag = (row.academic_field_tags || []).find(t => normText(t).includes(q));
    const hitQual = (state.qualIdx.get(row.id) || []).find(x => normText(x.name).includes(q));
    const hitStation = (state.accessIdx.get(row.id)?.stations || []).find(s => normText(s.station).includes(q) || normText(s.line).includes(q));
    const hitCampus = (state.campusIdx.get(row.id)?.campuses || []).find(c => normText(c.name).includes(q) || normText(c.municipality).includes(q));
    if (normText(row.name).includes(q) || normText(row.name_kana).includes(q)) reasons.push(`大学名：「${row.name}」`);
    else if (hitUnit) reasons.push(`学部・学科等：「${hitUnit}」`);
    else if (hitTag) reasons.push(`分野：「${hitTag}」`);
    else if (hitQual) reasons.push(`資格：「${hitQual.name}」`);
    else if (hitStation) reasons.push(`最寄り駅：「${hitStation.station}」`);
    else if (hitCampus) reasons.push(`キャンパス：「${hitCampus.name || hitCampus.municipality}」`);
    else if (normText(`${prefOf(row)} ${municipality(row)} ${row.headquarters?.address || ''}`).includes(q)) reasons.push(`所在地：「${prefOf(row)} ${municipality(row)}」`);
    else reasons.push(`特色・基本情報に「${rawQ}」`);
  }
  return reasons;
}

function sortRows(rows) {
  const c = new Intl.Collator('ja');
  return [...rows].sort((a, b) => {
    if (state.sort === 'municipality') {
      const pi = PREF_ORDER.indexOf(prefOf(a)) - PREF_ORDER.indexOf(prefOf(b));
      return (pi !== 0 ? pi : c.compare(prefOf(a), prefOf(b))) || c.compare(municipality(a), municipality(b)) || c.compare(a.name_kana || a.name, b.name_kana || b.name);
    }
    if (state.sort === 'type') {
      return ((TYPE_ORDER[a.establishment_type] ?? 9) - (TYPE_ORDER[b.establishment_type] ?? 9)) || c.compare(a.name_kana || a.name, b.name_kana || b.name);
    }
    if (state.sort === 'students-desc') {
      return studentTotal(b) - studentTotal(a) || c.compare(a.name_kana || a.name, b.name_kana || b.name);
    }
    if (state.sort === 'students-asc') {
      const sa = studentTotal(a) || Number.MAX_SAFE_INTEGER;
      const sb = studentTotal(b) || Number.MAX_SAFE_INTEGER;
      return sa - sb || c.compare(a.name_kana || a.name, b.name_kana || b.name);
    }
    return c.compare(a.name_kana || a.name, b.name_kana || b.name);
  });
}

function syncUrl() {
  const p = new URLSearchParams();
  if (state.q) p.set('q', state.q);
  if (state.pref !== 'all') p.set('pref', PREF_SLUGS[state.pref] || state.pref);
  if (state.type !== 'all') p.set('type', state.type);
  if (state.field && state.field !== 'all') p.set('field', state.field);
  if (state.qual) p.set('qual', state.qual);
  if (state.dept) p.set('dept', state.dept);
  if (state.scale && state.scale !== 'all') p.set('scale', state.scale);
  if (state.admGuide && state.admGuide !== 'all') p.set('adm', state.admGuide);
  if (state.withCampus && state.pref !== 'all') p.set('campus', '1');
  if (state.status !== 'all') p.set('status', state.status);
  if (state.sort !== 'name') p.set('sort', state.sort);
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
  const text = [...(row.academic_field_tags || []), ...f.flatMap(x => [x.name, ...(x.academic_field_tags || [])]), ...g.flatMap(x => [x.name, ...(x.academic_field_tags || [])]), row.name || ''].join(' ');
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

function finishedPlace(row) {
  const pref = prefOf(row);
  const place = municipality(row);
  return place && place !== '所在地確認中' ? `${pref} ${place}` : pref;
}

function shortSummary(text = '') {
  const s = String(text || '').trim();
  return s.length > 72 ? `${s.slice(0, 70)}…` : s;
}

function rowVerifiedDate(row) {
  if (row.verification?.last_verified_at) return row.verification.last_verified_at;
  const dates = (row.sources || []).map(s => s.verified_at).filter(Boolean).sort();
  return dates.length ? dates[dates.length - 1] : '2026-12-01';
}

function studentCardHtml(row) {
  const n = studentTotal(row);
  if (n > 0) {
    const asOf = row.student_counts?.as_of;
    return `<strong>${n.toLocaleString('ja-JP')}人</strong>${asOf ? `<span class="card-fact-sub">${esc(asOf)}基準</span>` : ''}`;
  }
  return '<strong><span class="dq-badge dq-uninvestigated">未確認</span></strong>';
}

function tuitionCardHtml(row) {
  const list = row.tuition || [];
  const t = list[0];
  if (!t || !hasNum(t.first_year_total)) {
    if (row.admissions_status === 'stopped') return '<div><small>初年度学費</small><strong>該当なし</strong><span class="card-fact-sub">募集停止</span></div>';
    return '<div><small>初年度学費</small><strong><span class="dq-badge dq-uninvestigated">未確認</span></strong></div>';
  }
  const sub = list.length > 1 ? `${esc(t.academic_year)}年度（ほか${list.length - 1}区分）` : `${esc(t.academic_year)}年度`;
  return `<div><small>初年度学費</small><strong>${formatYen(t.first_year_total)}</strong><span class="card-fact-sub">${sub}</span></div>`;
}

function campusBadgeHtml(row) {
  if (state.pref === 'all' || prefOf(row) === state.pref) return '';
  const cs = (state.campusIdx.get(row.id)?.campuses || []).filter(c => c.prefecture === state.pref);
  if (!cs.length) return '';
  const text = cs.map(c => `${c.name || 'キャンパス'}（${c.municipality || ''}）`).join('・');
  return `<div class="campus-badge"><span>📍 ${esc(state.pref)}で学べる</span>${esc(text)}<small>本部：${esc(prefOf(row))}</small></div>`;
}

function accessLineHtml(row) {
  const stations = state.accessIdx.get(row.id)?.stations || [];
  if (!stations.length) return '';
  const show = stations.slice(0, 2);
  return `<div class="access-line"><span class="access-label">最寄り駅</span>${show.map(s => `<span class="access-station" title="${esc(s.line || '')}"><b>${esc(s.station)}</b>${s.access ? ` ${esc(s.access)}` : ''}</span>`).join('')}</div>`;
}

function qualChipsHtml(row) {
  const items = state.qualIdx.get(row.id) || [];
  if (!items.length) return '';
  const shortQual = n => String(n || '').replace(/（.*?）/g, '').replace('一種免許状', '').replace('二種免許状', '（二種）');
  const sorted = [...items].sort((a, b) => Number(b.groups.includes(state.qual)) - Number(a.groups.includes(state.qual)));
  const show = sorted.slice(0, 3);
  const rest = items.length - show.length;
  return `<div class="qual-chips"><span class="qual-chips-label">取れる資格</span>${show.map(x => `<span class="qual-chip${state.qual && x.groups.includes(state.qual) ? ' is-match' : ''}" title="${esc(x.name)}">${esc(shortQual(x.name))}</span>`).join('')}${rest > 0 ? `<span class="qual-chip more">ほか${rest}</span>` : ''}</div>`;
}

function cardDecisionLinks(row) {
  const links = [];
  if (row.application_guidelines_url) links.push(`<a class="card-sub-link" href="${esc(row.application_guidelines_url)}" target="_blank" rel="noopener">募集要項 ${SVG_EXT}</a>`);
  if (row.open_campus_url) links.push(`<a class="card-sub-link" href="${esc(row.open_campus_url)}" target="_blank" rel="noopener">オープンキャンパス ${SVG_EXT}</a>`);
  if (row.brochure_request_url) links.push(`<a class="card-sub-link" href="${esc(row.brochure_request_url)}" target="_blank" rel="noopener">資料請求 ${SVG_EXT}</a>`);
  return links.length ? `<div class="card-decision-links" aria-label="受験・進学関連の公式リンク">${links.join('')}</div>` : '';
}

function cardActionLinks(row) {
  const detail = detailUrl(row);
  const official = row.official_url || detail;
  const admissions = row.admissions_url || row.official_url || detail;
  const officialExternal = !!row.official_url;
  const admissionsExternal = !!(row.admissions_url || row.official_url);
  return `<div class="card-actions finished-card-actions"><a class="btn official-card-link" href="${esc(official)}"${officialExternal ? ' target="_blank" rel="noopener"' : ''}>${officialExternal ? `公式サイト ${SVG_EXT}` : '公式情報を確認 →'}</a><a class="btn primary admissions-card-link" href="${esc(admissions)}"${admissionsExternal ? ' target="_blank" rel="noopener"' : ''}>${row.admissions_url ? `入試情報 ${SVG_EXT}` : admissionsExternal ? `入試・公式 ${SVG_EXT}` : '入試情報を確認 →'}</a><a class="btn map-card-link" href="${esc(mapsUrl(row))}" target="_blank" rel="noopener">${SVG_MAP} 地図 ${SVG_EXT}</a></div>`;
}

function cardExpandableDetails(row, f, d, g, graduateOnly) {
  const allUnits = [...new Set((graduateOnly ? g.map(x => x.name) : [...f.map(x => x.name), ...d.map(x => x.name)]).filter(Boolean))];
  const quals = (state.qualIdx.get(row.id) || []).map(x => x.name).filter(Boolean);
  const stList = state.accessIdx.get(row.id)?.stations || [];
  const extraUnits = allUnits.slice(3);
  const extraQuals = quals.slice(3);
  const extraStations = stList.slice(2);
  if (!extraUnits.length && !extraQuals.length && !extraStations.length) return '';
  const parts = [];
  if (extraUnits.length) parts.push(`<div class="card-more-group"><strong>全学部・学科・研究科（${allUnits.length}）</strong><div class="finished-fields">${allUnits.map(u => `<span>${esc(u)}</span>`).join('')}</div></div>`);
  if (extraQuals.length) parts.push(`<div class="card-more-group"><strong>確認済み取得可能資格（${quals.length}件）</strong><div class="finished-fields">${quals.map(q => `<span>${esc(q)}</span>`).join('')}</div></div>`);
  if (extraStations.length) parts.push(`<div class="card-more-group"><strong>最寄り駅・アクセス（${stList.length}件）</strong><ul class="card-more-stations">${stList.map(s => `<li><b>${esc(s.station)}</b> ${esc(s.access || '')}</li>`).join('')}</ul></div>`);
  const summaryLabels = [];
  if (extraUnits.length) summaryLabels.push(`学部・学科ほか${extraUnits.length}件`);
  if (extraQuals.length) summaryLabels.push(`資格ほか${extraQuals.length}件`);
  if (extraStations.length) summaryLabels.push(`駅ほか${extraStations.length}件`);
  return `<details class="card-more-details"><summary>＋ ${esc(summaryLabels.join('・'))}を展開</summary><div class="card-more-body">${parts.join('')}</div></details>`;
}

function renderCard(row) {
  const stopped = row.admissions_status === 'stopped';
  const f = state.faculties.get(row.id) || [];
  const d = state.departments.get(row.id) || [];
  const g = state.graduateSchools.get(row.id) || [];
  const graduateOnly = !f.length && g.length > 0;
  const fields = (row.academic_field_tags || []).slice(0, 2);
  const compared = state.compare.has(row.id);
  const isFav = favorites.has(row.id);
  const theme = finishedTheme(row);
  const summary = shortSummary(row.feature_summary || row.philosophy || '大学の特色・学び・基本情報を詳細ページで確認できます。');
  const reasons = matchReasons(row);
  const reasonHtml = reasons.length ? `<div class="card-match-reasons" aria-label="検索条件との一致理由"><strong>一致した条件</strong><span>${reasons.map(r => esc(r)).join(' ／ ')}</span></div>` : '';
  const fieldHtml = fields.length ? `<div class="finished-fields">${fields.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '';
  const academicUnits = [...new Set((graduateOnly ? g.slice(0, 3).map(x => x.name) : [...f.slice(0, 2).map(x => x.name), ...d.slice(0, 1).map(x => x.name)]).filter(Boolean))];
  const academicHtml = academicUnits.length ? `<div class="finished-fields academic-units">${academicUnits.map(x => `<span>${esc(x)}</span>`).join('')}</div>` : '<div class="academic-summary is-pending"><strong><span class="dq-badge dq-uninvestigated">未確認</span> 教育組織情報</strong></div>';
  const expandHtml = cardExpandableDetails(row, f, d, g, graduateOnly);
  const organizationText = graduateOnly
    ? `大学院大学 / 研究科 ${g.length}`
    : (f.length ? `学部 ${f.length} / ${d.length ? `学科等 ${d.length}` : '学科等 未確認'}` : '学部・学科等 未確認');
  const vDate = rowVerifiedDate(row);
  const favBtn = `<button type="button" class="favorite-toggle${isFav ? ' active' : ''}" data-fav-toggle="${esc(row.id)}" aria-pressed="${isFav}" aria-label="${esc(row.name)}を${isFav ? 'お気に入りから外す' : 'お気に入りに追加'}" title="${esc(row.name)}を${isFav ? 'お気に入りから外す' : 'お気に入りに追加'}">${isFav ? '♥' : '♡'}</button>`;
  const memoHtml = (isFav || notes[row.id])
    ? `<div class="favorite-note-box"><label class="favorite-note-label"><span>📝 個人メモ（端末保存）</span><input type="text" class="favorite-note-input" maxlength="120" data-fav-card-note="${esc(row.id)}" value="${esc(notes[row.id] || '')}" placeholder="志望理由・気になる学部・日程などをメモ"></label></div>`
    : '';
  const studentCompact = studentTotal(row) > 0 ? `学生数 ${formatStudents(row)}${row.student_counts?.as_of ? `（${esc(row.student_counts.as_of)}）` : ''}` : '学生数 未確認';
  const tuitionCompact = (row.tuition?.[0] && hasNum(row.tuition[0].first_year_total)) ? `初年度計 ${formatYen(row.tuition[0].first_year_total)}` : '';

  if (state.view === 'compact') {
    const typeText = esc(TYPE_LABEL[row.establishment_type] || '');
    return `<article class="university-card tokyo-card finished-university-card finished-card-mounted is-compact-card theme-${theme}${isFav ? ' is-favorite' : ''}" data-type="${esc(row.establishment_type)}" data-id="${esc(row.id)}" data-detail-url="${esc(detailUrl(row))}" data-card-ready="true" tabindex="0" role="link" aria-label="${esc(row.name)}の詳細を見る"><div class="card-body compact-card-body"><div class="compact-card-main"><div class="finished-card-top compact-card-top"><span class="compact-type-pill type-${esc(row.establishment_type)}">${typeText}</span><span class="status-pill tag ${stopped ? 'stopped' : 'active'}">${stopped ? '募集停止' : '募集継続'}</span><span class="place-pill">${esc(finishedPlace(row))}</span><span class="compact-meta-fact">${studentCompact}</span>${tuitionCompact ? `<span class="compact-meta-fact">${esc(tuitionCompact)}</span>` : ''}<span class="compact-meta-fact">${esc(organizationText)}</span><span class="compact-meta-fact">最終確認 ${esc(vDate)}</span>${favBtn}</div><h3>${esc(row.name)}</h3>${campusBadgeHtml(row)}${reasonHtml}<div class="compact-tags-row">${fieldHtml}${academicHtml}</div>${expandHtml}${memoHtml}</div><div class="compact-card-side"><a class="btn card-detail-open" href="${esc(detailUrl(row))}">大学の詳細を見る →</a>${cardActionLinks(row)}<button class="compare-toggle ${compared ? 'active' : ''}" type="button" data-compare="${esc(row.id)}">${compared ? '✓ 比較候補に追加済み' : '＋ 比較候補に追加'}</button></div></div></article>`;
  }

  return `<article class="university-card tokyo-card finished-university-card finished-card-mounted theme-${theme}${isFav ? ' is-favorite' : ''}" data-type="${esc(row.establishment_type)}" data-id="${esc(row.id)}" data-detail-url="${esc(detailUrl(row))}" data-card-ready="true" tabindex="0" role="link" aria-label="${esc(row.name)}の詳細を見る">${finishedVisual(row, theme, favBtn)}<div class="card-body"><div class="finished-card-top"><span class="status-pill tag ${stopped ? 'stopped' : 'active'}">${stopped ? '募集停止' : '募集継続'}</span><span class="place-pill">${esc(finishedPlace(row))}</span></div><h3>${esc(row.name)}</h3>${campusBadgeHtml(row)}${reasonHtml}<p class="finished-summary">${esc(summary)}</p>${fieldHtml}${qualChipsHtml(row)}${accessLineHtml(row)}${academicHtml}${expandHtml}<div class="finished-facts has-tuition"><div><small>学生数</small>${studentCardHtml(row)}</div><div><small>教育組織</small><strong>${esc(organizationText)}</strong><span class="card-fact-sub">最終確認 ${esc(vDate)}</span></div>${tuitionCardHtml(row)}</div>${cardDecisionLinks(row)}<div class="finished-card-footer"><a class="btn card-detail-open" href="${esc(detailUrl(row))}">大学の詳細を見る →</a>${cardActionLinks(row)}<button class="compare-toggle ${compared ? 'active' : ''}" type="button" data-compare="${esc(row.id)}">${compared ? '✓ 比較候補に追加済み' : '＋ 比較候補に追加'}</button>${memoHtml}</div></div></article>`;
}

function renderActiveFilters() {
  const listEl = document.querySelector('#active-filters-list');
  const clearAllBtn = document.querySelector('#clear-filters');
  const advBadge = document.querySelector('#advanced-active-count');
  const items = activeFilterItems();
  if (clearQueryBtn) clearQueryBtn.hidden = !state.q;
  if (clearAllBtn) clearAllBtn.disabled = items.length === 0;
  const advCount = [state.qual, state.dept.trim(), state.scale !== 'all', state.admGuide !== 'all', state.withCampus && state.pref !== 'all', state.status !== 'all'].filter(Boolean).length;
  if (advBadge) {
    advBadge.hidden = advCount === 0;
    advBadge.textContent = `${advCount}件選択中`;
  }
  if (!listEl) return;
  if (!items.length) {
    listEl.innerHTML = `<span class="no-active-filters">選択中の条件：なし（全${state.rows.length || 123}校を表示中）</span>`;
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
    else if (it.key === 'qual') ov.qual = '';
    else if (it.key === 'dept') ov.dept = '';
    else if (it.key === 'scale') ov.scale = 'all';
    else if (it.key === 'admGuide') ov.admGuide = 'all';
    else if (it.key === 'withCampus') ov.withCampus = false;
    else if (it.key === 'status') ov.status = 'all';
    const n = state.rows.filter(r => matchesAll(r, ov)).length;
    return `<button type="button" class="btn empty-relax-btn" data-clear-filter="${esc(it.key)}">「${esc(it.label)}」を外す（${n}校）</button>`;
  }).join('');
  return `<div class="empty empty-guide" role="region" aria-label="検索結果0件の案内"><strong>条件に一致する大学が見つかりませんでした（0校 / 全${state.rows.length || 123}校）</strong><p>現在選択している条件の一部を外すか、すべての条件を解除して再度お探しください。</p><div class="empty-actions">${relaxBtns}<button type="button" class="btn primary empty-reset-btn" data-clear-filter="all">すべての条件を解除する（全${state.rows.length || 123}校を表示）</button></div></div>`;
}

function renderPagination(totalMatching, shownCount) {
  const bar = document.querySelector('#pagination-bar');
  if (!bar) return;
  if (!totalMatching) {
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
  const collapseBtn = shownCount > PAGE_SIZE && totalMatching > PAGE_SIZE ? `<button type="button" id="collapse-list-btn" class="btn pagination-collapse-btn">最初の${PAGE_SIZE}校表示に戻す</button>` : '';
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
  const extra = state.pref === 'all' ? 0 : state.rows.filter(r => prefOf(r) !== state.pref && campusPrefs(r).includes(state.pref)).length;
  box.disabled = state.pref === 'all';
  box.checked = state.withCampus && state.pref !== 'all';
  if (txt) {
    txt.textContent = state.pref === 'all'
      ? '県を選ぶと、他府県本部でその府県にキャンパスがある大学も含めて検索できます'
      : `${state.pref}にキャンパスがある大学も含める`;
  }
  if (cnt) {
    cnt.textContent = state.pref !== 'all' && extra ? `（本部が他府県の大学 ＋${extra}校）` : '';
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
  document.querySelectorAll('#ref-area-list [data-area-pref]').forEach(btn => {
    const on = state.pref === btn.dataset.areaPref;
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
  } else if (key === 'qual') {
    state.qual = '';
    const qs = document.querySelector('#qual-select');
    if (qs) qs.value = '';
  } else if (key === 'dept') {
    state.dept = '';
    if (deptInput) deptInput.value = '';
  } else if (key === 'scale') {
    state.scale = 'all';
  } else if (key === 'admGuide') {
    state.admGuide = 'all';
  } else if (key === 'withCampus') {
    state.withCampus = false;
  } else if (key === 'status') {
    state.status = 'all';
    activate(document.querySelector('#status-filters'), 'status', 'all');
  }
  render();
}

function reset() {
  state.q = '';
  state.qual = '';
  state.field = 'all';
  state.dept = '';
  state.scale = 'all';
  state.admGuide = 'all';
  state.withCampus = false;
  state.limit = PAGE_SIZE;
  state.pref = 'all';
  state.type = 'all';
  state.status = 'all';
  state.sort = 'name';
  if (input) input.value = '';
  if (deptInput) deptInput.value = '';
  const qs = document.querySelector('#qual-select');
  if (qs) qs.value = '';
  if (sortSelect) sortSelect.value = 'name';
  activate(document.querySelector('#pref-filters'), 'pref', 'all');
  activate(document.querySelector('#type-filters'), 'type', 'all');
  activate(document.querySelector('#field-filters'), 'fieldChip', 'all');
  activate(document.querySelector('#status-filters'), 'status', 'all');
  render();
}

function applyGuidedSearch(cfg = {}) {
  state.limit = PAGE_SIZE;
  state.q = '';
  if (input) input.value = '';
  state.dept = '';
  if (deptInput) deptInput.value = '';
  state.status = 'all';
  activate(document.querySelector('#status-filters'), 'status', 'all');
  state.field = cfg.field || 'all';
  activate(document.querySelector('#field-filters'), 'fieldChip', state.field);
  state.qual = cfg.qual || '';
  const qs = document.querySelector('#qual-select');
  if (qs) qs.value = state.qual;
  state.pref = cfg.pref || 'all';
  activate(document.querySelector('#pref-filters'), 'pref', state.pref);
  state.withCampus = Boolean(cfg.withCampus && state.pref !== 'all');
  state.type = cfg.type || 'all';
  activate(document.querySelector('#type-filters'), 'type', state.type);
  state.scale = cfg.scale || 'all';
  state.admGuide = cfg.admGuide || 'all';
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
    not_applicable: 'dq-not-applicable',
    updating: 'dq-updating',
    expired: 'dq-expired'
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
  const html = rows.map(r => `<div class="compare-slot-v2 is-filled"><strong>${esc(r.name)}</strong><small>${esc(TYPE_LABEL[r.establishment_type] || '')} · ${esc(prefOf(r))} ${esc(municipality(r))}</small><button type="button" data-remove-compare="${esc(r.id)}" aria-label="${esc(r.name)}を比較候補から外す">外す</button></div>`);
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
  const stopped = r.admissions_status === 'stopped';
  const f = state.faculties.get(id) || [];
  const d = state.departments.get(id) || [];
  const g = state.graduateSchools.get(id) || [];
  const graduateOnly = !f.length && g.length > 0;
  const fields = r.academic_field_tags || [];
  const fieldsNorm = fields.join('、') || 'uninvestigated';
  const fieldsHtml = fields.length
    ? `<div class="cmp-tags">${fields.map(x => `<span>${esc(x)}</span>`).join('')}</div>`
    : `${cmpBadge('uninvestigated', '未確認')}`;

  const facNames = f.map(x => x.name).filter(Boolean);
  const gradNames = g.map(x => x.name).filter(Boolean);
  const acadNorm = graduateOnly ? `grad:${gradNames.join(',')}` : `fac:${facNames.join(',')}:dept:${d.length}`;
  const acadHtml = graduateOnly
    ? `${cmpBadge('not_applicable', '学部該当なし（大学院大学）')}<div class="cmp-sub">研究科 ${gradNames.length}：${esc(gradNames.slice(0, 5).join('、'))}</div>`
    : (facNames.length
      ? `<div><strong>学部 ${facNames.length} ／ 学科等 ${d.length}</strong>${gradNames.length ? ` ／ 研究科 ${gradNames.length}` : ''}</div><div class="cmp-sub">${esc(facNames.slice(0, 6).join('、'))}${facNames.length > 6 ? `、ほか${facNames.length - 6}` : ''}</div>`
      : `${cmpBadge('uninvestigated', '未確認')}`);

  const campList = state.campusIdx.get(id)?.campuses || [];
  const campNorm = campList.length ? campList.map(c => `${c.name}:${c.municipality}`).join('|') : `${prefOf(r)}:${municipality(r)}`;
  const campHtml = campList.length
    ? `<div>${cmpBadge('verified', `${campList.length}拠点確認済み`)}</div><ul class="cmp-list">${campList.slice(0, 4).map(c => `<li><strong>${esc(c.name || '本部キャンパス')}</strong><span>（${esc(c.prefecture || '')} ${esc(c.municipality || '')}）</span></li>`).join('')}${campList.length > 4 ? `<li>ほか${campList.length - 4}拠点</li>` : ''}</ul>`
    : `<div>${cmpBadge('verified', '本部確認済み')} ${esc(prefOf(r))} ${esc(municipality(r))}</div>`;

  const stList = state.accessIdx.get(id)?.stations || [];
  const isCorr = /通信制/.test(r.history_summary || '') || /通信制/.test(r.feature_summary || '');
  const stNorm = stList.length ? stList.map(s => s.station).join(',') : (isCorr ? 'not_applicable' : 'uninvestigated');
  const stHtml = stList.length
    ? `<div>${cmpBadge('verified', '確認済み')}</div><ul class="cmp-list">${stList.slice(0, 3).map(s => `<li><strong>${esc(s.station)}</strong>${s.access ? ` <span>${esc(s.access)}</span>` : ''}</li>`).join('')}</ul>`
    : (isCorr
      ? `${cmpBadge('not_applicable', '該当なし')}<div class="cmp-sub">オンライン通信制課程</div>`
      : `${cmpBadge('uninvestigated', '未確認')}<div class="cmp-sub"><a href="${esc(mapsUrl(r))}" target="_blank" rel="noopener">地図で確認 ↗</a></div>`);

  const admUrl = r.admissions_url || '';
  const guideUrl = r.application_guidelines_url || '';
  const webUrl = r.web_application_url || '';
  const methods = r.admissions?.methods || [];
  const admNorm = stopped ? 'stopped' : `adm:${!!admUrl}:guide:${!!guideUrl}:web:${!!webUrl}:m:${methods.length}`;
  let admHtml = '';
  if (stopped) {
    admHtml = `${cmpBadge('not_applicable', '募集停止')}<div class="cmp-sub">学生募集停止を一次資料で確認済み</div>`;
  } else {
    const links = [];
    if (admUrl) links.push(`<a class="cmp-link primary" href="${esc(admUrl)}" target="_blank" rel="noopener">公式入試情報 ↗</a>`);
    if (guideUrl) links.push(`<a class="cmp-link" href="${esc(guideUrl)}" target="_blank" rel="noopener">募集要項 ↗</a>`);
    if (webUrl) links.push(`<a class="cmp-link" href="${esc(webUrl)}" target="_blank" rel="noopener">Web出願 ↗</a>`);
    const mHtml = methods.length
      ? `<div class="cmp-sub" style="margin-top:4px">${cmpBadge('verified', `${r.admissions?.admission_year || 2027}年度日程確認済み`)} ${methods.slice(0, 2).map(m => `${esc(m.name)}（${esc(m.exam_date || '要項参照')}）`).join(' ／ ')}</div>`
      : `<div class="cmp-sub" style="margin-top:4px">${cmpBadge('uninvestigated', '個別日程：未確認')}</div>`;
    admHtml = `<div>${cmpBadge(admUrl ? 'verified' : 'uninvestigated', admUrl ? '入試導線：確認済み' : '入試導線：未確認')}</div><div class="cmp-links">${links.join('')}</div>${mHtml}`;
  }

  const tList = r.tuition || [];
  const t = tList[0];
  const tNorm = stopped ? 'stopped' : (t && hasNum(t.first_year_total) ? `${t.academic_year}:${t.first_year_total}` : 'uninvestigated');
  const tHtml = stopped
    ? `${cmpBadge('not_applicable', '該当なし（募集停止）')}`
    : (t && hasNum(t.first_year_total)
      ? `<div>${cmpBadge('verified', `${esc(t.academic_year)}年度確認済み`)}</div><div><strong>初年度合計：${formatYen(t.first_year_total)}</strong></div><div class="cmp-sub">入学料 ${formatYen(t.admission_fee)} ／ 授業料 ${formatYen(t.annual_tuition)}${tList.length > 1 ? `（ほか${tList.length - 1}区分・詳細ページ参照）` : ''}</div>`
      : `${cmpBadge('uninvestigated', '未確認')}<div class="cmp-sub">公式募集要項等をご確認ください</div>`);

  const quals = state.qualIdx.get(id) || [];
  const qNorm = quals.length ? quals.map(q => q.name).sort().join(',') : (graduateOnly ? 'not_applicable' : 'uninvestigated');
  const qHtml = quals.length
    ? `<div>${cmpBadge('verified', `${quals.length}件確認済み`)}</div><div class="cmp-tags" style="margin-top:4px">${quals.slice(0, 5).map(q => `<span>${esc(q.name)}</span>`).join('')}${quals.length > 5 ? `<span>ほか${quals.length - 5}件</span>` : ''}</div>`
    : (graduateOnly
      ? `${cmpBadge('not_applicable', '該当なし')}<div class="cmp-sub">大学院大学のため学部養成課程なし</div>`
      : `${cmpBadge('uninvestigated', '未確認')}<div class="cmp-sub">各大学公式資格案内をご確認ください</div>`);

  const stCount = studentTotal(r);
  const stAsOf = r.student_counts?.as_of || '2026-05-01';
  const stCountNorm = stCount ? String(stCount) : 'uninvestigated';
  const stCountHtml = stCount
    ? `<div>${cmpBadge('verified', '確認済み')} <strong>${stCount.toLocaleString('ja-JP')}人</strong></div><div class="cmp-sub">${esc(stAsOf)}基準</div>`
    : `${cmpBadge('uninvestigated', '未確認')}`;

  const ocUrl = r.open_campus_url || '';
  const brUrl = r.brochure_request_url || '';
  const ocNorm = stopped ? 'stopped' : `oc:${!!ocUrl}:br:${!!brUrl}`;
  const ocHtml = stopped
    ? `${cmpBadge('not_applicable', '該当なし（募集停止）')}`
    : ((ocUrl || brUrl)
      ? `<div>${cmpBadge('verified', '公式導線確認済み')}</div><div class="cmp-links">${ocUrl ? `<a class="cmp-link" href="${esc(ocUrl)}" target="_blank" rel="noopener">オープンキャンパス ↗</a>` : ''}${brUrl ? `<a class="cmp-link" href="${esc(brUrl)}" target="_blank" rel="noopener">資料請求 ↗</a>` : ''}</div>`
      : `${cmpBadge('uninvestigated', '未確認')}`);

  const vDate = rowVerifiedDate(r);
  const favMemo = window.getFavoriteNote(id);

  return {
    id,
    name: r.name,
    type: { norm: r.establishment_type, html: `<strong>${esc(TYPE_LABEL[r.establishment_type] || '')}</strong> ／ ${stopped ? '募集停止' : '募集継続'}` },
    fields: { norm: fieldsNorm, html: fieldsHtml },
    academic: { norm: acadNorm, html: acadHtml },
    campus: { norm: campNorm, html: campHtml },
    access: { norm: stNorm, html: stHtml },
    admissions: { norm: admNorm, html: admHtml },
    tuition: { norm: tNorm, html: tHtml },
    qualifications: { norm: qNorm, html: qHtml },
    students: { norm: stCountNorm, html: stCountHtml },
    opencampus: { norm: ocNorm, html: ocHtml },
    verified: { norm: vDate, html: `<div><strong>最終確認：${esc(vDate)}</strong></div><div class="cmp-links"><a class="cmp-link" href="detail.html?id=${encodeURIComponent(id)}">詳細・一次資料出典を見る →</a>${r.official_url ? `<a class="cmp-link" href="${esc(r.official_url)}" target="_blank" rel="noopener">大学公式 ↗</a>` : ''}</div>` },
    memo: { norm: favMemo, html: `<div class="cmp-memo-box"><textarea class="cmp-memo-input" rows="2" maxlength="120" data-fav-note-input="${esc(id)}" placeholder="志望理由・気になる点・オープンキャンパス日程などの個人メモ（自動保存）">${esc(favMemo)}</textarea></div>` }
  };
}

function compareTable() {
  const rows = selectedRows();
  const data = rows.map(buildCompareRecord);
  const spec = [
    ['設置区分・募集状態', 'type'],
    ['学びの分野', 'fields'],
    ['学部・学科・研究科', 'academic'],
    ['キャンパス所在地', 'campus'],
    ['通学・最寄駅', 'access'],
    ['入試導線・選抜日程', 'admissions'],
    ['学費・初年度納入額', 'tuition'],
    ['取得可能資格', 'qualifications'],
    ['在籍学生数', 'students'],
    ['オープンキャンパス・資料請求', 'opencampus'],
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
  const toolbar = `<div class="compare-toolbar"><label class="compare-diff-toggle"><input type="checkbox" id="compare-diff-checkbox" ${state.compareDiffOnly ? 'checked' : ''}><span>異なる項目だけ表示</span></label><div class="compare-toolbar-actions"><button type="button" class="btn" id="copy-compare-url-btn" data-share-url="${esc(shareUrl)}">共有URLをコピー</button><button type="button" class="btn" id="print-compare-btn">印刷・PDF保存</button></div></div><p class="compare-status-note">※ 空欄を推測で埋めず、「確認済み」「未確認」「該当なし」の状態を明示しています。独自の点数付けや大学ランキングは行いません。</p>`;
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

function populateQualifications() {
  const counts = new Map();
  for (const row of state.rows) {
    for (const g of qualGroups(row)) counts.set(g, (counts.get(g) || 0) + 1);
  }
  const sorted = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], 'ja'));
  for (const selId of ['#qual-select', '#guided-qual']) {
    const sel = document.querySelector(selId);
    if (!sel) continue;
    sel.innerHTML = '<option value="">指定しない</option>' + sorted.map(([g, n]) => `<option value="${esc(g)}">${esc(g)}（${n}校）</option>`).join('');
  }
  const advSel = document.querySelector('#qual-select');
  if (advSel) advSel.value = state.qual;
}

function updateSummaryAndDiscovery() {
  const rows = state.rows;
  const total = rows.length;
  const byPref = p => rows.filter(r => prefOf(r) === p);
  const cnt = (arr, t) => arr.filter(r => r.establishment_type === t).length;

  const listEl = document.querySelector('#ref-area-list');
  if (listEl) {
    listEl.innerHTML = PREF_ORDER.map(p => {
      const sub = byPref(p);
      const pendingNote = p === '大阪府' ? '（調査中33）' : '';
      return `<button type="button" class="ref-area-row${state.pref === p ? ' is-active' : ''}" data-area-pref="${esc(p)}" aria-pressed="${state.pref === p}"><span class="ref-area-name">📍 ${esc(p)}</span><b class="ref-area-num">${sub.length}</b><small class="ref-area-breakdown">国立${cnt(sub, 'national')}・公立${cnt(sub, 'public')}・私立${cnt(sub, 'private')}${pendingNote}</small></button>`;
    }).join('');
  }
  const totEl = document.querySelector('#ref-area-total-num');
  if (totEl) totEl.textContent = String(total);

  document.querySelectorAll('.discovery-card[data-field]').forEach(btn => {
    const s = btn.querySelector('strong');
    if (!s) return;
    const n = rows.filter(r => matchesField(r, btn.dataset.field)).length;
    s.dataset.count = `${n} 大学`;
  });

  const set = (sel, v) => { const el = document.querySelector(sel); if (el) el.textContent = v; };
  set('#quality-official', `${rows.filter(r => r.official_url).length}/${total}`);
  set('#quality-location', `${rows.filter(r => prefOf(r) && municipality(r) !== '所在地確認中').length}/${total}`);
  set('#quality-address', `本部所在地を確認 ${rows.filter(r => r.headquarters?.address).length}/${total}校。`);
  set('#quality-admissions', `${rows.filter(r => r.admissions_url || r.admissions_status === 'stopped').length}/${total}`);
  set('#quality-complete', `${total}/${total}`);
}

function setupGuidedDiscovery() {
  const sec = document.querySelector('#guided-discovery');
  if (!sec) return;
  const guided = { field: 'all', qual: '', pref: 'all', withCampus: false, type: 'all', scale: 'all', admGuide: 'all' };
  const toggleBtn = sec.querySelector('#guided-toggle-btn');
  const body = sec.querySelector('#guided-body');
  const fSel = sec.querySelector('#guided-field');
  const qSel = sec.querySelector('#guided-qual');
  const pSel = sec.querySelector('#guided-pref');
  const cBox = sec.querySelector('#guided-campus');
  const tSel = sec.querySelector('#guided-type');
  const aSel = sec.querySelector('#guided-adm');
  const sSel = sec.querySelector('#guided-scale');

  function buildReasons(row) {
    const reasons = [];
    if (guided.field !== 'all') {
      const cat = FIELD_CATEGORIES.find(c => c.id === guided.field);
      const tags = (row.academic_field_tags || []).filter(t => cat?.re?.test(t)).slice(0, 2);
      reasons.push(`学びたい分野：${tags.length ? tags.join('・') : (cat?.label || guided.field)}`);
    }
    if (guided.qual) {
      const qs = (state.qualIdx.get(row.id) || []).filter(x => x.groups.includes(guided.qual)).map(x => x.name.replace(/（.*?）/g, '')).slice(0, 2);
      reasons.push(`取得可能資格：${qs.length ? qs.join('・') : guided.qual}`);
    }
    if (guided.pref !== 'all') {
      if (prefOf(row) === guided.pref) reasons.push(`地域：${prefOf(row)} ${municipality(row)}`);
      else if (guided.withCampus) {
        const cs = (state.campusIdx.get(row.id)?.campuses || []).filter(c => c.prefecture === guided.pref).map(c => c.name || 'キャンパス').slice(0, 2);
        reasons.push(`キャンパス：${guided.pref}${cs.length ? `（${cs.join('・')}）` : ''}`);
      }
    }
    if (guided.type !== 'all') reasons.push(`設置区分：${TYPE_LABEL[row.establishment_type] || ''}`);
    if (guided.admGuide !== 'all') reasons.push(`公式導線：${ADM_GUIDE_LABELS[guided.admGuide] || guided.admGuide}`);
    if (guided.scale !== 'all') reasons.push(`大学規模：在籍者数 ${formatStudents(row)}（${SCALE_LABELS[guided.scale] || ''}）`);
    return reasons;
  }

  function updatePreview() {
    if (!state.rows.length) return;
    const ov = { q: '', dept: '', status: 'all', field: guided.field, qual: guided.qual, pref: guided.pref, withCampus: guided.withCampus, type: guided.type, scale: guided.scale, admGuide: guided.admGuide };
    const matches = state.rows.filter(r => matchesAll(r, ov));
    const countNode = sec.querySelector('#guided-match-count');
    const applyBtn = sec.querySelector('#guided-apply-btn');
    const listEl = sec.querySelector('#guided-preview-list');
    const hasAny = guided.field !== 'all' || guided.qual || guided.pref !== 'all' || guided.type !== 'all' || guided.scale !== 'all' || guided.admGuide !== 'all';

    if (countNode) countNode.textContent = hasAny ? `選んだ条件に一致する大学：${matches.length}校 / 全${state.rows.length}校` : `全${state.rows.length}校が対象です（気になる質問を1つ以上選んでください）`;
    if (applyBtn) {
      applyBtn.textContent = `この条件で一覧を見る（${matches.length}校）`;
      applyBtn.disabled = matches.length === 0;
    }
    if (!listEl) return;
    if (!hasAny) {
      listEl.innerHTML = '<p class="guided-empty-hint">例えば「Q1：医療・看護・薬・保健」＋「Q3：京都府」などを選ぶと、該当する大学と一致理由がここに表示されます。</p>';
      return;
    }
    if (!matches.length) {
      listEl.innerHTML = '<p class="guided-empty-hint">すべての条件を同時に満たす大学は0校でした。大学規模や公式導線、地域の条件を1つ緩めてお試しください。</p>';
      return;
    }
    const sample = matches.slice(0, 4);
    listEl.innerHTML = sample.map(r => {
      const reasons = buildReasons(r);
      return `<article class="guided-preview-card"><div class="guided-preview-top"><span class="guided-preview-type">${esc(TYPE_LABEL[r.establishment_type] || '')}</span><span class="guided-preview-place">${esc(prefOf(r))} ${esc(municipality(r))}</span></div><h3><a href="${esc(detailUrl(r))}">${esc(r.name)}</a></h3><div class="guided-preview-reasons"><strong>一致した理由：</strong><span>${reasons.map(x => esc(x)).join(' ／ ')}</span></div></article>`;
    }).join('') + (matches.length > 4 ? `<p class="guided-more-note">ほか ${matches.length - 4}校が一致しています。「この条件で一覧を見る」から全件確認できます。</p>` : '');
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
    guided.qual = qSel.value;
    guided.pref = pSel.value;
    cBox.disabled = guided.pref === 'all';
    if (guided.pref === 'all') cBox.checked = false;
    guided.withCampus = cBox.checked;
    guided.type = tSel.value;
    guided.admGuide = aSel.value;
    guided.scale = sSel.value;
    updatePreview();
  };
  [fSel, qSel, pSel, cBox, tSel, aSel, sSel].forEach(el => el?.addEventListener('change', sync));

  sec.querySelector('#guided-reset-btn')?.addEventListener('click', () => {
    fSel.value = 'all'; qSel.value = ''; pSel.value = 'all'; cBox.checked = false; cBox.disabled = true; tSel.value = 'all'; aSel.value = 'all'; sSel.value = 'all';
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
  if (savedSession.cardId) {
    const allRows = sortRows(state.rows.filter(r => matchesAll(r)));
    const idx = allRows.findIndex(r => r.id === savedSession.cardId);
    if (idx >= state.limit) {
      state.limit = Math.ceil((idx + 1) / PAGE_SIZE) * PAGE_SIZE;
      render();
    }
  }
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

// Initial UI state binding
if (input) input.value = state.q;
if (deptInput) deptInput.value = state.dept;
if (sortSelect) sortSelect.value = state.sort;
activate(document.querySelector('#pref-filters'), 'pref', state.pref);
activate(document.querySelector('#type-filters'), 'type', state.type);
activate(document.querySelector('#field-filters'), 'fieldChip', state.field);
activate(document.querySelector('#status-filters'), 'status', state.status);
if (state.qual || state.dept || state.withCampus || state.status !== 'all') {
  const adv = document.querySelector('#advanced-filters');
  if (adv) adv.open = true;
}

syncHeaderFav();
setupGuidedDiscovery();
setupTopButton();
setupDialogFocusReturn();

function convertOsakaRecords(core, faculties, departments, grads, campusesData) {
  const campMap = campusesData?.universities || {};
  return (core?.records || []).map(r => {
    const id = r.id;
    const fList = faculties.filter(f => f.university_id === id);
    const dList = departments.filter(d => d.university_id === id);
    const gList = grads.filter(g => g.university_id === id);
    const sites = campMap[id]?.campuses || [];
    const academics = fList.map(f => ({
      faculty_id: f.id,
      name: f.name,
      academic_field_tags: f.academic_field_tags || [],
      departments: dList.filter(d => d.faculty_id === f.id).map(d => ({
        department_id: d.id,
        name: d.name,
        programs: []
      }))
    }));
    const graduate_schools = gList.map(g => ({
      graduate_school_id: g.id,
      name: g.name,
      programs: [],
      academic_field_tags: g.academic_field_tags || []
    }));
    const seen = new Set();
    const sources = [];
    for (const s of (r.sources || [])) {
      if (!s?.source_url || seen.has(s.source_url)) continue;
      seen.add(s.source_url);
      sources.push({
        source_id: `osaka-${sources.length + 1}`,
        title: s.source_name || '一次資料',
        publisher: s.source_name || '',
        url: s.source_url,
        verified_at: s.verified_at || r.verified_at || '2026-12-18'
      });
    }
    return {
      schema_version: '1.0',
      id,
      university_id: id,
      name: r.name,
      previous_names: r.previous_names || [],
      establishment_type: r.establishment_type,
      status: r.status || 'active',
      admissions_status: r.admissions_status || 'active',
      prefecture: '大阪府',
      municipality: r.municipality,
      headquarters: r.headquarters,
      official_url: r.official_url,
      admissions_url: r.admissions_url,
      student_counts: r.student_counts || null,
      student_note: r.student_note || '',
      graduate_school_status: r.graduate_school_status || (gList.length ? 'established' : 'unconfirmed'),
      academic_field_tags: r.academic_field_tags || [],
      feature_summary: r.feature_summary || '',
      academics,
      graduate_schools,
      campuses: sites,
      tuition: [],
      qualifications: [],
      sources,
      verification: {
        verification_status: r.verification_status === 'official_verified' ? 'verified' : 'partial',
        last_verified_at: r.verified_at || '2026-12-18'
      }
    };
  });
}

const readOpt = url => fetch(url).then(r => (r.ok ? r.json() : null)).catch(() => null);

// Load Kinki profiles.json (100 schools) + canonical Osaka data (23 schools)
Promise.all([
  fetch('profiles.json').then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); }),
  readOpt('../osaka/data/osaka_core_01.json'),
  readOpt('../osaka/data/faculties_osaka_all.generated.json'),
  readOpt('../osaka/data/departments_osaka_all.generated.json'),
  readOpt('../osaka/data/graduate_schools_osaka_all.generated.json'),
  readOpt('../osaka/data/osaka_campuses_01.json'),
  window.BanTaiUniPhotos ? window.BanTaiUniPhotos.loadRegistry('../tokyo/') : Promise.resolve(new Map())
])
  .then(([kinkiRaw, osCore, osFac, osDep, osGrad, osCamp, photoMap]) => {
    state.images = photoMap || new Map();
    const osakaProfiles = (osCore && osFac && osDep && osGrad)
      ? convertOsakaRecords(osCore, osFac, osDep, osGrad, osCamp)
      : [];
    state.rows = normalizeProfiles([...(Array.isArray(kinkiRaw) ? kinkiRaw : []), ...osakaProfiles]);
    const validIds = new Set(state.rows.map(r => r.id));
    for (const cid of [...state.compare]) if (!validIds.has(cid)) state.compare.delete(cid);
    populateQualifications();
    updateSummaryAndDiscovery();
    updateCompare();
    render();
    restoreScrollIfReturning();
    if (params.get('compare') && state.compare.size >= 2 && !savedSession?.returning) openCompare();
  })
  .catch(err => {
    console.error('Kinki university DB load failed', err);
    if (grid) {
      grid.innerHTML = '<div class="empty">大学データを読み込めませんでした。再読み込みしてください。</div>';
      grid.setAttribute('aria-busy', 'false');
    }
    if (countEl) countEl.textContent = '読込エラー';
  });

// Event listeners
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

document.querySelector('#qual-select')?.addEventListener('change', e => {
  state.qual = e.target.value;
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
  const row = e.target.closest('[data-area-pref]');
  if (!row) return;
  const p = row.dataset.areaPref;
  state.pref = state.pref === p ? 'all' : p;
  if (state.pref === 'all') state.withCampus = false;
  state.limit = PAGE_SIZE;
  activate(document.querySelector('#pref-filters'), 'pref', state.pref);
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

document.querySelector('#status-filters')?.addEventListener('click', e => {
  const b = e.target.closest('[data-status]');
  if (!b) return;
  state.status = b.dataset.status;
  state.limit = PAGE_SIZE;
  activate(e.currentTarget, 'status', state.status);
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
    state.limit = Math.max(state.rows.length, 123);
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
