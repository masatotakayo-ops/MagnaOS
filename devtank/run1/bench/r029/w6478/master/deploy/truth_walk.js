// node walk.js <base-url>   env: USER_A, USER_B, PW (live: signs in; no PW: harness, one person)
// Walks every window, panel, and mode as a person, and reads ONLY what is painted.
const {chromium}=require('playwright'); const BASE=process.argv[2]||process.env.BASE, {PW,SHOTS}=process.env;
// words and numbers that exist only in the mockup's sample data
const SAMPLE=/Mei\b|Fabline|WO-2\d{3}|Line [234]\b|93\.0%|96\.4%|78\.4%|214 days|Hana\b|Kestrel|[Ss]older|[Rr]eflow|[Oo]ven zone|payables|board brief|mei-macbook|AOI\b|92 ?settings|[Ll]ine [Yy]ield|yield drop|yield recovery/;   // "yield-analyst" is a configured agent the server itself names
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,220)+')':'')); };
const errs=[];
const painted=(p,root)=>p.evaluate(root=>{ const out=[]; for(const R of document.querySelectorAll(root)){
  const W=document.createTreeWalker(R,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT); let n=R;
  const shown=e=>e.checkVisibility({opacityProperty:true,visibilityProperty:true})&&parseFloat(getComputedStyle(e).fontSize)>0&&e.getClientRects().length;
  while(n){ if(n.nodeType===3){ const e=n.parentElement, t=n.nodeValue.replace(/\s+/g,' ').trim(); if(t&&!/^(SCRIPT|STYLE|OPTION|TEMPLATE|title|desc)$/i.test(e.tagName)&&shown(e)) out.push(t); }
   else if(shown(n)){ if(/^(INPUT|TEXTAREA)$/.test(n.tagName)&&(n.value||n.placeholder)) out.push(n.value||n.placeholder); if(n.tagName==='SELECT'&&n.selectedOptions[0]) out.push(n.selectedOptions[0].textContent); }
   n=W.nextNode(); } } return out; },root);
const NOTE='Not connected yet';
const after=(p,sel)=>p.evaluate(s=>{ const e=document.querySelector(s); return e?getComputedStyle(e,'::after').content:''; },sel);
const closeAll=async p=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(550); };
const open=async(p,id)=>{ await p.evaluate(id=>window.AURORA_OPEN(id),id); await p.waitForTimeout(id==='settings'||/people|groups|agents|meetings|huddles/.test(id)?1200:450); };
const LIVE=['ask','work','decide','ledger','people','groups','agents','meetings','settings','inbox','calendar','files'];
async function enter(b,user){ const p=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); p.setDefaultTimeout(20000);
 p.on('pageerror',e=>errs.push(String(e).slice(0,200)));
 await p.goto(BASE+'/');
 if(PW){ await p.fill('[name=username]',user); await p.fill('[name=password]',PW); await Promise.all([p.waitForNavigation(), p.click('button')]); }
 await p.waitForSelector('#wkB',{state:'attached'}); await p.waitForTimeout(800); if(await p.locator('#enter').isVisible()) await p.click('#enter'); await p.waitForSelector('#aur-home [data-home], #widgets .wg',{state:'attached'}); await p.waitForTimeout(1500); await closeAll(p); return p; }
