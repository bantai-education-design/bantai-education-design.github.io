(() => {
'use strict';

const PAGE = 30;
const REGIONS = ['北海道・東北', '関東', '中部', '近畿', '中国', '四国', '九州・沖縄'];
const TYPE_LABEL = { national: '国立', public: '公立', private: '私立' };
const $ = s => document.querySelector(s);
const esc = (v = '') => String(v ?? '').replace(/[&<>'"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]));

// Normalize for matching: full/half width, case, katakana -> hiragana, spaces removed.
const norm = s => String(s || '')
  .normalize('NFKC')
  .toLowerCase()
  .replace(/[\u30a1-\u30f6]/g, c => String.fromCharCode(c.charCodeAt(0) - 0x60))
  .replace(/[\s・･]/g, '');

const state = { rows: [], q: '', region: '', pref: '', type: '', field: '', sort: 'north', limit: PAGE };
const els = {
  q: $('#xs-q'), clear: $('#xs-clear'), region: $('#xs-region'), pref: $('#xs-pref'), field: $('#xs-field'),
  type: $('#xs-type'), sort: $('#xs-sort'), reset: $('#xs-reset'), count: $('#xs-count'), active: $('#xs-active'),
  list: $('#xs-list'), more: $('#xs-more'), total: $('#xs-total'), stats: $('#xs-region-stats')
};

function readUrl() {
  const p = new URLSearchParams(location.search);
  state.q = p.get('q') || '';
  state.region = REGIONS.includes(p.get('region')) ? p.get('region') : '';
  state.pref = p.get('pref') || '';
  state.type = TYPE_LABEL[p.get('type')] ? p.get('type') : '';
  state.field = p.get('field') || '';
  state.sort = ['north', 'kana', 'faculties'].includes(p.get('sort')) ? p.get('sort') : 'north';
}

function writeUrl() {
  const p = new URLSearchParams();
  for (const k of ['q', 'region', 'pref', 'type', 'field']) if (state[k]) p.set(k, state[k]);
  if (state.sort !== 'north') p.set('sort', state.sort);
  const qs = p.toString();
  history.replaceState(null, '', location.pathname + (qs ? `?${qs}` : ''));
}

function prepare(rows) {
  return rows.map((r, i) => {
    const parts = {
      name: [r.name, r.name_kana, r.name_en].join(' '),
      faculty: r.faculties.join(' '),
      unit: r.units.join(' '),
      field: r.fields.join(' '),
      place: [r.prefectures.join(' '), r.municipality, r.region].join(' ')
    };
    const n = {};
    for (const k in parts) n[k] = norm(parts[k]);
    return { ...r, order: i, n, kanaKey: norm(r.name_kana || r.name) };
  });
}

function matchTerm(r, t) {
  if (r.n.name.includes(t)) return { where: 'name' };
  if (r.n.place.includes(t)) return { where: 'place' };
  const fac = r.faculties.find(x => norm(x).includes(t));
  if (fac) return { where: 'faculty', text: fac };
  const unit = r.units.find(x => norm(x).includes(t));
  if (unit) return { where: 'unit', text: unit };
  const field = r.fields.find(x => norm(x).includes(t));
  if (field) return { where: 'field', text: field };
  return null;
}

function filtered() {
  const terms = state.q.normalize('NFKC').split(/[\s　]+/).map(norm).filter(Boolean);
  const out = [];
  for (const r of state.rows) {
    if (state.region && r.region !== state.region) continue;
    if (state.pref && !r.prefectures.includes(state.pref)) continue;
    if (state.type && r.type !== state.type) continue;
    if (state.field && !r.fields.includes(state.field)) continue;
    const why = [];
    let ok = true;
    for (const t of terms) {
      const m = matchTerm(r, t);
      if (!m) { ok = false; break; }
      if (m.text) why.push(m);
    }
    if (!ok) continue;
    let score = 0;
    for (const t of terms) {
      if (norm(r.name) === t) score += 100;
      else if (r.n.name.startsWith(t)) score += 40;
      else if (r.n.name.includes(t)) score += 20;
    }
    out.push({ r, why, score });
  }
  const cmp = {
    north: (a, b) => a.r.order - b.r.order,
    kana: (a, b) => a.r.kanaKey.localeCompare(b.r.kanaKey, 'ja'),
    faculties: (a, b) => b.r.faculties.length - a.r.faculties.length || a.r.order - b.r.order
  }[state.sort];
  out.sort((a, b) => (terms.length ? b.score - a.score : 0) || cmp(a, b));
  return out;
}

const WHERE_LABEL = { faculty: '学部・研究科', unit: '学科・課程', field: '分野' };

function card({ r, why }) {
  const place = [r.prefectures.join('・'), r.municipality].filter(Boolean).join(' ');
  const facs = r.faculties.length
    ? `<p class="xs-facs"><b>学部・研究科</b> ${esc(r.faculties.slice(0, 6).join('、'))}${r.faculties.length > 6 ? ` ほか${r.faculties.length - 6}` : ''}</p>`
    : '<p class="xs-facs"><b>学部・研究科</b> 各地方ページで確認できます</p>';
  const whyHtml = why.length
    ? `<p class="xs-why">一致：${why.slice(0, 2).map(w => `${WHERE_LABEL[w.where]}「<mark>${esc(w.text)}</mark>」`).join('、')}</p>`
    : '';
  const off = r.official_url ? `<a class="xs-off" href="${esc(r.official_url)}" target="_blank" rel="noopener">公式サイト ↗</a>` : '';
  return `<li class="xs-card">
    <div class="xs-card-top"><span class="xs-badge t-${esc(r.type)}">${esc(TYPE_LABEL[r.type] || '')}</span><span class="xs-region">${esc(r.region)}</span></div>
    <h3><a href="${esc(r.detail_url)}">${esc(r.name)}</a>${r.name_en ? `<span class="xs-en" lang="en">${esc(r.name_en)}</span>` : ''}</h3>
    <p class="xs-place">📍 ${esc(place || '所在地は各地方ページで確認')}</p>
    ${facs}${whyHtml}
    <div class="xs-links"><a class="xs-go" href="${esc(r.detail_url)}">詳しく見る →</a>${off}</div>
  </li>`;
}

function activeText() {
  const bits = [];
  if (state.q.trim()) bits.push(`「${state.q.trim()}」`);
  if (state.region) bits.push(state.region);
  if (state.pref) bits.push(state.pref);
  if (state.type) bits.push(TYPE_LABEL[state.type]);
  if (state.field) bits.push(state.field);
  return bits.length ? `条件：${bits.join(' ／ ')}` : '条件：なし（全国すべて）';
}

function render() {
  const res = filtered();
  els.count.textContent = `${res.length}校が見つかりました（全${state.rows.length}校中）`;
  $('#xs-show').textContent = res.length + '校の結果を見る';
  els.active.textContent = activeText();
  els.clear.hidden = !state.q;
  if (!res.length) {
    els.list.innerHTML = '<li class="xs-empty">条件に合う大学が見つかりませんでした。<br>キーワードを短くするか、地方・都道府県などの条件を外してお試しください。</li>';
  } else {
    els.list.innerHTML = res.slice(0, state.limit).map(card).join('');
  }
  els.list.setAttribute('aria-busy', 'false');
  els.more.hidden = res.length <= state.limit;
  els.more.textContent = `もっと見る（残り${Math.max(0, res.length - state.limit)}校）`;
  writeUrl();
}

function syncChips(box, value) {
  box.querySelectorAll('.xs-chip').forEach(b => b.classList.toggle('is-on', b.dataset.value === value));
  box.querySelectorAll('.xs-chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.value === value)));
}

function fillPrefs() {
  const prefs = [];
  for (const r of state.rows) for (const p of r.prefectures) if (!prefs.includes(p)) prefs.push(p);
  const order = state.rows.map(r => r.prefecture);
  prefs.sort((a, b) => order.indexOf(a) - order.indexOf(b));
  const visible = state.region ? prefs.filter(p => state.rows.some(r => r.region === state.region && r.prefectures.includes(p))) : prefs;
  if (state.pref && !visible.includes(state.pref)) state.pref = '';
  els.pref.innerHTML = '<option value="">すべて</option>' + visible.map(p => {
    const n = state.rows.filter(r => r.prefectures.includes(p)).length;
    return `<option value="${esc(p)}">${esc(p)}（${n}校）</option>`;
  }).join('');
  els.pref.value = state.pref;
}

function init(data) {
  state.rows = prepare(data.universities || []);
  els.total.textContent = String(state.rows.length);
  els.stats.innerHTML = REGIONS.map(g => `<li>${esc(g)} <b>${data.regions?.[g] ?? 0}</b>校</li>`).join('');
  els.region.innerHTML = `<button type="button" class="xs-chip" data-value="">すべて</button>` +
    REGIONS.map(g => `<button type="button" class="xs-chip" data-value="${esc(g)}">${esc(g)}<small>${data.regions?.[g] ?? 0}</small></button>`).join('');
  const fields = [];
  for (const r of state.rows) for (const f of r.fields) if (!fields.includes(f)) fields.push(f);
  const fieldCount = f => state.rows.filter(r => r.fields.includes(f)).length;
  fields.sort((a, b) => fieldCount(b) - fieldCount(a));
  els.field.innerHTML = '<option value="">すべて</option>' + fields.map(f => `<option value="${esc(f)}">${esc(f)}（${fieldCount(f)}校）</option>`).join('');
  if (state.field && !fields.includes(state.field)) state.field = '';
  $('#xs-options').open = !matchMedia('(max-width:620px)').matches ||
    Boolean(state.region || state.pref || state.field || state.type || state.sort !== 'north');
  document.querySelectorAll('#xs-form button[type=submit]').forEach(b => { b.disabled = false; });
  els.q.value = state.q;
  els.field.value = state.field;
  els.sort.value = state.sort;
  syncChips(els.region, state.region);
  syncChips(els.type, state.type);
  fillPrefs();
  render();
}

let timer = 0;
els.q.addEventListener('input', () => {
  state.q = els.q.value;
  clearTimeout(timer);
  timer = setTimeout(() => { state.q = els.q.value; state.limit = PAGE; render(); }, 120);
});
$('#xs-form').addEventListener('submit', e => {
  e.preventDefault();
  clearTimeout(timer);
  state.q = els.q.value;
  state.limit = PAGE;
  render();
  els.count.focus({ preventScroll: true });
  els.count.scrollIntoView({ block: 'start', behavior: 'instant' });
});
els.clear.addEventListener('click', () => { els.q.value = ''; state.q = ''; state.limit = PAGE; render(); els.q.focus(); });
els.region.addEventListener('click', e => {
  const b = e.target.closest('.xs-chip'); if (!b) return;
  state.region = b.dataset.value; state.limit = PAGE; syncChips(els.region, state.region); fillPrefs(); render();
});
els.type.addEventListener('click', e => {
  const b = e.target.closest('.xs-chip'); if (!b) return;
  state.type = b.dataset.value; state.limit = PAGE; syncChips(els.type, state.type); render();
});
els.pref.addEventListener('change', () => { state.pref = els.pref.value; state.limit = PAGE; render(); });
els.field.addEventListener('change', () => { state.field = els.field.value; state.limit = PAGE; render(); });
els.sort.addEventListener('change', () => { state.sort = els.sort.value; render(); });
els.more.addEventListener('click', () => { state.limit += PAGE; render(); });
els.reset.addEventListener('click', () => {
  Object.assign(state, { q: '', region: '', pref: '', type: '', field: '', sort: 'north', limit: PAGE });
  els.q.value = ''; els.field.value = ''; els.sort.value = 'north';
  syncChips(els.region, ''); syncChips(els.type, ''); fillPrefs(); render();
});

readUrl();
els.q.value = state.q;
fetch('universities.json')
  .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
  .then(init)
  .catch(err => {
    console.error('Nationwide search index load failed', err);
    els.count.textContent = '読み込みエラー';
    els.list.innerHTML = '<li class="xs-empty">大学データを読み込めませんでした。再読み込みしてください。</li>';
    els.list.setAttribute('aria-busy', 'false');
  });
})();
