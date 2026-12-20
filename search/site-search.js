(() => {
'use strict';

const PAGE = 20;
const UNI_INDEX = '/tools/university-database/search/universities.json';
const TYPE_LABEL = { national: '国立', public: '公立', private: '私立' };
const TAB_ORDER = ['すべて', '書籍', 'コラム', '製品・教材', 'スポーツ', '全国大学DB', '全国学校DB', 'データベース', '大学', 'サイト案内'];
const WEIGHT = { t: 30, h: 12, d: 10, c: 6, x: 2 };
const $ = s => document.querySelector(s);
const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]));

// Matching ignores width, case, spaces and the hiragana/katakana difference.
const fold = s => String(s || '').normalize('NFKC').toLowerCase()
  .replace(/[\u30a1-\u30f6]/g, c => String.fromCharCode(c.charCodeAt(0) - 0x60));
const norm = s => fold(s).replace(/[\s・･]/g, '');
// Same folding, but keeps every position so highlights line up with the original text.
const foldKeep = s => String(s || '').split('').map(ch => {
  const n = ch.normalize('NFKC').toLowerCase();
  const c = n.length === 1 ? n : ch.toLowerCase();
  return /[\u30a1-\u30f6]/.test(c) ? String.fromCharCode(c.charCodeAt(0) - 0x60) : c;
}).join('');

const els = { form: $('#ss-form'), q: $('#ss-q'), tabs: $('#ss-tabs'), count: $('#ss-count'), list: $('#ss-list'), more: $('#ss-more'), suggest: $('#ss-suggest') };
const state = { docs: [], q: '', tab: 'すべて', limit: PAGE, ready: false };

function prepPage(p) {
  const f = { t: p.t, d: p.d, h: p.h.join(' '), c: p.c, x: p.x };
  const n = {};
  for (const k in f) n[k] = norm(f[k]);
  return { kind: 'page', url: p.u, title: p.t, cat: p.c, desc: p.d, text: p.x, date: p.dt, n };
}

function prepUni(u) {
  const f = {
    t: [u.name, u.name_kana, u.name_en].join(' '),
    h: u.faculties.join(' '),
    d: [u.prefectures.join(' '), u.municipality, u.region].join(' '),
    c: '大学 ' + (TYPE_LABEL[u.type] || ''),
    x: [u.units.join(' '), u.fields.join(' ')].join(' ')
  };
  const n = {};
  for (const k in f) n[k] = norm(f[k]);
  const place = [u.prefectures.join('・'), u.municipality].filter(Boolean).join(' ');
  const desc = `${TYPE_LABEL[u.type] || ''}・${place}${u.faculties.length ? `。${u.faculties.slice(0, 5).join('、')}${u.faculties.length > 5 ? ' ほか' : ''}` : ''}`;
  return { kind: 'uni', url: u.detail_url, title: u.name, cat: '大学', desc, text: u.faculties.concat(u.units).join('、'), date: '', n };
}

function terms() {
  return state.q.normalize('NFKC').split(/[\s　]+/).map(norm).filter(Boolean);
}

function search() {
  const ts = terms();
  if (!ts.length) return [];
  const out = [];
  for (const d of state.docs) {
    let score = 0;
    let ok = true;
    for (const t of ts) {
      let s = 0;
      for (const k in WEIGHT) if (d.n[k].includes(t)) s += WEIGHT[k];
      if (!s) { ok = false; break; }
      if (d.n.t === t) s += 40;
      else if (d.n.t.startsWith(t)) s += 10;
      score += s;
    }
    if (ok) out.push({ d, score });
  }
  out.sort((a, b) => b.score - a.score || (b.d.date || '').localeCompare(a.d.date || '') || a.d.title.localeCompare(b.d.title, 'ja'));
  return out;
}

// A short excerpt around the first matching word, with the words highlighted.
function snippet(d, rawTerms) {
  const base = d.desc && rawTerms.some(t => foldKeep(d.desc).includes(t)) ? d.desc : (d.text || d.desc || '');
  const folded = foldKeep(base);
  let at = -1;
  for (const t of rawTerms) { const i = folded.indexOf(t); if (i >= 0 && (at < 0 || i < at)) at = i; }
  let start = 0;
  if (at > 40) start = at - 40;
  let piece = base.slice(start, start + 120);
  if (start > 0) piece = '…' + piece;
  if (start + 120 < base.length) piece += '…';
  let html = esc(piece);
  for (const t of rawTerms.filter(Boolean).sort((a, b) => b.length - a.length)) {
    const fp = foldKeep(html);
    let res = '';
    let i = 0;
    let j;
    while ((j = fp.indexOf(esc(t), i)) >= 0 && t.length) {
      res += html.slice(i, j) + '<mark>' + html.slice(j, j + esc(t).length) + '</mark>';
      i = j + esc(t).length;
    }
    html = res + html.slice(i);
  }
  return html;
}

