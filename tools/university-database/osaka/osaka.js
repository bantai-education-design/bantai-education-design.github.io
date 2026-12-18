(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const query = byId('query'), kind = byId('kind'), reset = byId('reset');
  const list = byId('schools'), status = byId('result');
  const number = n => Number.isInteger(n) ? n.toLocaleString('ja-JP') + '人' : '未確認';
  const norm = value => value.normalize('NFKC').toLowerCase().replace(/\s+/g, '');
  const types = {national: '国立', public: '公立', private: '私立'};
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const link = (text, href) => {
    const a = el('a', text);
    a.href = href;
    return a;
  };
  function address(place) {
    const p = el('p', '〒' + place.postal_code + ' ');
    p.append(el('br'), place.address, ' ', link('地図 ↗',
      'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(place.address)));
    return p;
  }
  function section(title, items) {
    const details = el('details');
    details.append(el('summary', title), ...items);
    return details;
  }
  function metric(label, value) {
    const row = el('div');
    row.append(el('dt', label), el('dd', value));
    return row;
  }
  function school(u, faculties, departments, graduate, sites) {
    const node = el('section', undefined, 'os-school');
    node.id = u.id;
    node.dataset.type = u.establishment_type;
    node.setAttribute('aria-labelledby', u.id + '-title');
    const name = el('h3', u.name);
    name.id = u.id + '-title';
    const meta = el('div', undefined, 'os-meta');
    meta.append(el('span', types[u.establishment_type]), '本部　' + u.municipality);
    const actions = el('div', undefined, 'os-links');
    actions.append(link('公式サイト ↗', u.official_url), link('入試情報 ↗', u.admissions_url));
    const metrics = el('dl', undefined, 'os-counts');
    metrics.append(metric('学部等', faculties.length), metric('学科等', departments.length),
                   metric('研究科', u.graduate_school_status === 'unconfirmed' ? '未確認' : graduate.length));
    const students = el('dl', undefined, 'os-students');
    students.append(metric('学生数', number(u.student_counts?.total)),
                    metric('学部', number(u.student_counts?.undergraduate)),
                    metric('大学院', number(u.student_counts?.graduate)));
    const units = faculties.map(f => {
      const group = el('div', undefined, 'os-group');
      group.append(el('h4', f.name), el('p', departments.filter(d => d.faculty_id === f.id)
        .map(d => d.name).join('、')));
      return group;
    });
    const places = [el('h4', '大学本部'), address(u.headquarters)];
    sites.forEach(s => places.push(el('h4', s.name), address(s)));
    const sources = el('ol');
    const unique = new Map(u.sources.map(s => [s.source_url, s]));
    unique.forEach(s => {
      const li = el('li');
      li.append(link(s.source_name + ' ↗', s.source_url), el('small', '確認日　' + s.verified_at));
      sources.append(li);
    });
    const hits = el('p', '', 'os-hits');
    hits.hidden = true;
    node.append(meta, name, actions, metrics, students, hits,
      section('学部・学科', units),
      section('大学院', graduate.length ? graduate.map(g => el('p', g.name)) : [el('p', u.graduate_school_status === 'not_established' ? '大学院の設置なし' : '設置状況は未確認')]),
      section('本部・キャンパス・地図', places),
      section('大学の概要・出典', [el('p', u.feature_summary), ...(u.previous_names?.length ? [el('p', '旧称：' + u.previous_names.join('、'))] : []), ...(u.student_note ? [el('p', u.student_note)] : []), sources]));
    const fields = [u.name, ...(u.previous_names || []), u.headquarters.address, ...faculties.map(f => f.name),
      ...departments.map(d => d.name), ...graduate.map(g => g.name),
      ...sites.flatMap(s => [s.name, s.address])];
    const index = norm(fields.join(' '));
    return {node, filter(words, type) {
      node.hidden = !!((type && u.establishment_type !== type) || !words.every(w => index.includes(w)));
      const matches = [...new Set(fields.filter(f => words.some(w => norm(f).includes(w))))];
      hits.hidden = !matches.length;
      hits.textContent = matches.slice(0, 3).join(' ／ ') + (matches.length > 3 ? ' ほか' : '');
      return !node.hidden;
    }};
  }

  async function read(file) {
    const response = await fetch('data/' + file + '.json');
    if (!response.ok) throw new Error(file);
    return response.json();
  }
  async function init() {
    const [core, faculties, departments, graduate, campuses, manifest] = await Promise.all([
      'osaka_core_01', 'faculties_osaka_all.generated', 'departments_osaka_all.generated',
      'graduate_schools_osaka_all.generated', 'osaka_campuses_01', 'manifest'
    ].map(read));
    if (core.records.length !== manifest.universities || faculties.length !== manifest.faculties ||
        departments.length !== manifest.departments || graduate.length !== manifest.graduate_schools) {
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
    if (Number.isInteger(manifest.private_pending_count)) {
      byId('coverage').textContent = '公開済み ' + manifest.universities + '校／登録候補' + manifest.population_candidate_count +
        '校（国公立3校、私立' + (typeCounts.private || 0) + '校。私立' + manifest.private_pending_count + '校は調査中）';
    }
    const cards = core.records.map(u => {
      const belongs = row => row.university_id === u.id;
      return school(u, faculties.filter(belongs), departments.filter(belongs), graduate.filter(belongs),
                    campuses.universities[u.id].campuses);
    });
    list.replaceChildren(...cards.map(c => c.node));
    const filter = () => {
      const words = query.value.trim().split(/\s+/).filter(Boolean).map(norm);
      const visible = cards.filter(c => c.filter(words, kind.value)).length;
      byId('empty').hidden = !!visible;
      status.textContent = cards.length + '校中 ' + visible + '校を表示';
    };
    query.disabled = kind.disabled = reset.disabled = false;
    query.addEventListener('input', filter);
    kind.addEventListener('change', filter);
    reset.addEventListener('click', () => {
      query.value = kind.value = '';
      filter();
      query.focus();
    });
    filter();
    if (cards.some(c => '#' + c.node.id === location.hash)) byId(location.hash.slice(1)).scrollIntoView();
  }
  init().catch(error => {
    console.error(error);
    status.replaceChildren('大学データを読み込めません。', link('再読み込み', location.pathname));
  });
})();
