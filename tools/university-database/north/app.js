// Adapter for the verified regional profiles. Keep search, filtering and comparison shared.
window.universityRegion = (() => {
  'use strict';
  const prefectures = {"hokkaido":"北海道","aomori":"青森県","iwate":"岩手県","miyagi":"宮城県","akita":"秋田県","yamagata":"山形県","fukushima":"福島県"};
  const read = async file => {
    const response = await fetch(file);
    if (!response.ok) throw new Error(file);
    return response.json();
  };
  const money = n => Number.isFinite(n) ? n.toLocaleString('ja-JP')+'円' : '未確認';
  const link = (url, title) => /^https?:\/\//i.test(url)
    ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(title)} ↗</a>` : '';
  const unique = list => [...new Set(list.filter(Boolean))];
  let loading;
  function load() {
    loading = Promise.all([read('index.json'), read('profiles.json')]).then(([registry, profiles]) => {
      if (!profiles.length || profiles.length !== Object.keys(registry).length ||
          new Set(profiles.map(x=>x.id)).size !== profiles.length ||
          profiles.some(x=>!registry[x.id] || registry[x.id].name!==x.name ||
            x.id!==x.university_id || prefectures[registry[x.id].slug]!==x.prefecture))
        throw new Error('地域別索引と大学情報が一致しません');
      const academics = {faculties:[],departments:[],graduateSchools:[],source:'merged'};
      const rows = profiles.map(x => {
        state.completeProfiles.set(x.id,x);
        const own = item => ({...item,university_id:x.id});
        for (const f of x.academics) {
          academics.faculties.push({...own(f),id:f.faculty_id});
          for (const d of f.departments) academics.departments.push({...own(d),id:d.department_id,faculty_id:f.faculty_id});
        }
        for(const g of x.graduate_schools) academics.graduateSchools.push({...own(g),id:g.graduate_school_id});
        return {...x, admissions_status:x.status==='admissions_stopped'?'stopped':'active',
          admissions_url:x.admissions_url||x.admissions?.admissions_url,
          application_guidelines_url:x.application_guidelines_url||x.admissions?.application_guidelines_url,
          web_application_url:x.admissions?.web_application_url,
          academic_field_tags:unique([...(x.academic_field_tags||[]),...x.academics.flatMap(f=>f.academic_field_tags||[])])};
      });
      const tags = document.querySelector('#profile-field');
      unique(rows.flatMap(r=>r.academic_field_tags)).sort((a,b)=>a.localeCompare(b,'ja'))
        .forEach(t=>tags.add(new Option(t,'tag:'+t)));
      tags.onchange=()=>runField(tags.value);
      new MutationObserver(()=>{tags.value=state.field.startsWith('tag:')?state.field:'all'}).observe(grid,{childList:true});
      const byId = fn => Object.fromEntries(rows.map(x=>[x.id,fn(x)]));
      const campuses = {universities:byId(x=>({campuses:x.campuses,prefectures:unique(x.campuses.map(c=>c.prefecture))}))};
      const access = {universities:byId(x=>({stations:x.campuses.flatMap(c=>c.nearest_stations||[]).filter(s=>s.station)}))};
      const qualifications = {groups:unique(rows.flatMap(r=>r.qualifications.map(q=>q.name))).sort((a,b)=>a.localeCompare(b,'ja')),
        universities:byId(x=>({qualifications:x.qualifications.map(q=>({...q,group:q.name}))}))};
      return {bundle:[rows,academics,{},{},{}],campuses,access,qualifications};
    });
    return loading.then(data=>data.bundle);
  }
  function fees(x) {
    if(x.status==='admissions_stopped')return '募集停止';
    return x.tuition.map((fee,i)=>`<p><strong>${fee.academic_year}年度${x.tuition.length>1?'・区分'+(i+1):''}　初年度計 ${money(fee.first_year_total)}</strong><br>入学料 ${money(fee.admission_fee)} ／ 年間授業料 ${money(fee.annual_tuition)}</p>`).join('')
      + (x.tuition.length>1?'<small>区分の違いは詳細の注記と出典をご確認ください。</small>':'') || '未確認';
  }
  function units(x) {
    return [...x.academics,...x.graduate_schools].map(u=>
      `<div class="detail-unit"><strong>${esc(u.name)}</strong><div>${(u.departments||u.programs||[]).map(p=>`<span>${esc(p.name||p)}</span>`).join('')}</div></div>`).join('');
  }
  function enrich(dialog,x) {
    dialog.querySelector('.detail-primary').remove();
    const section = (title,content) => `<section class="detail-section"><h3>${title}</h3>${content}</section>`;
    const places = x.campuses.map(c=>'<p>'+link('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(c.address+' '+x.name),c.name+'　'+c.address)+'<br>'+
      (c.nearest_stations||[]).map(s=>esc(s.access||s.station)).join('<br>')+'</p>').join('');
    const refs = x.sources.map(s=>'<li>'+link(s.url,s.title)+'　'+esc(s.verified_at)+'</li>').join('');
    dialog.querySelector('.detail-actions').insertAdjacentHTML('beforebegin',
      section('キャンパス・交通',places||'未確認')+
      section('学費',fees(x)+'<p>'+esc(x.verification.notes||'')+'</p>')+
      section('入試・募集要項',[(x.admissions?.methods||[]).map(m=>esc(m.name)).join('・')||'方式未確認',
        link(x.application_guidelines_url,'募集要項'),link(x.open_campus_url,'オープンキャンパス')].filter(Boolean).join('<br>'))+
      section('資格・受験資格',x.qualifications.map(q=>esc(q.name)+(q.condition?'　'+esc(q.condition):'')).join('<br>')||'未確認')+
      section('出典・確認日','<ul>'+refs+'</ul>'));
  }
  function visual(row) {
    return `<div class="card-visual region-art"><span class="visual-label">${typeLabel[row.establishment_type]}</span><span>${esc(row.prefecture)}</span></div>`;
  }
  return {prefectures,load,index:key=>loading.then(data=>data[key]),fees,units,enrich,visual};
})();