function pathLabel(url) {
  try { return decodeURI(url).replace(/^\//, '').replace(/index\.html$/, '') || 'トップページ'; } catch (e) { return url; }
}

function render() {
  const all = search();
  const rawTerms = state.q.split(/[\s　]+/).map(foldKeep).filter(Boolean);
  const counts = { 'すべて': all.length };
  for (const r of all) counts[r.d.cat] = (counts[r.d.cat] || 0) + 1;
  if (state.tab !== 'すべて' && !counts[state.tab]) state.tab = 'すべて';
  els.tabs.innerHTML = rawTerms.length
    ? TAB_ORDER.filter(t => counts[t]).map(t => `<button type="button" class="ss-tab${t === state.tab ? ' is-on' : ''}" data-tab="${esc(t)}" aria-pressed="${t === state.tab}">${esc(t)}<span>${counts[t]}</span></button>`).join('')
    : '';
  const shown = state.tab === 'すべて' ? all : all.filter(r => r.d.cat === state.tab);
  if (!rawTerms.length) {
    els.count.textContent = 'キーワードを入れて検索してください';
    els.list.innerHTML = '';
  } else if (!state.ready) {
    els.count.textContent = '読み込んでいます…';
  } else if (!all.length) {
    els.count.textContent = `「${state.q.trim()}」に一致するページは見つかりませんでした`;
    els.list.innerHTML = '<li class="ss-empty">言葉を短くする、ひらがなに変える、別の言い方にするなどしてお試しください。</li>';
  } else {
    els.count.textContent = `「${state.q.trim()}」の検索結果：${shown.length}件`;
    els.list.innerHTML = shown.slice(0, state.limit).map(({ d }) => `
      <li class="ss-item">
        <div class="ss-meta"><span class="ss-cat">${esc(d.cat)}</span>${d.date ? `<time datetime="${esc(d.date)}">${esc(d.date.replace(/-/g, '.'))}</time>` : ''}</div>
        <h3><a href="${esc(d.url)}">${esc(d.title)}</a></h3>
        <p class="ss-snippet">${snippet(d, rawTerms)}</p>
        <p class="ss-url">${esc(pathLabel(d.url))}</p>
      </li>`).join('');
  }
  els.more.hidden = !rawTerms.length || shown.length <= state.limit;
  els.more.textContent = `もっと見る（残り${Math.max(0, shown.length - state.limit)}件）`;
  if (els.suggest) els.suggest.hidden = !!rawTerms.length;
  document.title = rawTerms.length ? `「${state.q.trim()}」の検索結果 | Ban.Tai Education Design` : 'サイト内検索 | Ban.Tai Education Design';
}

function setUrl() {
  const u = new URL(location.href);
  if (state.q.trim()) u.searchParams.set('q', state.q.trim()); else u.searchParams.delete('q');
  if (state.tab !== 'すべて') u.searchParams.set('type', state.tab); else u.searchParams.delete('type');
  history.replaceState(null, '', u.pathname + u.search);
}

let timer = 0;
els.q.addEventListener('input', () => {
  clearTimeout(timer);
  timer = setTimeout(() => { state.q = els.q.value; state.limit = PAGE; render(); setUrl(); }, 150);
});
els.form.addEventListener('submit', e => {
  e.preventDefault();
  state.q = els.q.value; state.limit = PAGE; render(); setUrl();
  if (window.gtag && state.q.trim()) window.gtag('event', 'search', { search_term: state.q.trim() });
});
els.tabs.addEventListener('click', e => {
  const b = e.target.closest('.ss-tab'); if (!b) return;
  state.tab = b.dataset.tab; state.limit = PAGE; render(); setUrl();
});
els.more.addEventListener('click', () => { state.limit += PAGE; render(); });

const params = new URLSearchParams(location.search);
state.q = params.get('q') || '';
state.tab = params.get('type') || 'すべて';
els.q.value = state.q;
if (!state.q) els.q.focus();
render();

Promise.all([
  fetch('/search/site-index.json').then(r => { if (!r.ok) throw new Error(`site index ${r.status}`); return r.json(); }),
  fetch(UNI_INDEX).then(r => (r.ok ? r.json() : { universities: [] })).catch(() => ({ universities: [] }))
]).then(([site, uni]) => {
  state.docs = site.pages.map(prepPage).concat((uni.universities || []).map(prepUni));
  state.ready = true;
  render();
  if (window.gtag && state.q.trim()) window.gtag('event', 'search', { search_term: state.q.trim() });
}).catch(err => {
  console.error('Site search index load failed', err);
  els.count.textContent = '検索データを読み込めませんでした。再読み込みしてください。';
});
})();
