// node screens3_check.js <url> <password>: Inbox, Calendar, and Files on the served page, run by deploy/screens3.sh.
// Every claim is compared with a read from the same browser. Plants break the page in the browser only.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {execFileSync}=require('child_process');
const path=require('path');
const [url,PW,SHOTS]=process.argv.slice(2);
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const SAMPLE=/Kenji|Team lunch|Close calendar|Oven 2|conversation_|Summary by Inbox agent|Dec 21 to 25|reading-list/i;
const P=process.env.PROJECT, D=__dirname;
const inSlice=sh=>execFileSync('docker',['compose','-p',P,'-f',path.join(D,'compose.yaml'),'--env-file',path.join(D,'.env'),'exec','-T','slice','sh','-c',sh]);
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,240)+')':'')); };

async function page(b,user,plant){
 const c=await b.newContext({viewport:{width:1280,height:800}}); const p=await c.newPage(); const errors=[], outside=[];
 p.on('pageerror',e=>errors.push(String(e))); p.on('console',m=>{ if(m.type()==='error') errors.push(m.text()+' '+(m.location().url||'')); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith(url)&&!/^(data|blob):/.test(u)) outside.push(u); });
 if(plant) await p.route(url+'/?noboot',async rt=>{ const r=await rt.fetch(); let t=await r.text(); if(t.includes(plant[0])){ p.planted=true; t=t.replace(plant[0],plant[1]); } await rt.fulfill({response:r,body:t}); });
 await p.goto(url+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 errors.length=0; await Promise.all([p.waitForNavigation(),p.click('button')]);
 await p.goto(url+'/?noboot'+(user==='ada'?'&desktop=plant':'')); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1800);
 return {c,p,errors,outside};
}
const get=(p,u)=>p.evaluate(u=>fetch(u).then(async r=>({code:r.status,body:await r.json()})),u);
const show=async(p,app)=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(600);
 await p.keyboard.press('Escape'); await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(1500); };
