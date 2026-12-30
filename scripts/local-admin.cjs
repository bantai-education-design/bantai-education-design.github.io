// Local-only viewer. The archived HTML never enters the published working tree.
'use strict';
const {execFileSync,spawn}=require('node:child_process');
const {randomBytes}=require('node:crypto');
const http=require('node:http');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const archive='b031a7a6086b6276d997fa04167b6b94adc395cf';
const host='127.0.0.1';
const token=randomBytes(32).toString('hex');
const types={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',webp:'image/webp',jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',svg:'image/svg+xml',woff2:'font/woff2',csv:'text/csv',ico:'image/x-icon',gif:'image/gif'};
function git(...args){
  return execFileSync('git',args,{cwd:root,stdio:['ignore','pipe','pipe'],maxBuffer:64*1024*1024});
}
try {git('cat-file','-e',archive+':admin/index.html');}
catch {git('fetch','--no-tags','origin',archive);}
const check=process.argv.includes('--check');
const server=http.createServer((req,res)=>{
  res.setHeader('Cache-Control','no-store');
  res.setHeader('Referrer-Policy','no-referrer');
  res.setHeader('X-Frame-Options','DENY');
  res.setHeader('X-Content-Type-Options','nosniff');
  const deny=()=>{res.writeHead(404);res.end();};
  if(req.method!=='GET'||req.headers.host!==host+':'+server.address().port)return deny();
  if(req.url==='/start/'+token){
    res.writeHead(303,{'Location':'/admin/','Set-Cookie':'bt'+server.address().port+'='+token+'; HttpOnly; SameSite=Strict; Path=/'});
    return res.end();
  }
  if(!(req.headers.cookie||'').split('; ').includes('bt'+server.address().port+'='+token))return deny();
  try{
    const file=decodeURIComponent(new URL(req.url,'http://'+host).pathname).slice(1).replace(/\/$/,'/index.html')||'index.html';
    if(file.includes('..')||file.includes('\\')||file.includes(':')||file.startsWith('/'))return deny();
    const archived=/^(admin|tools\/university-database\/tokyo\/photo-admin)\//.test(file);
    if(!archived&&!/^(assets\/|tools\/university-database\/|data\/|index\.html$)/.test(file))return deny();
    const ext=path.extname(file).slice(1).toLowerCase();
    if(!Object.hasOwn(types,ext))return deny();
    const body=git('show',(archived?archive:'HEAD')+':'+file);
    res.writeHead(200,{'Content-Type':types[ext]});
    res.end(body);
  }catch{deny();}
});
server.listen(0,host,async()=>{
  const base='http://'+host+':'+server.address().port;
  const start=base+'/start/'+token;
  if(!check){
    console.log('管理画面を開くには、この端末で次のURLを開いてください。URLは共有しないでください。終了は Ctrl+C。\n'+start);
    if(process.platform==='win32')spawn('explorer.exe',[start],{stdio:'ignore'}).on('error',()=>{});
    return;
  }
  try{
    const entry=await fetch(start,{redirect:'manual'});
    assert.equal(entry.status,303);
    const cookie=entry.headers.get('set-cookie').split(';')[0];
    for(const p of ['/admin/','/admin/review-editor.html','/admin/center/','/tools/university-database/tokyo/photo-admin/','/tools/university-database/tokyo/photo-register/']){
      assert.equal((await fetch(base+p)).status,404);
      const r=await fetch(base+p,{headers:{cookie}});
      assert.equal(r.status,200,p);
      assert.match(await r.text(),/<html/i);
    }
    assert.equal((await fetch(base+'/scripts/local-admin.cjs',{headers:{cookie}})).status,404);
    console.log('Local admin checks passed');
  }finally{server.close();}
});
