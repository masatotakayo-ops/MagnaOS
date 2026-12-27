// Chromium against the RUNNING stack, started empty. argv: slice-ip model-ip mode(main|again|plant); env CODE, PW, SAVE, SHOTS
const {chromium}=require('playwright'), net=require('net'), http=require('http'), fs=require('fs');
const [ip,mip,mode]=process.argv.slice(2), {CODE,PW,SAVE,SHOTS}=process.env, DESK=process.env.DESK||'lab', PORT=19100+(process.pid%700), BASE='http://127.0.0.1:'+PORT;
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+x+')':'')); };
const errs=[], outside=[];
const raw=(method,path,cookie,body,accept)=>new Promise((res,rej)=>{ const b=body?JSON.stringify(body):null;
 const r=http.request({host:'127.0.0.1',port:PORT,method,path,agent:false,headers:Object.assign({Host:'127.0.0.1:'+PORT},cookie?{Cookie:cookie}:{},b?{'Content-Type':'application/json','Content-Length':Buffer.byteLength(b)}:{},accept?{Accept:accept}:{})},m=>{ let d=''; m.on('data',x=>d+=x); m.on('end',()=>{ let j; try{ j=JSON.parse(d); }catch(e){ j=d; } res([m.statusCode,j,m.headers['set-cookie']||[]]); }); });
 r.on('error',rej); if(b) r.write(b); r.end(); });
const asked=()=>new Promise((res,rej)=>http.get({host:mip,port:11434,path:'/asked'},m=>{ let d=''; m.on('data',x=>d+=x); m.on('end',()=>res(JSON.parse(d).length)); }).on('error',rej));
const claims=c=>JSON.parse(Buffer.from(/aurora_token=([^;]+)/.exec(c)[1].split('.')[1],'base64url'));
async function signIn(user){ const [s,b,set]=await raw('POST','/signin',null,{username:user,password:PW}); if(s!==200) throw new Error('sign-in '+user+' '+s+' '+JSON.stringify(b));
 const c=Object.fromEntries(set.map(x=>x.split(';')[0].split(/=(.*)/s).slice(0,2))); return {access:'aurora_token='+c.aurora_token, refresh:'aurora_refresh='+c.aurora_refresh}; }
async function open_(b,user){ const ctx=await b.newContext({viewport:{width:1280,height:800}}), pg=await ctx.newPage(); pg.setDefaultTimeout(30000);
 pg.on('pageerror',e=>errs.push(String(e).slice(0,160))); pg.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 pg.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:'+PORT) outside.push(u); });
 await pg.goto(BASE+'/'); await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]); await pg.waitForSelector('#wkB',{state:'attached'}); await pg.waitForTimeout(1500);
 const en=pg.locator('#enter'); if(await en.isVisible()) await en.click(); await pg.waitForSelector('#gate',{state:'detached'}).catch(()=>{}); await pg.waitForTimeout(1200);
 return pg; }
const openSettings=async pg=>{ await pg.click('#dock [data-dock="settings"]'); await pg.waitForSelector('[data-aset-row]'); };
async function openAdmin(b){ const pg=await open_(b,'omar'); await openSettings(pg); await pg.click('[data-adm-open]'); await pg.waitForSelector('[data-adm-user]'); return pg; }
const roleIn=(pg,u)=>pg.textContent(`[data-adm-user="${u}"] [data-adm-role]`);
/* a person picks, then the figures behind the window change and it redraws: the pick must still be there */
async function pickHolds(pg,user,role,change){
 const row=`[data-adm-user="${user}"]`; await pg.selectOption(row+' select',role); await pg.evaluate(()=>document.activeElement.blur());
 const spent=await pg.textContent(`[data-adm-desk="${DESK}"] [data-adm-spent]`); await change();
 await pg.waitForFunction(([s,d])=>document.querySelector('[data-adm-desk="'+d+'"] [data-adm-spent]').textContent!==s, [spent,DESK]);
 const now=await pg.$eval(row+' select',e=>e.value); ok('the picked role '+role+' survives a live redraw', now===role, 'select shows '+now); }