const rows=(p,n)=>p.evaluate(n=>[...document.querySelectorAll(`.win [data-scr="${n}"] [data-scr-row]`)].map(e=>e.dataset.source+':'+e.dataset.scrRow),n);
const text=(p,n)=>p.evaluate(n=>{ const e=document.querySelector(`.win [data-scr="${n}"]`); return e?e.innerText.replace(/\s+/g,' '):''; },n);
const until=async(p,fn,secs=40)=>{ const t=Date.now(); for(;;){ const v=await fn().catch(()=>false); if(v||Date.now()-t>secs*1000) return v; await p.waitForTimeout(700); } };
const server=async(p,n)=>(await get(p,'/screen/'+n)).body.rows.map(r=>r.source+':'+r.id);
const same=(p,n)=>until(p,async()=>JSON.stringify(await rows(p,n))===JSON.stringify(await server(p,n)),20);
const say=async(p,t)=>{ await p.keyboard.press('Control+k'); await p.fill('#cmdIn',t); await p.press('#cmdIn','Enter'); };
const holds=async p=>(await get(p,'/board')).body.decide.map(d=>d.id);
const approve=(p,id)=>p.evaluate(i=>window.SLICE.approve(i),id);

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 const ada=await page(b,'ada'); await ada.p.waitForTimeout(3000);
 for(const id of await holds(ada.p)) await approve(ada.p,id);          // the desktop's Buzz group
 await ada.c.close();
 const {p,errors,outside}=await page(b,'lena');

 await show(p,'inbox'); const jobsBefore=(await get(p,'/board')).body.jobs.length;
 await say(p,STORY); await until(p,async()=>(await holds(p)).length===1); await show(p,'inbox');
 const first=(await holds(p))[0];
 ok('a hold made by Ask shows in Inbox under the id Decide has', await until(p,async()=>(await rows(p,'inbox')).includes('decide:'+first)), first+' '+JSON.stringify(await rows(p,'inbox')));
 await approve(p,first); await until(p,async()=>(await holds(p)).length===1&&(await holds(p))[0]!==first); const second=(await holds(p))[0];
 ok('approved in Decide, it leaves Inbox and the send takes its place, with no reload', await until(p,async()=>{ const r=await rows(p,'inbox'); return !r.includes('decide:'+first)&&r.includes('decide:'+second); }), JSON.stringify(await rows(p,'inbox')));
 await approve(p,second);
 ok('the approved post shows as a Buzz row and no hold is left', await until(p,async()=>{ const r=await rows(p,'inbox'); return r.some(x=>x.startsWith('buzz:'))&&!r.some(x=>x.startsWith('decide:')); }), JSON.stringify(await rows(p,'inbox')));
 await say(p,'What is slipping today?');
 await until(p,async()=>(await server(p,'inbox')).some(x=>x.startsWith('ask:'))&&(await get(p,'/board')).body.jobs.at(-1).state==='done'); await show(p,'inbox');
 ok('an answered question shows in Inbox, rows equal the read', !!(await same(p,'inbox'))&&(await rows(p,'inbox')).some(x=>x.startsWith('ask:')), JSON.stringify(await rows(p,'inbox')));

 await show(p,'calendar'); const cal=(await get(p,'/screen/calendar')).body.rows;
 const board=(await get(p,'/state')).body.events.filter(e=>e.type==='meeting.join');
 ok('Calendar rows are the Ledger joins of this desktop (real LiveKit joins)', cal.length===2&&board.length===2&&cal.every(r=>r.title.startsWith('plant-'))&&!!(await same(p,'calendar')), cal.map(r=>r.title).join(' '));

 await show(p,'files');
 ok('Files lists the folders on the server', !!(await same(p,'files'))&&JSON.stringify(await rows(p,'files'))==='["folder:line3"]', JSON.stringify(await rows(p,'files')));
 await p.click('.win [data-scr-dir="line3"]'); await until(p,async()=>(await rows(p,'files')).includes('folder:line3/a.csv'),20);
 ok('a folder opens; the hidden file and the dangling link are not listed', JSON.stringify(await rows(p,'files'))==='["folder:line3/a.csv"]', JSON.stringify(await rows(p,'files')));
 inSlice('echo more > /data/plant/files/line3/later.csv');
 ok('a file written after the window opened appears with no reload', await until(p,async()=>(await rows(p,'files')).includes('folder:line3/later.csv'),20), JSON.stringify(await rows(p,'files')));

 let all='', fonts=new Set(), wide=[];
 for(const n of ['inbox','calendar','files']){ await show(p,n); await same(p,n); const t=await text(p,n); all+=' '+n+': '+t;
  (await p.evaluate(n=>[...document.querySelectorAll(`.win [data-scr="${n}"] *`)].map(e=>{ const s=getComputedStyle(e); return s.fontFamily.split(',')[0].replace(/["']/g,'')+' '+s.fontWeight; }),n)).forEach(f=>fonts.add(f));
  if(SHOTS) await p.screenshot({path:SHOTS+'/'+n+'.png'}); }
 ok('no mockup sample on the three screens', !SAMPLE.test(all), (all.match(SAMPLE)||[''])[0]);
 ok('Inter 500 and 600 and DM Mono only', [...fonts].every(f=>/^Inter (500|600)$|^DM Mono (400|500)$/.test(f)), [...fonts].join(', '));
 ok('no em dash and no slash in the screens', !/\u2014|[A-Za-z]\/[A-Za-z]/.test(all), (all.match(/.{0,20}(\u2014|[A-Za-z]\/[A-Za-z]).{0,20}/)||[''])[0]);
 await p.setViewportSize({width:390,height:844});
 for(const n of ['inbox','calendar','files']){ await show(p,n); const o=await p.evaluate(n=>{ const e=document.querySelector(`.win [data-scr="${n}"]`); if(!e) return 'absent'; const r=e.getBoundingClientRect(); return e.scrollWidth>e.clientWidth+1||r.right>innerWidth+1?Math.round(e.scrollWidth)+' in '+e.clientWidth:''; },n); if(o) wide.push(n+' '+o); }
 ok('no sideways overflow at 390 by 844', !wide.length, wide.join(', '));
 await p.setViewportSize({width:1280,height:800});
 ok('no console errors and no outside request', !errors.length&&!outside.length, errors.concat(outside).slice(0,3).join(' | '));

 await show(p,'inbox'); await p.route('**/screen/**',r=>r.abort());
 ok('service gone: the window says so and keeps no row', await until(p,async()=>(await text(p,'inbox')).includes('cannot be reached')&&!(await rows(p,'inbox')).length,15), await text(p,'inbox'));
 await p.unroute('**/screen/**');
 ok('service back: the rows return', await until(p,async()=>(await rows(p,'inbox')).length>0,15));

 const r1=await get(p,'/screen/files?path=..'), r2=await get(p,'/screen/inbox?desktop=finance'), r3=await get(p,'/screen/nothing');
 ok('lena: a path out of the folder is refused with its reason', r1.code===409&&/relative and inside/.test(r1.body.error), r1.code+' '+r1.body.error);
 ok('lena: the finance desktop is refused with its reason', r2.code===403&&/no such desktop/.test(r2.body.error), r2.code+' '+r2.body.error);
 ok('an unknown screen is 404', r3.code===404, r3.code);
 const anon=await (await b.newContext()).newPage(); const a=await anon.request.get(url+'/screen/inbox');
 ok('no sign-in: 401', a.status()===401, a.status()+' '+(await a.text()));
 const pete=await page(b,'pete'); const pr=[]; for(const n of ['inbox','calendar','files']) pr.push(...(await get(pete.p,'/screen/'+n)).body.rows.map(r=>r.title));
 const own=(await get(pete.p,'/board')).body.decide.map(d=>d.title);
 ok('pete sees his own join and holds, and no plant row', pr.some(t=>t.startsWith('finance-'))&&pr.every(t=>t.startsWith('finance-')||own.includes(t))&&!/plant|line3|SolderCo/i.test(pr.join(' ')), pr.join(' | ')); await pete.c.close();
 ok('the jobs made here are the only jobs: screen reads start none', (await get(p,'/board')).body.jobs.length===jobsBefore+2);

 const q=await page(b,'lena',['for(const n of Object.keys(TITLE)){','for(const n of []){']); await show(q.p,'inbox');
 const seen=await q.p.evaluate(()=>document.body.innerText);
 ok('PLANT windows left on the mockup: samples show, so the sample check would be red', !!q.p.planted&&SAMPLE.test(seen), (seen.match(SAMPLE)||['none'])[0]);
 const s=await page(b,'lena',['if(was!==JSON.stringify','if(!LAST[n+"once"]&&(LAST[n+"once"]=1)&&was!==JSON.stringify']); await show(s.p,'files'); await s.p.waitForTimeout(2000);
 inSlice('echo x > /data/plant/files/unseen.csv'); await s.p.waitForTimeout(6000);
 ok('PLANT window drawn once: a new file does not show, so the reread check would be red', !!s.p.planted&&!(await rows(s.p,'files')).includes('folder:unseen.csv')&&(await server(s.p,'files')).includes('folder:unseen.csv'), JSON.stringify(await rows(s.p,'files')));
 console.log('screens3: '+fails+' failed'); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  '+e.stack.slice(0,600)); process.exit(1); });