const home=p=>p.evaluate(()=>Object.fromEntries([...document.querySelectorAll('#aur-home [data-home]')].map(e=>[e.dataset.home,(e.querySelector('b')||e).textContent])));
const post=(p,path,body)=>p.evaluate(async([u,b])=>{ const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return [r.status,await r.json()]; },[path,body]);
(async()=>{ const b=await chromium.launch(); const p=await enter(b,process.env.USER_A);
 const all=new Set(), bad=[]; const take=async(where,root='body')=>{ const t=await painted(p,root); for(const s of t){ all.add(s); if(SAMPLE.test(s)) bad.push(where+': '+s.slice(0,50)); } return t; };
 await take('home'); if(SHOTS) await p.screenshot({path:SHOTS+'/home.png'});
 /* 1: every window */
 const ids=await p.evaluate(()=>window.AURORA_APPS()); let dead=0, live=0; const neither=[];
 for(const id of ids){ await closeAll(p); await open(p,id); const sel='.win[data-id="'+id+'"] .wc';
  if(!await p.$(sel)){ await take('window '+id); continue; }
  const t=await take('window '+id,'.win'), drawn=await p.$(sel+' [data-live]'), note=(await after(p,sel)).includes(NOTE);
  if(drawn) live++; else if(note) dead++; else neither.push(id+' '+t.join(' ').slice(0,60)); }
 ok('all '+ids.length+' apps opened: each window is drawn by AURORA or says it is not connected', !neither.length&&live>=LIVE.length-1, live+' drawn, '+dead+' say not connected; '+neither.slice(0,4).join(' | '));
 ok('the live screens are drawn from the service', await (async()=>{ for(const id of LIVE){ await closeAll(p); await open(p,id); if(!await p.$('.win[data-id="'+id+'"] .wc [data-live]')) { console.log('## not drawn: '+id); return false; } } return true; })());
 /* 2: the side list, the panels, and Simple mode */
 await closeAll(p); await open(p,'work'); const nav=await p.$$eval('.au-it',l=>l.map(e=>e.dataset.au));
 for(const k of nav){ const it=p.locator('.win.front .au-it[data-au="'+k+'"]').first(); if(await it.count()&&await it.isVisible()){ await it.click(); await p.waitForTimeout(600); await take('side '+k); } }
 await closeAll(p);
 for(const [name,sel] of [['bell','#bellB'],['search','#openCmd'],['widgets','#addW'],['chat bar','#cbar']]){ if(await p.locator(sel).isVisible()){ await p.click(sel).catch(()=>{}); await p.waitForTimeout(800); await take(name); await p.keyboard.press('Escape'); await p.waitForTimeout(500); await closeAll(p); } }
 await p.keyboard.press('Control+k'); await p.waitForTimeout(600); await take('command bar'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
 await p.click('#modeB').catch(()=>{}); await p.waitForTimeout(2000); await take('simple mode'); if(SHOTS) await p.screenshot({path:SHOTS+'/simple.png'}); await p.click('#modeB').catch(()=>{}); await p.waitForTimeout(1500); await closeAll(p);
 ok('no mockup sample word or number is painted anywhere', !bad.length, bad.length+' hits: '+[...new Set(bad)].slice(0,6).join(' | ')); console.log('## distinct painted strings: '+all.size+'; surfaces with hits: '+new Set(bad.map(x=>x.split(':')[0])).size);
 /* 3: change data in the service, the screens follow */
 const h0=await home(p); const word='zq7'+Date.now().toString(36);
 const [st]=await post(p,'/say',{text:'what is the '+word+' count'}); await p.waitForTimeout(6000); const h1=await home(p);
 ok('a new job in the service moves the home widgets', st===200&&+h1.jobs===+h0.jobs+1&&+h1.entries>+h0.entries, JSON.stringify([st,h0,h1]));
 await open(p,'work'); await p.waitForTimeout(3000); ok('and shows on Work', (await painted(p,'.win')).join(' ').includes(word));
 await closeAll(p); await open(p,'settings'); const warn='[data-aset-key="aur.warn"]';
 const old=await p.inputValue(warn).catch(()=>null), want=old==='65'?'70':'65';
 const [s2,o2]=await post(p,'/settings',{key:'aur.warn',value:+want}); await p.waitForTimeout(5000);
 ok('a setting changed in the service shows in the open Settings window', s2===200&&await p.inputValue(warn).catch(()=>'')===want, JSON.stringify([old,want,s2,o2]));
 if(SHOTS) await p.screenshot({path:SHOTS+'/settings.png'});
 /* 3b: the Ask window and Simple mode are real inputs */
 await p.reload(); await p.waitForSelector('#wkB',{state:'attached'}); await p.waitForTimeout(1500); if(await p.locator('#enter').isVisible()) await p.click('#enter'); await p.waitForTimeout(2000); await closeAll(p);
 await open(p,'work'); await p.click('.win.front .au-it[data-au="ask"]'); await p.waitForTimeout(1500); const w2=word+'ask'; const box=p.locator('.win.front .wc > .aw .chatf input');
 await box.fill('what is '+w2).catch(e=>console.log('## '+e.message.slice(0,300))); await box.press('Enter').catch(()=>{}); await p.waitForTimeout(6000);
 const at=(await painted(p,'.win.front')).join(' ');
 ok('a question typed in the Ask window comes back from the service there', at.includes(w2)&&/STAND-IN|Stand-in/.test(at), at.slice(0,160));
 await closeAll(p); await p.click('#modeB'); await p.waitForTimeout(2000); const w3=word+'simple'; await p.fill('#askIn','what is '+w3).catch(e=>console.log('## '+e.message.slice(0,80))); await p.press('#askIn','Enter').catch(()=>{}); await p.waitForTimeout(5000);
 ok('a question typed in Simple mode becomes a job', (await p.evaluate(async()=>(await (await fetch('/board')).text()))).includes(w3)); await p.click('#modeB'); await p.waitForTimeout(1500);
 /* 4: another person sees their own numbers */
 if(process.env.USER_B){ const q=await enter(b,process.env.USER_B); await q.waitForTimeout(2500); const hb=await home(q);
  await open(q,'work'); await q.waitForTimeout(2500); const t=(await painted(q,'body')).join(' ');
  const own=await q.evaluate(async()=>{ const B=await (await fetch('/board')).json(); return {jobs:String(B.jobs.length),entries:String(B.total),desk:B.desktop}; });
  ok('a person on another desktop sees their own numbers and not this job', !t.includes(word)&&hb.jobs===own.jobs&&hb.entries===own.entries, JSON.stringify([own,hb])); await q.context().close(); }
 /* 5: take the service away: nothing is left to show */
 await closeAll(p); await p.context().route(/\/(board|state|settings|team|meetings)(\?|$)/,r=>r.abort()); await p.waitForTimeout(5000);
 const h2=await home(p); ok('reads blocked: the home widgets say so and show no number', Object.keys(h2).join()==='down', JSON.stringify(h2));
 await open(p,'settings'); await p.waitForTimeout(3000); const s=(await painted(p,'.win[data-id="settings"] .wc')).join(' ');
 ok('reads blocked: Settings shows no row', s.includes('cannot be reached')&&!await p.$(warn), s.slice(0,120));
 ok('no page errors', !errs.length, errs.join(' | ')); await b.close(); console.log(fails+' failed'); process.exit(fails?1:0); })().catch(e=>{ console.log('FAIL crashed '+e.message.slice(0,400)); process.exit(1); });
