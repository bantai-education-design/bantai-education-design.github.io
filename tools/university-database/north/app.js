'use strict';
const $=q=>document.querySelector(q);
const escapeText=v=>String(v??'未確認').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link=(url,label)=>/^https?:\/\//i.test(url)?`<a target="_blank" rel="noopener" href="${escapeText(url)}">${escapeText(label)} ↗</a> `:'';
const types={national:'国立',public:'公立',private:'私立'};
const tags=x=>[...new Set([...(x.academic_field_tags||[]),...x.academics.flatMap(f=>f.academic_field_tags||[])])];
const names=items=>items.map(o=>o.name).join('・')||'未確認';
const yen=n=>n==null?'未確認':n.toLocaleString('ja-JP')+'円';
const info=x=>`<small>${types[x.establishment_type]}　${escapeText(x.prefecture+x.municipality)}${x.status==='admissions_stopped'?'　募集停止':''}</small>
<h2>${escapeText(x.name)}</h2><p>${escapeText(names(x.academics))}</p>`;
function show(items){
  $('.grid').innerHTML=items.map(x=>`<article>${info(x)}
  <div>${link(x.official_url,'大学公式')}${link(x.admissions_url||x.admissions.admissions_url,'入試')}${link(x.application_guidelines_url,'募集要項')}</div>
  <p>${escapeText(x.feature_summary)}</p>
  <h3>学生数</h3>${x.student_counts.total==null?'総数未確認':x.student_counts.total.toLocaleString()+'人'}　${escapeText(x.student_counts.as_of||'')}
  <h3>学部・学科</h3>${x.academics.map(f=>escapeText(f.name)+' ／ '+escapeText(names(f.departments))).join('<br>')||'未確認'}
  <h3>大学院</h3>${escapeText(names(x.graduate_schools))}
  <h3>キャンパス</h3>${x.campuses.map(c=>link('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(c.address+' '+x.name),c.name+' '+c.address)).join('<br>')||'未確認'}
  <h3>学費</h3>${x.tuition.map((t,i)=>`学費${i+1}（${t.academic_year}年度） 入学料 ${yen(t.admission_fee)} ／ 年間授業料 ${yen(t.annual_tuition)} ／ 初年度計 ${yen(t.first_year_total)}`).join('<br>')||(x.status==='admissions_stopped'?'募集停止':'未確認')}
  <h3>確認状況・学費区分</h3>${escapeText(x.verification.notes)}
  <h3>出典</h3>${x.sources.map(s=>link(s.url,s.title)+' '+escapeText(s.verified_at)).join('<br>')}</article>`).join('');
  $('dialog').showModal();
  $('dialog').scrollTop=0;
}
async function init(){
  const get=async name=>{const r=await fetch('../north/'+name+'.json');if(!r.ok)throw Error(name);return r.json()};
  const [index,all]=await Promise.all([get('index'),get('profiles')]);
  const slug=location.pathname.split('/').filter(Boolean).slice(-1)[0].replace('index.html','')||location.pathname.split('/').at(-2);
  const areas=new Map([['north','全域'],...all.map(x=>[index[x.university_id].slug,x.prefecture])]);
  $('nav').innerHTML=[...areas].map(([key,title])=>`<a href="../${key}/" ${key===slug?'aria-current="page"':''}>${escapeText(title)}</a>`).join('');
  const rows=all.filter(x=>slug==='north'||index[x.university_id].slug===slug);
  for(const t of [...new Set(rows.flatMap(tags))].sort())$('#field').add(new Option(t,t));
  const selected=new Set();
  const normalize=s=>s.normalize('NFKC').toLowerCase();
  function render(){
    const q=normalize($('input').value.trim());
    const list=rows.filter(x=>(!$('#type').value||x.establishment_type===$('#type').value)&&
      (!$('#field').value||tags(x).includes($('#field').value))&&
      normalize([x.name,x.name_kana,x.name_en,x.municipality,names(x.academics),names(x.academics.flatMap(f=>f.departments)),...tags(x)].join(' ')).includes(q));
    if($('#sort').selectedIndex)list.sort((a,b)=>(a.name_kana||a.name).localeCompare(b.name_kana||b.name,'ja'));
    $('#count').textContent=list.length+'校 / '+rows.length+'校';
    $('section').innerHTML=list.map(x=>`<article>${info(x)}<footer><button>詳細・出典</button><label><input type="checkbox" ${selected.has(x)?'checked':''}> 比較</label></footer></article>`).join('');
    document.querySelectorAll('section article').forEach((card,i)=>{
      card.querySelector('button').onclick=()=>show([list[i]]);
      card.querySelector('input').onchange=e=>{if(e.target.checked)selected.add(list[i]);else selected.delete(list[i]);update()};
    });
    update();
  }
  function update(){
    $('#compare').disabled=selected.size<2;
    $('#compare').textContent='比較する（'+selected.size+'/4）';
    document.querySelectorAll('section input').forEach(c=>c.disabled=!c.checked&&selected.size>=4);
  }
  $('#compare').onclick=()=>show([...selected]);
  $('form').onsubmit=e=>e.preventDefault();
  $('form').oninput=render;
  $('form').onreset=()=>{selected.clear();setTimeout(render)};
  render();
}
init().catch(e=>{console.error(e);$('#count').textContent='読み込めませんでした。再読み込みしてください。'});
