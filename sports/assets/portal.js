document.getElementById('sports-quiz')?.addEventListener('submit',function(e){e.preventDefault();const answer=new FormData(this).get('answer');document.getElementById('quiz-result').textContent=answer==='a'?'正解！ 三種目の違いを知ると観戦がさらに面白くなります。':'もう一度挑戦してみましょう。答えと解説も開けます。';});

const menu = document.querySelector('.site-menu');
if (menu) {
  const trigger = menu.querySelector('summary');
  menu.addEventListener('click', event => {
    if (event.target.closest('a')) menu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) { menu.open = false; trigger.focus(); }
  });
  document.addEventListener('click', event => {
    if (menu.open && !menu.contains(event.target)) menu.open = false;
  });
}

document.querySelectorAll('[data-rotation]').forEach(root=>{
const cells=[...root.querySelectorAll('.rotation-court span')]; const initial=[4,3,2,5,6,1];const cycle=[0,1,2,5,4,3];let values=initial.slice(),count=0;
function render(){cells.forEach((cell,i)=>cell.textContent=values[i]);root.querySelector('[data-rotation-status]').textContent='移動回数：'+count+'／次のサーバー：選手'+values[5];}
root.querySelector('[data-rotate]').addEventListener('click',()=>{const next=values.slice();cycle.forEach((idx,i)=>next[cycle[(i+1)%6]]=values[idx]);values=next;count++;render();});
root.querySelector('[data-reset]').addEventListener('click',()=>{values=initial.slice();count=0;render();});
});
document.querySelectorAll('[data-score]').forEach(form=>form.addEventListener('submit',event=>{event.preventDefault();if(!form.reportValidity())return;const d=new FormData(form);const n=Number(d.get('one'))+2*Number(d.get('two'))+3*Number(d.get('three'));form.querySelector('[data-score-result]').textContent='合計'+n+'点';}));

document.querySelectorAll('[data-sumo-log]').forEach(form=>{
 const days=form.querySelector('[data-sumo-days]');
 for(let i=1;i<=15;i++){const label=document.createElement('label');label.textContent=i+'日目：取組・決まり手・感想';const input=document.createElement('input');input.type='text';input.name='day'+i;input.maxLength=300;input.style.width='100%';input.style.padding='.65rem';label.appendChild(input);days.appendChild(label);}
 form.addEventListener('submit',event=>{event.preventDefault();const data=new FormData(form);const quote=value=>'"'+String(value).replace(/^[\s\uFEFF]*[=+\-@]/,"'$&").replaceAll('"','""')+'"';const rows=['日目,観戦メモ',...Array.from({length:15},(_,i)=>(i+1)+','+quote(data.get('day'+(i+1))||''))];const url=URL.createObjectURL(new Blob(['\uFEFF'+rows.join('\r\n')],{type:'text/csv;charset=utf-8'}));const link=document.createElement('a');link.href=url;link.download='bantai-sumo-watch-log.csv';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);form.querySelector('[data-log-status]').textContent='CSV保存処理を開始しました。';});
});

document.querySelectorAll('[data-gap-lab]').forEach(form=>form.addEventListener('submit',event=>{
event.preventDefault();if(!form.reportValidity())return;const d=new FormData(form);const gap=Number(d.get('gap')),distance=Number(d.get('distance')),front=Number(d.get('front')),chase=Number(d.get('chase'));const delta=distance*(chase-front),end=gap+delta;const fmt=n=>String(Math.round(Math.abs(n)*10)/10);const change=delta<0?fmt(delta)+'秒短縮':delta>0?fmt(delta)+'秒拡大':'差の変化なし';form.querySelector('[data-gap-result]').textContent=(end<0?'追うチームが'+fmt(end)+'秒先行':end===0?'同着相当':'区間終了時：'+fmt(end)+'秒差')+'（'+change+'）';
}));

document.querySelectorAll('[data-skate-score]').forEach(form=>form.addEventListener('submit',event=>{event.preventDefault();if(!form.reportValidity())return;const d=new FormData(form);const cents=n=>Math.round(Number(d.get(n))*100);const total=cents('tes')+cents('pcs')-cents('deduction');form.querySelector('[data-skate-result]').textContent='合計：'+(total/100).toFixed(2)+'点';}));

document.querySelectorAll('[data-gym-score]').forEach(form=>form.addEventListener('submit',event=>{event.preventDefault();if(!form.reportValidity())return;const d=new FormData(form);const millis=n=>Math.round(Number(d.get(n))*1000);const dScore=millis('dscore'),eScore=millis('escore'),penalty=millis('penalty');const total=dScore+eScore-penalty;form.querySelector('[data-gym-result]').textContent='合計：'+(total/1000).toFixed(3)+'点（D '+(dScore/1000).toFixed(3)+' + E '+(eScore/1000).toFixed(3)+' − 減点 '+(penalty/1000).toFixed(3)+'）';}));

document.querySelectorAll('[data-rally-case]').forEach(form=>form.addEventListener('submit',event=>{event.preventDefault();if(!form.reportValidity())return;const answer=new FormData(form).get('choice');form.querySelector('[data-rally-result]').textContent=answer===form.dataset.correct?'正解。観戦のポイントも確認しましょう。':'別の選択肢も考え、観戦のポイントを確認しましょう。';form.querySelector('details').open=true;}));

const sportSearch=document.getElementById('sport-search');
if(sportSearch){
 const input=document.getElementById('sport-query'),status=document.getElementById('sport-count');
 const cards=[...document.querySelectorAll('#sports .sport')];
 const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g,ch=>String.fromCharCode(ch.charCodeAt(0)-0x60));
 const index=cards.map(card=>normalize(card.textContent+' '+card.dataset.searchTerms));
 function filter(){const words=normalize(input.value).trim().split(/\s+/).filter(Boolean);let count=0;cards.forEach((card,i)=>{const match=words.every(w=>w==='さーぶ'?normalize(card.dataset.searchTerms).split(/\s+/).includes(w):index[i].includes(w));card.hidden=!match;if(match)count++;});status.textContent=count?count+'競技を表示':'該当する競技がありません。別のキーワードをお試しください。';}
 input.addEventListener('input',filter);document.getElementById('sport-clear').addEventListener('click',()=>{input.value='';filter();input.focus();});sportSearch.hidden=false;filter();
}
