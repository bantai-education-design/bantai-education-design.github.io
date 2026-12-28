(function(){'use strict';
// Scene coordinates match the illustrated classroom. Only the transparent foreground is animated.
function createFlight(paper,makeCanvas) {
  const tau=Math.PI*2, clip=x=>Math.max(0,Math.min(1,x)),smooth=x=>(x=clip(x),x*x*(3-2*x));
  const {sin,cos}=Math, seconds=12;
  // Rebuild the small patch behind the printed plane from nearby wall textures once per scene.
  const wall=makeCanvas(172,116), w=wall.getContext('2d');
  w.save();w.translate(86,58);w.rotate(-.28);
  // Phones receive a smaller copy of the same artwork, so scale the source rectangle.
  const s=paper.naturalWidth/2061;
  w.drawImage(paper,962*s,85*s,144*s,84*s,-106,-74,212,148);
  const tint=w.createLinearGradient(-86,0,86,0);
  tint.addColorStop(0,'rgba(8,46,71,.16)');tint.addColorStop(.58,'rgba(69,99,100,.45)');tint.addColorStop(1,'rgba(111,124,104,.78)');
  w.fillStyle=tint;w.fillRect(-110,-81,220,162);
  w.scale(83,49);
  const edge=w.createRadialGradient(0,0,.1,0,0,1);
  edge.addColorStop(0,'#000');edge.addColorStop(.75,'#000');edge.addColorStop(1,'rgba(0,0,0,0)');
  w.globalCompositeOperation='destination-in';w.fillStyle=edge;w.fillRect(-2,-2,4,4);w.restore();
  let seed=583;
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const motes=Array.from({length:54},()=>[rand(),rand(),rand(),rand()]);
  const stars=[[615,168],[654,124],[735,91],[770,139],[824,120],[1092,184],[1212,482],[1294,455],[1577,185],[1722,361]];
  // Arc-length sampling keeps the plane moving smoothly through all turns.
  const curve=[[1243,503],[1155,406],[905,425],[919,313],[933,201],[1080,204],[1176,133],[1272,62],[1370,74],[1468,143],[1566,212],[1732,265],[1872,55]];
  const points=[];let length=0;
  for(let i=0;i<curve.length-1;i+=3)for(let k=i?1:0;k<=120;k++){
    const t=k/120,u=1-t;
    const [x,y]=[0,1].map(d=>u*u*u*curve[i][d]+3*u*u*t*curve[i+1][d]+3*u*t*t*curve[i+2][d]+t*t*t*curve[i+3][d]);
    const prev=points[points.length-1];if(prev)length+=Math.hypot(x-prev.x,y-prev.y);
    points.push({x,y,length});
  }
  function at(t){
    let a=0,b=points.length-1;const z=length*clip(t);
    while(b-a>1){const k=(a+b)>>1;if(points[k].length<z)a=k;else b=k}
    const A=points[a],B=points[b],v=(z-A.length)/(B.length-A.length);
    return [A.x+(B.x-A.x)*v,A.y+(B.y-A.y)*v];
  }
  function halo(c,x,y,r,alpha,col='255,196,74'){
    const g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'rgba('+col+','+alpha+')');g.addColorStop(1,'rgba('+col+',0)');
    c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
  }
  function glint(c,x,y,r,alpha){
    if(alpha<.02)return;
    c.save();c.translate(x,y);c.globalAlpha=alpha;
    halo(c,0,0,r*1.85,.56);c.beginPath();
    for(let k=0;k<8;k++){let a=tau*k/8,d=k%2?r*.16:r;c.lineTo(d*cos(a)*.78,d*sin(a))}
    c.closePath();c.fillStyle='#fff9c9';c.fill();c.restore()
  }
  function plane(c,t){
    const [x,y]=at(t),a=at(t-.006),b=at(t+.006);
    const angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
    const size=(.38+.73*smooth(t/.27))*(1-.77*smooth((t-.64)/.36));
    const bank=sin(t*tau*1.5-.6);
    c.save();c.translate(x,y);c.rotate(angle);c.scale(size,size);
    // Folded paper, with foreshortening and a little roll as the plane banks.
    const nose=[64,0],tail=[-39,2],fold=[-48,20],near=[-13,32+bank*12],far=[-56,-24+bank*11];
    function facet(p,q,r,fill){
      c.beginPath();c.moveTo(...p);c.lineTo(...q);c.lineTo(...r);c.closePath();
      c.fillStyle=fill;c.fill();c.strokeStyle='rgba(84,61,33,.24)';c.lineWidth=1;c.stroke()
    }
    let light=c.createLinearGradient(-47,-16,43,18);
    light.addColorStop(0,'#ffe7c0');light.addColorStop(.52,'#fffef6');light.addColorStop(1,'#ffefd9');
    c.save();c.shadowOffsetX=0;c.shadowOffsetY=4;c.shadowBlur=8;c.shadowColor='rgba(32,34,51,.58)';
    c.beginPath();for(const v of [nose,far,tail,fold,[-29,13],near])c.lineTo(...v);c.closePath();
    c.fillStyle='#665846';c.fill();c.lineWidth=1.55;c.strokeStyle='#524938b8';c.stroke();c.restore();
    facet(nose,far,tail,light);facet(nose,tail,fold,'#bda993');facet(nose,fold,[-29,13],'#f4c06c');
    facet(nose,[-29,13],near,light);facet(nose,[-23,21],near,'rgba(120,101,88,.16)');
    c.restore()
  }
  function paint(c,time){
    const f=(time%seconds)/seconds,phase=f*tau;
    c.drawImage(wall,1050,93);
    c.save();c.globalCompositeOperation='screen';
    halo(c,1620+55*cos(phase),137,376,.12+.06*sin(phase),'255,229,147');
    halo(c,1240,496,126,.20+.17*cos(2*phase));
    for(const [a,b,d,e] of motes){
      const pos=(f*(1+Math.floor(2*d))+b)%1;
      const x=910+a*1000+sin(phase+e*tau)*26-74*pos,y=486-410*pos+e*62;
      c.globalAlpha=(.38+.58*e)*sin(pos*Math.PI)**2;
      c.fillStyle='#ffe896';c.beginPath();c.arc(x,y,.85+1.8*d,0,tau);c.fill()
    }
    stars.forEach(([x,y],i)=>{const q=.5+.5*cos(phase*(i%3+2)-i*1.19);glint(c,x,y,5+q*12,.09+.9*q**3)});
    const p=clip((f-.025)/.84),t=p-.032*sin(p*tau);
    const fade=smooth(p/.055)*smooth((1-p)/.098);
    if(fade>0){
      let last=at(t-.158);
      for(let j=1;j<=36;j++){
        const k=j/36,next=at(t-.158*(1-k));
        c.beginPath();c.moveTo(...last);c.lineTo(...next);c.lineWidth=.8+1.8*k;
        c.strokeStyle='#ffe288';c.globalAlpha=fade*k*.85;c.stroke();last=next;
        if(j%3===0){const spread=(1-k)*23;glint(c,next[0]+spread*cos(j),next[1]+spread*sin(j+phase*7),3+3*k,k*fade)}
      }
      c.globalAlpha=fade;halo(c,last[0],last[1],48,.77);
    }
    c.restore();
    if(fade>0){c.save();c.globalAlpha=fade;plane(c,t);c.restore()}
    // Small sunlit leaves drift across the window, well away from the copy.
    for(let i=0;i<5;i++){
      const u=(f+i*.194)%1,x=2020-123*i-190*u+55*sin(tau*2*u+i),y=16+413*u+23*cos(tau*2*u+i);
      c.save();c.translate(x,y);c.rotate(.7+sin(phase*3+i)*1.25);
      c.globalAlpha=.87*sin(Math.PI*u);c.scale(.8+i*.09,.7*cos(phase*3+i));
      c.beginPath();c.moveTo(-15,0);c.quadraticCurveTo(0,-14,16,0);c.quadraticCurveTo(2,12,-15,0);
      c.fillStyle=i%2?'#bcbb30':'#92ac34';c.fill();
      c.strokeStyle='#f7dc73';c.lineWidth=1;c.beginPath();c.moveTo(-15,0);c.lineTo(14,0);c.stroke();c.restore()
    }
  }
  return paint
}
const hero=document.querySelector('#bt-home .astra-hero'),art=hero.querySelector('img'),layer=hero.querySelector('canvas'),control=hero.querySelector('button.flight'),shelf=document.querySelector('#bt-home .shelf');
const preference=matchMedia('(prefers-reduced-motion: reduce)');
let paused=preference.matches, visible=true, started=false, frame=null, last=null, elapsed=0, paint;
let initialized=false, readyToAnimate=false;
const context=layer.getContext('2d'),key='bantai.motion.v1';
if(!context)return;
try{if(localStorage.getItem(key)==='paused')paused=true}catch(e){}
let scale=1,ox=0,oy=0;
function fit(){
  // Map artwork coordinates through the original object-fit and object-position.
  const width=layer.clientWidth,height=layer.clientHeight;
  if(!width||!height)return;
  const ratio=Math.min(1.6,window.devicePixelRatio||1,1700/width);
  layer.width=Math.round(width*ratio);layer.height=Math.round(height*ratio);
  const [x,y]=getComputedStyle(art).objectPosition.split(' ').map(v=>parseFloat(v)/100);
  const zoom=Math.max(width/2061,height/763);
  scale=ratio*zoom;ox=ratio*(width-2061*zoom)*x;oy=ratio*(height-763*zoom)*y;
  if(started)draw();
}
function draw(){
  context.resetTransform();context.clearRect(0,0,layer.width,layer.height);
  context.setTransform(scale,0,0,scale,ox,oy);
  paint(context,elapsed/1000);
}
function tick(now){
  if(last==null)last=now;
  if(now-last>=32){elapsed+=Math.min(80,now-last);last=now;draw()}
  frame=requestAnimationFrame(tick)
}
function refresh(){
  if(frame!==null){cancelAnimationFrame(frame);frame=null}last=null;
  control.dataset.mode=paused?'paused':'playing';
  control.querySelector('span').textContent=paused?'動きを再生':'動きを止める';
  document.documentElement.classList.toggle('moving',!paused);
  if(paused||document.hidden||!visible||!readyToAnimate)return;
  if(!paint){
    paint=createFlight(art,(w,h)=>{const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;return canvas});
    fit();
  }
  if(!started){started=true;draw()}
  frame=requestAnimationFrame(tick)
}
function setup(){
  if(!art.naturalWidth||initialized)return;
  initialized=true;
  control.hidden=false;
  control.addEventListener('click',()=>{paused=!paused;try{localStorage.setItem(key,paused?'paused':'play')}catch(e){}refresh()});
  if(preference.addEventListener)preference.addEventListener('change',event=>{if(event.matches){paused=true;refresh()}});
  window.addEventListener('resize',fit,{passive:true});
  if('ResizeObserver' in window)new ResizeObserver(fit).observe(layer);
  document.addEventListener('visibilitychange',refresh);
  if('IntersectionObserver' in window){
    const sceneObserver=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;refresh()});
    sceneObserver.observe(layer);
    const bookObserver=new IntersectionObserver(([entry])=>{if(entry.isIntersecting){if(!paused)shelf.classList.add('arrived');bookObserver.disconnect()}});
    bookObserver.observe(shelf)
  }
  // Prioritize static artwork and initial content. Prepare the moving layer only
  // after the page has loaded and the browser has had a rendering opportunity.
  const schedule=()=>requestAnimationFrame(()=>requestAnimationFrame(()=>{
    const begin=()=>{readyToAnimate=true;refresh()};
    if('requestIdleCallback' in window)window.requestIdleCallback(begin,{timeout:1200});
    else setTimeout(begin,200);
  }));
  if(document.readyState==='complete')schedule();
  else window.addEventListener('load',schedule,{once:true});
  refresh()
}
if(art.complete)setup();else art.addEventListener('load',setup,{once:true});
})();