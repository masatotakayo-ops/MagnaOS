// Inbox, Calendar, and Files on the running seeded stack. env PROJECT, DEPLOY, PW, SHOTS.
const L=require('./places_lib'); const {ok,api,until,show,winText,compose}=L;
const BOSS=process.env.BOSS||'ada';   // the admin of Plant: 'ada' on the seeded realm, the Owner on a wizard-built one
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
const drop=(sub,name,v)=>compose(`exec -T slice python -m aurora_slice.places /data ${sub} ${name}`,JSON.stringify(v));
const inslice=code=>compose('exec -T slice python -',code).trim();
const items=(p,app,src)=>p.$$eval(`.win [data-pl="${app}"] [data-pl-item${src?`="${src}"`:''}]`,l=>l.map(e=>e.innerText.replace(/\s+/g,' ')));
const day=new Date(Date.now()+864e5).toISOString().slice(0,10);
(async()=>{ const b=await L.start(), ada=await L.signIn(b,BOSS,'plant'), lena=await L.signIn(b,'lena','plant');
 // Inbox: a held decision, then the real Buzz message it releases
 await show(lena,'inbox');
 ok('empty stack: mail and chat connectors say not connected', (await winText(lena)).includes('Mail connector: stand-in, not connected'));
 const approve=async()=>{ const [,s]=await api(ada,'/state?desktop=plant'); for(const id of s.open) await api(ada,'/decide',{desktop:'plant',id,decision:'approve'}); return s.open.length; };
 if(process.env.USED) await approve();   // an earlier stage set the group up: decide whatever still waits
 else { await until(ada,async()=>(await api(ada,'/state?desktop=plant'))[1].open.length>0); ok('the Plant group set-up is approved by an admin', (await approve())>0); }
 await api(lena,'/say',{desktop:'plant',text:STORY});
 await show(lena,'inbox');
 const held=await until(lena,async()=>(await items(lena,'inbox','decide')).length&&(await items(lena,'inbox','decide')));
 ok('Inbox shows what waits for a decision', !!held, held&&held[0]);
 await until(ada,async()=>{ await approve(); return (await api(ada,'/state?desktop=plant'))[1].sent>0; },60);
 await show(lena,'inbox');     // the mockup moves the window to Work when a decision is made
 const buzz=await until(lena,async()=>(await items(lena,'inbox','buzz')).length&&(await items(lena,'inbox','buzz')),40);
 ok('after the yes, the Buzz message is in the Inbox', !!buzz, buzz?buzz[0]:(await winText(lena)).slice(-400)+' | pl='+!!(await lena.$('.win [data-pl="inbox"]')));
 const relay=inslice(`import json,sys;sys.path.insert(0,'/app')\nfrom aurora_slice import buzz_live\nb=buzz_live.LiveBuzz(namespace='plant')\nc,o=b.post('/query',[{'#h':[b.channel(json.load(open('/app/aurora_slice/config/story.json'))['group'].lower().replace(' ','-'))],'kinds':[9],'limit':50}],'lena')\nprint(json.dumps([c,o]))`);
 const [,inbox]=await api(lena,'/inbox?desktop=plant'); const ids=inbox.items.filter(m=>m.source==='buzz').map(m=>m.id);
 ok('second path: the relay holds the same event ids', ids.length>0&&ids.every(i=>relay.includes(i)), ids.length+' ids, relay '+relay.slice(0,60));
 drop('lena','mail.json',[{source:'outlook',from:'buyer@acme.test',subject:'zq7 lena mail',body:'Ship on Monday? <img src=x onerror=alert(1)>',at:day+'T08:00:00Z'}]);
 drop(BOSS,'mail.json',[{source:'gmail',from:'x@acme.test',subject:'zq7 ada private',body:'b',at:day+'T08:00:00Z'}]);
 const mail=await until(lena,async()=>(await items(lena,'inbox','outlook')).length&&(await items(lena,'inbox','outlook')),12);
 ok('a connector file shows as a stand-in item, its markup as text', !!mail&&mail[0].includes('(stand-in)')&&mail[0].includes('<img'), mail&&mail[0]);
 ok('another person\'s mail is not there', !(await winText(lena)).includes('ada private'));
 if(process.env.SHOTS) await lena.screenshot({path:process.env.SHOTS+'/inbox.png'});
 // Calendar
 drop(BOSS,'calendar.json',{name:'Ada Staging',desktops:['plant'],events:[{title:'zq7 salary talk',start:day+'T09:00:00Z',end:day+'T11:00:00Z'}]});
 await show(lena,'calendar'); let t=await winText(lena);
 ok('another person shows only as busy', t.includes('Busy')&&!t.includes('salary'));
 const root='.win [data-pl="calendar"] ';
 await lena.check(root+'[data-pl-who] >> nth=0'); await lena.fill(root+'[data-pl-title]','Rerun review'); await lena.fill(root+'[data-pl-day]',day); await lena.fill(root+'[data-pl-min]','60');
 await lena.click(root+'[data-pl-find]'); await lena.waitForSelector(root+'[data-pl-book]',{timeout:10000}).catch(async()=>{ console.log('  .. '+(await winText(lena)).slice(-500)); if(process.env.SHOTS) await lena.screenshot({path:process.env.SHOTS+'/fail.png'}); throw new Error('no slots'); });
 const first=await lena.getAttribute(root+'[data-pl-book] >> nth=0','data-pl-book');
 ok('find a time starts after the busy span', first.startsWith(String(Date.parse(day+'T11:00:00Z')/1000)), first);
 await lena.click(root+'[data-pl-book] >> nth=0');
 const booked=await until(lena,async()=>(await items(lena,'calendar','aurora')).length&&(await items(lena,'calendar','aurora')),12);
 ok('the booking is on the calendar', !!booked&&booked[0].includes('Rerun review'), booked&&booked[0]);
 const [,st]=await api(lena,'/state?desktop=plant'); const ev=st.events.filter(e=>e.type==='admin.action'&&e.data.cat==='calendar');
 ok('second path: one signed Ledger entry for the booking', ev.length===1&&st.chain_ok, ev.length&&'seq '+ev[0].seq+' by '+ev[0].actor);
 const s=Date.parse(day+'T10:00:00Z')/1000, [code,why]=await api(lena,'/calendar',{desktop:'plant',title:'clash',people:[],start:s,end:s+7200});
 ok('a booking over a busy time is refused', code===409, code+' '+why.error);
 if(process.env.SHOTS) await lena.screenshot({path:process.env.SHOTS+'/calendar.png'});
 // Files
 await show(lena,'files'); const F='.win [data-pl="files"] ';
 await lena.waitForSelector(F+'[data-pl-name]'); await lena.fill(F+'[data-pl-name]','handover.txt'); await lena.fill(F+'[data-pl-content]','zq7 oven held'); await lena.click(F+'[data-pl-save]');
 const row=await until(lena,async()=>(await items(lena,'files','file')).find(x=>x.includes('handover.txt')),12);
 ok('a saved file is listed', !!row, row||await winText(lena));
 ok('second path: the bytes are in the project home', inslice(`print(open('/data/_places/plant/projects/home/handover.txt').read())`)==='zq7 oven held');
 inslice(`import os\nos.symlink('/data/plant/ledger.key','/data/_places/plant/projects/home/key.txt')`);
 const [c2,w2]=await api(lena,'/files?desktop=plant&project=home&path=key.txt');
 ok('a link to the Ledger key cannot be read', c2===409, c2+' '+w2.error);
 const hid=await until(lena,async()=>!!(await lena.$(F+'[data-pl-blocked]')),12); ok('the listing hides it and says so', !!hid);
 await lena.click(F+'[data-pl-path="handover.txt"]'); ok('the file opens', !!await until(lena,async()=>(await lena.textContent(F+'[data-pl-text]')).includes('zq7 oven held'),12));
 const pete=await L.signIn(b,'pete'), [c3]=await api(pete,'/files?desktop=plant');
 ok('a person of another desktop is refused', c3===403, c3);
 if(process.env.SHOTS) await lena.screenshot({path:process.env.SHOTS+'/files.png'});
 // brand, then the service stops and starts
 for(const app of (process.env.APPS||'inbox,calendar,files').split(',')){ await show(lena,app); if(app==='files') await lena.click(F+'[data-pl-path=""]').catch(()=>{});
  await until(lena,async()=>(await items(lena,app)).length>0,40);
  const bad=await lena.evaluate(a=>{ const out=[]; let n, seen=0; const W=document.createTreeWalker(document.querySelector(`.win [data-pl="${a}"]`),NodeFilter.SHOW_TEXT);
   while(n=W.nextNode()){ const e=n.parentElement, t=n.nodeValue.trim(); if(!t||e.tagName==='OPTION'||!e.getClientRects().length) continue; seen++; const c=getComputedStyle(e), f=c.fontFamily.split(',')[0].replace(/["']/g,'').trim();
    const data=e.closest('p,pre')&&/<img|oven/.test(t);
    if(!((f==='Inter'&&/^(500|600)$/.test(c.fontWeight))||f==='DM Mono')||(!data&&/\u2014| \/ /.test(t))) out.push(f+' '+c.fontWeight+' '+t.slice(0,30)); } return {seen,out:out.slice(0,5)}; },app);
  ok('brand: '+app, bad.seen>0&&!bad.out.length, bad.out.join(' | ')||bad.seen+' texts');
  const before=L.errs.length; compose('stop slice');
  const down=await until(lena,async()=>!!(await lena.$(`.win [data-pl="${app}"] [data-pl-down]`))&&(await items(lena,app)).length===0,40);
  ok(app+': service stopped, the window says so and keeps no row', !!down, await winText(lena).then(x=>x.slice(-90)));
  compose('up -d --wait slice'); L.reip(); const after=L.errs.splice(before); if(after.length) console.log('  note: '+after.length+' console error(s) while stopped: '+after[0]);
  ok(app+': service back, rows back', !!await until(lena,async()=>!(await lena.$(`.win [data-pl="${app}"] [data-pl-down]`))&&(await items(lena,app)).length>0,40)); }
 ok('no console errors', !L.errs.length, L.errs.join(' | ')); ok('no request left the stack', !L.outside.length, L.outside.join(' '));
 await b.close(); L.done(); process.exit(0); })().catch(e=>{ console.log('FAIL  crashed '+e.message.slice(0,400)); process.exit(1); });
