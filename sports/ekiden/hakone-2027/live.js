(() => {
  'use strict';
  const section = document.getElementById('hakone-live');
  if (!section) return;
  const body = section.querySelector('tbody');
  const status = section.querySelector('[data-live-status]');
  const source = section.querySelector('[data-live-source]');
  const title = section.querySelector('[data-live-point]');
  const reference = section.querySelector('[data-live-reference]');
  const seed = JSON.parse(section.querySelector('script[type="application/json"]').textContent);
  const feedUrl = 'https://raw.githubusercontent.com/bantai-education-design/bantai-education-design.github.io/hakone-2027-live-data/live.json';
  const points = ['鶴見','戸塚','平塚','小田原','芦ノ湖・往路ゴール','小田原','平塚','戸塚','鶴見','大手町・総合ゴール'];
  let shown = seed;
  const t = s => [Math.floor(s/3600),Math.floor(s%3600/60),s%60].map((n,i)=>i?String(n).padStart(2,'0'):String(n)).join(':');
  const gap = s => s===0?'—':s<60?'+'+s+'秒':'+'+Math.floor(s/60)+'分'+String(s%60).padStart(2,'0')+'秒';
  const stamp = s => new Intl.DateTimeFormat('ja-JP',{timeZone:'Asia/Tokyo',month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(new Date(s))+'（日本時間）';
  function valid(d) {
    if (!d || d.edition!==103 || !Number.isInteger(d.leg) || d.leg<1 || d.leg>10 || !Array.isArray(d.rows) || d.rows.length!==20 || !d.reference || d.reference.team!=='関東学生連合' || !Number.isInteger(d.reference.seconds) || d.reference.seconds<=0 || !Number.isFinite(Date.parse(d.checkedAt))) return false;
    let u; try { u=new URL(d.source); } catch { return false; }
    if(u.origin!=='https://www.hakone-ekiden.jp' || decodeURIComponent(u.pathname)!=='/recordPdf/2026/'+d.leg+'区区間記録.PDF') return false;
    const names=new Set(seed.rows.map(r=>r.team));
    return d.rows.every((r,i)=>r.rank===i+1 && names.delete(r.team) && Number.isInteger(r.seconds) && r.seconds>0 && (!i || r.seconds>=d.rows[i-1].seconds));
  }
  function render(d) {
    const rows=document.createDocumentFragment();
    for (const r of d.rows) {
      const tr=document.createElement('tr');
      for (const value of [r.rank,r.team,t(r.seconds),gap(r.seconds-d.rows[0].seconds)]) {
        const cell=document.createElement('td'); cell.textContent=value; tr.append(cell);
      }
      rows.append(tr);
    }
    body.replaceChildren(rows);
    title.textContent=d.leg+'区終了・'+points[d.leg-1]+'｜通算順位（速報）';
    reference.textContent='関東学生連合（オープン参加・参考記録）：'+t(d.reference.seconds)+'。順位には含めません。';
    source.href=d.source;
    shown=d;
  }
  const active=()=>Date.now()<Date.parse('2027-01-03T18:00:00+09:00');
  let busy=false;
  async function refresh() {
    if(busy) return; busy=true;
    try {
      const res=await fetch(feedUrl,{cache:'no-cache',signal:AbortSignal.timeout(8000)});
      if(!res.ok) throw Error('feed unavailable');
      const d=await res.json();
      if(!valid(d) || d.leg<shown.leg || Date.parse(d.checkedAt)<Date.parse(shown.checkedAt)) throw Error('older or invalid feed');
      if(d.leg!==shown.leg || d.checkedAt!==shown.checkedAt) render(d);
      status.textContent='公式資料取得：'+stamp(shown.checkedAt)+'。'+(active()?'次の中継所の発表待ち。':'確定記録は大会公式サイトをご確認ください。');
    } catch {
      status.textContent='公式資料取得：'+stamp(shown.checkedAt)+'。自動更新を確認できないため、取得済みの速報を表示しています。';
    } finally {busy=false;}
  }
  section.querySelector('button').addEventListener('click',refresh);
  refresh();
  if(active()) setInterval(()=>{if(active()&&!document.hidden) refresh();},60000);
})();