async function setRole(pg,user,role,change){
 const row=`[data-adm-user="${user}"]`; await pickHolds(pg,user,role,change); await pg.click(row+' [data-adm-do="role"]');
 await pg.waitForSelector('[data-adm-waiting] [data-adm-do="yes"]'); const before=await roleIn(pg,user), asked=await pg.textContent('[data-adm-waiting] span');
 const [r]=await Promise.all([pg.waitForResponse(x=>x.url().endsWith('/admin/decide')), pg.click('[data-adm-waiting] [data-adm-do="yes"]')]);
 return {before, asked, code:r.status()}; }
/* every door with one already issued token */
const WINDOWS=['team','meetings','inbox','calendar','files'];     // the doors the other merged entries added
async function doors(c){ const out={};
 for(const [n,m,p,body] of [...WINDOWS.map(w=>[w,'GET','/'+w+'?desktop='+DESK]),
   ['group','POST','/team/group',{desktop:DESK,name:'zz door'}],['room','POST','/meeting/token',{desktop:DESK,room:'zz'}],
   ['save','POST','/files',{desktop:DESK,project:'home',path:'door.txt',content:'x'}],['book','POST','/calendar',{desktop:DESK,title:'door',people:[],start:4000000000,end:4000000600}],
   ['state','GET','/state?desktop='+DESK],['admin','GET','/admin'],['ask','POST','/say',{text:'why is rain wet',desktop:DESK}],
   ['budget','POST','/budget',{desktop:DESK,amount:999999}],['setting','POST','/settings',{key:'sys.airgap',value:true}],['role','POST','/admin/role',{user:'x',role:'Viewer'}],['everywhere','GET','/workspace']]){
  const [s,j]=await raw(m,p,c,body); out[n]=[s,j&&j.error||'']; }
 return out; }
