// node local.js: the three windows against harness.py (no Docker). Fast check of the screen code.
const {chromium}=require('playwright'), cp=require('child_process'), fs=require('fs'), os=require('os'), path=require('path');
const data=fs.mkdtempSync(path.join(os.tmpdir(),'pl-')), PORT=19311, url='http://127.0.0.1:'+PORT;
const srv=cp.spawn('python3',['-B',__dirname+'/harness.py',(process.env.TREE||__dirname+'/master'),PORT,data],{stdio:['ignore','inherit','inherit']});
const day=new Date(Date.now()+864e5).toISOString().slice(0,10); let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,200)+')':'')); };
const drop=(sub,name,v)=>cp.execSync(`python3 -B -m aurora_slice.places ${data} ${sub} ${name}`,{cwd:(process.env.TREE||__dirname+'/master'),input:JSON.stringify(v)});
(async()=>{ await new Promise(r=>setTimeout(r,2500)); const b=await chromium.launch(), p=await (await b.newContext({viewport:{width:1440,height:900},timezoneId:'UTC'})).newPage(); const errs=[];
 p.on('pageerror',e=>errs.push(String(e).slice(0,200)));
 drop('lena','mail.json',[{source:'outlook',from:'a@x',subject:'zq7 mail',body:'ok? <img src=x onerror=alert(1)>',at:day+'T08:00:00Z'}]);
 drop('ada','calendar.json',{name:'Ada',desktops:['plant'],events:[{title:'salary',start:day+'T09:00:00Z',end:day+'T11:00:00Z'}]});
 await p.goto(url+'/?noboot'); await p.click('#enter'); await p.waitForTimeout(1500);
 const show=async app=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(600); await p.keyboard.press('Escape');
  await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(1500); };
 const text=()=>p.evaluate(()=>[...document.querySelectorAll('.win')].pop().innerText.replace(/\s+/g,' '));
 await show('inbox'); let t=await text(); ok('inbox', t.includes('zq7 mail')&&t.includes('<img'), t);
 await show('calendar'); const R='.win [data-pl="calendar"] '; await p.check(R+'[data-pl-who] >> nth=0'); await p.fill(R+'[data-pl-title]','Review'); await p.fill(R+'[data-pl-day]',day); await p.fill(R+'[data-pl-min]','60');
 await p.click(R+'[data-pl-find]'); await p.waitForSelector(R+'[data-pl-book]'); const first=await p.getAttribute(R+'[data-pl-book] >> nth=0','data-pl-book');
 ok('find', first.startsWith(String(Date.parse(day+'T11:00:00Z')/1000)), first); await p.click(R+'[data-pl-book] >> nth=0'); await p.waitForTimeout(1500); t=await text(); ok('book', t.includes('Review')&&t.includes('Booked.')&&!t.includes('salary'), t);
 await show('files'); const F='.win [data-pl="files"] '; await p.waitForSelector(F+'[data-pl-name]'); await p.fill(F+'[data-pl-name]','h.txt'); await p.fill(F+'[data-pl-content]','zq7 held'); await p.click(F+'[data-pl-save]'); await p.waitForTimeout(1500);
 t=await text(); ok('save', t.includes('h.txt'), t); await p.click(F+'[data-pl-path="h.txt"]'); await p.waitForTimeout(1200); t=await text(); ok('open', t.includes('zq7 held'), t);
 await show('inbox'); await show('inbox'); t=await text(); ok('reopened window is filled again', t.includes('zq7 mail'), t);
 await p.screenshot({path:__dirname+'/files_local.png'});
 await show('calendar'); srv.kill('SIGSTOP'); await p.waitForTimeout(12000);      // a hung service: it neither answers nor refuses
 ok('hung service: no old row stays', !!(await p.$('.win [data-pl="calendar"] [data-pl-down]'))&&!(await p.$('.win [data-pl="calendar"] [data-pl-item]')), await text()); srv.kill('SIGCONT'); await p.waitForTimeout(4000);
 srv.kill(); for(const app of ['inbox','calendar','files']){ await show(app); await p.waitForTimeout(2500); ok(app+' down', !!(await p.$(`.win [data-pl="${app}"] [data-pl-down]`))&&!(await p.$(`.win [data-pl="${app}"] [data-pl-item]`)), await text()); }
 ok('no page errors', !errs.length, errs.join('|')); await b.close(); console.log(fails+' failed'); })().catch(e=>{ console.log('FAIL crashed '+e.message.slice(0,400)); srv.kill(); process.exit(1); });