const codes=d=>Object.entries(d).map(([k,v])=>k+' '+v[0]).join(', ');
/* mode fold: the wizard's people (no Admin among them). The Owner makes moe an Admin in the window, then demotes him. */
async function fold(b){
 const omar=await signIn('omar'), lena=await signIn('lena');
 const held=await raw('POST','/budget',omar.access,{desktop:DESK,amount:100000}); await raw('POST','/decide',omar.access,{desktop:DESK,id:held[1].held,decision:'approve'});
 let d=await doors(lena.access); ok('Member: admin, role, budget, and setting doors refused', d.admin[0]===403&&d.role[0]===409&&d.budget[0]===409&&d.setting[0]===409&&d.ask[0]===200, codes(d));
 const lp=await open_(b,'lena'); await openSettings(lp); await lp.waitForTimeout(1500);
 ok('Member: no Admin center button is offered', await lp.locator('[data-adm-open]').count()===0); await lp.context().close();
 const pg=await openAdmin(b);
 const shown=await pg.$$eval('[data-adm-user]',l=>l.map(e=>e.dataset.admUser+'='+e.querySelector('[data-adm-role]').textContent+(e.querySelector('select')?'+':'')).sort());
 ok('Admin window lists the 5 wizard people; the Owner is offered no change of himself', JSON.stringify(shown)===JSON.stringify(['lena=Member+','moe=Member+','omar=Owner','pete=Member+','vic=Viewer+']), shown.join(' '));
 const row=`[data-adm-desk="${DESK}"]`, limit=()=>pg.textContent(row+' [data-adm-limit]');
 const budget=async v=>{ await pg.fill(row+' input',String(v)); await pg.click(row+' [data-adm-do="budget"]'); await pg.waitForSelector(row+' [data-adm-do="byes"]'); };
 const yes=async()=>{ await Promise.all([pg.waitForResponse(x=>x.url().endsWith('/decide')), pg.click(row+' [data-adm-do="byes"] >> nth=-1')]); await pg.waitForTimeout(800); };
 const ask=()=>raw('POST','/say',lena.access,{text:'why is the sky blue',desktop:DESK});
 const up=await setRole(pg,'moe','Admin',ask); ok('a wizard-made Member is made an Admin in the window', up.code===200&&up.asked.includes('Member to Admin'), up.code+' '+up.asked);
 await pg.waitForFunction(()=>document.querySelector('[data-adm-user="moe"] [data-adm-role]').textContent==='Admin',null,{timeout:20000}).catch(()=>{});
 ok('window shows moe as Admin, from Keycloak', await roleIn(pg,'moe')==='Admin', await roleIn(pg,'moe'));
 ok('3 desktop rows show budget and spend', (await pg.locator('[data-adm-desk]').count())===3, DESK+' limit '+await limit());
 await budget(0); let a=await ask(); ok('budget held, not yet applied: the next job still runs', a[0]===200, a[0]);
 const n0=await asked(); await yes();
 await pg.waitForFunction(d=>document.querySelector(`[data-adm-desk="${d}"] [data-adm-limit]`).textContent==='0',DESK,{timeout:15000}).catch(()=>{});
 ok('after the yes the window shows the new budget', await limit()==='0', await limit());
 const got=[]; for(let i=0;i<3;i++) got.push(await ask());
 ok('lowered budget: 3 of 3 next jobs refused', got.every(x=>x[0]===409&&/desktop budget/.test(x[1].error)), got.map(x=>x[0]).join(',')+' '+got[0][1].error);
 ok('lowered budget: the model was asked 0 more times', await asked()===n0, (await asked()-n0));
 await budget(100000); await yes(); a=await ask(); ok('raised budget: the next job runs again', a[0]===200&&await asked()===n0+1, a[0]+', model asks +'+(await asked()-n0));
 const moe=await signIn('moe');
 d=await doors(moe.access); ok('control, moe as Admin: admin, ask, budget, setting, and the 5 window reads accepted', ['admin','ask','budget','setting',...WINDOWS].every(k=>d[k][0]===200), codes(d));
 await raw('POST','/settings',(await signIn('omar')).access,{key:'sys.airgap',value:false});
 const ch=await setRole(pg,'moe','Viewer',ask);
 ok('the request is the one picked', ch.asked.includes('Admin to Viewer'), ch.asked);
 d=await doors(moe.access); const left=claims(moe.access).exp-Math.floor(Date.now()/1000), N=Object.keys(d).length;
 ok('the Admin window approve answers 200', ch.code===200);
 ok('moe demoted: his old token is refused on '+N+' of '+N+' doors at once, the merged windows included', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d));
 ok('that old token still says Admin and has time left', claims(moe.access).realm_access.roles.includes('Admin')&&left>0, 'expires in '+left+' s');
 const page=await raw('GET','/',moe.access,null,'text/html'); ok('old token gets the sign-in page, not the workspace', /Sign in to AURORA/.test(String(page[1])), page[0]);
 const ren=await raw('POST','/signin/renew',moe.refresh,{}); const fresh=(ren[2].find(x=>x.startsWith('aurora_token='))||'').split(';')[0];
 ok('renewal gives a token with the new role', ren[0]===200&&claims(fresh).realm_access.roles.includes('Viewer')&&!claims(fresh).realm_access.roles.includes('Admin'), ren[0]);
 d=await doors(fresh); ok('moe renewed as Viewer: reads, and changes nothing', d.state[0]===200&&d.inbox[0]===200&&d.admin[0]===403&&['ask','budget','setting','role','save','book','group'].every(k=>d[k][0]>=400&&d[k][0]<500), codes(d));
 await pg.waitForFunction(()=>document.querySelector('[data-adm-user="moe"] [data-adm-role]').textContent==='Viewer',null,{timeout:20000}).catch(()=>{}); ok('window shows moe as Viewer, from Keycloak', await roleIn(pg,'moe')==='Viewer', await roleIn(pg,'moe'));
 if(SHOTS) await pg.screenshot({path:SHOTS+'/admin.png'});
 fs.writeFileSync(SAVE,moe.access);
}
async function main(b){
 const person=(u,role,desks)=>({name:u+' Test',email:u+'@acme.test',username:u,password:PW,role,desktops:desks});
 const s=await raw('POST','/setup',null,{code:CODE,workspace:'Acme Robotics',desktops:['Lab','Yard'],model:'stand-in',
  owner:person('omar','Owner',['Lab','Yard']),people:[person('ada','Admin',['Lab','Yard']),person('bob','Admin',['Lab']),person('lena','Member',['Lab'])]});
 ok('setup makes 4 people and 2 desktops', s[0]===200&&s[1].people===4, JSON.stringify(s[1]));
 const lena=await signIn('lena'), ada=await signIn('ada');
 let d=await doors(lena.access); ok('Member: admin, role, budget, and setting doors refused', d.admin[0]===403&&d.role[0]===409&&d.budget[0]===409&&d.setting[0]===409&&d.ask[0]===200, codes(d));
 const lp=await open_(b,'lena'); await openSettings(lp); await lp.waitForTimeout(1500);
 ok('Member: no Admin center button is offered', await lp.locator('[data-adm-open]').count()===0); await lp.context().close();
 const pg=await openAdmin(b);
 const shown=await pg.$$eval('[data-adm-user]',l=>l.map(e=>e.dataset.admUser+'='+e.querySelector('[data-adm-role]').textContent+(e.querySelector('select')?'+':'')).sort());
 ok('Admin window lists the 4 Keycloak users and roles; only non-self, non-Owner rows offer a change', JSON.stringify(shown)===JSON.stringify(['ada=Admin+','bob=Admin+','lena=Member+','omar=Owner']), shown.join(' '));
 const lab='[data-adm-desk="lab"]', limit=()=>pg.textContent(lab+' [data-adm-limit]'), spent=()=>pg.textContent(lab+' [data-adm-spent]');
 const budget=async v=>{ await pg.fill(lab+' input',String(v)); await pg.click(lab+' [data-adm-do="budget"]'); await pg.waitForSelector(lab+' [data-adm-do="byes"]'); };
 const yes=async()=>{ await Promise.all([pg.waitForResponse(x=>x.url().endsWith('/decide')), pg.click(lab+' [data-adm-do="byes"]')]); await pg.waitForTimeout(800); };
 const ask=()=>raw('POST','/say',lena.access,{text:'why is the sky blue',desktop:'lab'});
 ok('2 desktop rows show budget and spend', (await pg.locator('[data-adm-desk]').count())===2, 'lab limit '+await limit()+', spent '+await spent());
 await budget(0);
 let a=await ask(); ok('budget held, not yet applied: the next job still runs', a[0]===200, a[0]);
 const n0=await asked(); await yes();
 await pg.waitForFunction(()=>document.querySelector('[data-adm-desk="lab"] [data-adm-limit]').textContent==='0',null,{timeout:15000}).catch(()=>{});
 ok('after the yes the window shows the new budget', await limit()==='0', await limit());
 const got=[]; for(let i=0;i<3;i++) got.push(await ask());
 ok('lowered budget: 3 of 3 next jobs refused', got.every(x=>x[0]===409&&/desktop budget/.test(x[1].error)), got.map(x=>x[0]).join(',')+' '+got[0][1].error);
 ok('lowered budget: the model was asked 0 more times', await asked()===n0, (await asked()-n0));
 await budget(50); await yes(); a=await ask(); ok('raised budget: the next job runs again', a[0]===200&&await asked()===n0+1, a[0]+', model asks +'+(await asked()-n0));
 d=await doors(ada.access); ok('control, ada as Admin: admin, ask, budget, setting all accepted', d.admin[0]===200&&d.ask[0]===200&&d.budget[0]===200&&d.setting[0]===200, codes(d));
 await raw('POST','/settings',(await signIn('omar')).access,{key:'sys.airgap',value:false});
 const ch=await setRole(pg,'ada','Viewer',ask);
 ok('the request is the one picked', ch.asked.includes('Admin to Viewer'), ch.asked);
 d=await doors(ada.access); const left=claims(ada.access).exp-Math.floor(Date.now()/1000);
 ok('the Admin window approve answers 200', ch.code===200, 'role shown before the yes: '+ch.before);
 ok('ada demoted: her old token is refused on 7 of 7 doors at once', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d));
 ok('that old token still says Admin and has time left', claims(ada.access).realm_access.roles.includes('Admin')&&left>0, 'expires in '+left+' s');
 const page=await raw('GET','/',ada.access,null,'text/html'); ok('old token gets the sign-in page, not the workspace', /Sign in to AURORA/.test(String(page[1])), page[0]);
 const ren=await raw('POST','/signin/renew',ada.refresh,{}); const fresh=(ren[2].find(x=>x.startsWith('aurora_token='))||'').split(';')[0];
 ok('renewal gives a token with the new role', ren[0]===200&&claims(fresh).realm_access.roles.includes('Viewer')&&!claims(fresh).realm_access.roles.includes('Admin'), ren[0]);
 d=await doors(fresh); ok('ada renewed as Viewer: reads, and changes nothing', d.state[0]===200&&d.admin[0]===403&&['ask','budget','setting','role'].every(k=>d[k][0]===409), codes(d));
 await pg.waitForFunction(()=>document.querySelector('[data-adm-user="ada"] [data-adm-role]').textContent==='Viewer',null,{timeout:20000}).catch(()=>{}); ok('window shows ada as Viewer, from Keycloak', await roleIn(pg,'ada')==='Viewer', await roleIn(pg,'ada'));
 const br=await pg.evaluate(()=>{ const bad=[], W=document.createTreeWalker(document.querySelector('[data-adm]'),NodeFilter.SHOW_TEXT); let n, seen=0;
  while(n=W.nextNode()){ const e=n.parentElement, t=n.nodeValue.trim(); if(!t||e.tagName==='OPTION'||!e.getClientRects().length) continue; const c=getComputedStyle(e); seen++; const f=c.fontFamily.split(',')[0].replace(/["']/g,'').trim();
   if(!((f==='Inter'&&(c.fontWeight==='500'||c.fontWeight==='600'))||f==='DM Mono')||/\u2014| \/ /.test(t)) bad.push(f+' '+c.fontWeight+' '+t.slice(0,30)); } /* a select draws its words with its own font, not the option's */
  for(const s of document.querySelectorAll('[data-adm] select,[data-adm] input,[data-adm] button')){ const c=getComputedStyle(s), f=c.fontFamily.split(',')[0].replace(/["']/g,'').trim(); seen++; if(!((f==='Inter'&&(c.fontWeight==='500'||c.fontWeight==='600'))||f==='DM Mono')) bad.push(s.tagName+' '+f+' '+c.fontWeight); }
  return {seen,bad:bad.slice(0,5)}; });
 ok('brand on the Admin window', br.seen>10&&!br.bad.length, br.bad.join(' | ')||br.seen+' texts');
 if(SHOTS) await pg.screenshot({path:SHOTS+'/admin.png'});
 fs.writeFileSync(SAVE,ada.access);
}
/* after a restart of the slice: the same old token */
async function again(){ const d=await doors(fs.readFileSync(SAVE,'utf8')); ok('after a slice restart the old token is still refused on every door', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d)); }
/* run with the door check removed from the live code: this check MUST fail */
const job=async()=>{ const l=await signIn('lena'); await raw('POST','/say',l.access,{text:'why is snow white',desktop:DESK}); };
/* run with the KEEP PICK line removed from the live page code: this check MUST fail */
async function pick(b){ const pg=await openAdmin(b); await pickHolds(pg,'bob','Viewer',job); }
async function plant(b){ const bo=await signIn('bob'), pg=await openAdmin(b); const ch=await setRole(pg,'bob','Viewer',job); ok('approve answers 200', ch.code===200);
 const d=await doors(bo.access); ok('bob demoted: his old token is refused on 7 of 7 doors at once', Object.values(d).every(v=>v[0]===401), codes(d)); }
(async()=>{ await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{ await ({main,again,pick,plant,fold})[mode](b); }catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,4).join(' ')); }
 ok('no page errors or console errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log(mode+': checks failed: '+fails); await b.close(); fwd.close(); process.exit(fails?1:0); })();
