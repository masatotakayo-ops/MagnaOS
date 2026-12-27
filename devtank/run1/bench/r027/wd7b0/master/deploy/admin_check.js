// Chromium against the RUNNING stack, started empty. argv: slice-ip model-ip mode(main|again|plant); env CODE, PW, SAVE, SHOTS
const {chromium}=require('playwright'), net=require('net'), http=require('http'), fs=require('fs');
const [ip,mip,mode]=process.argv.slice(2), {CODE,PW,SAVE,SHOTS,DC}=process.env, {execSync}=require('child_process'), PORT=19100+(process.pid%700), BASE='http://127.0.0.1:'+PORT;
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x!==''?'  ('+x+')':'')); };
const errs=[], outside=[];
const raw=(method,path,cookie,body,accept)=>new Promise((res,rej)=>{ const b=body?JSON.stringify(body):null;
 const r=http.request({host:'127.0.0.1',port:PORT,method,path,agent:false,headers:Object.assign({Host:'127.0.0.1:'+PORT},cookie?{Cookie:cookie}:{},b?{'Content-Type':'application/json','Content-Length':Buffer.byteLength(b)}:{},accept?{Accept:accept}:{})},m=>{ let d=''; m.on('data',x=>d+=x); m.on('end',()=>{ let j; try{ j=JSON.parse(d); }catch(e){ j=d; } res([m.statusCode,j,m.headers['set-cookie']||[]]); }); });
 r.setTimeout(90000,()=>r.destroy(new Error('no answer in 90 s: '+path))); r.on('error',rej); if(b) r.write(b); r.end(); });
const asked=()=>new Promise((res,rej)=>http.get({host:mip,port:11434,path:'/asked'},m=>{ let d=''; m.on('data',x=>d+=x); m.on('end',()=>res(JSON.parse(d).length)); }).on('error',rej));
const claims=c=>JSON.parse(Buffer.from(/aurora_token=([^;]+)/.exec(c)[1].split('.')[1],'base64url'));
async function signIn(user){ const [s,b,set]=await raw('POST','/signin',null,{username:user,password:PW}); if(s!==200) throw new Error('sign-in '+user+' '+s+' '+JSON.stringify(b));
 const c=Object.fromEntries(set.map(x=>x.split(';')[0].split(/=(.*)/s).slice(0,2))); return {access:'aurora_token='+c.aurora_token, refresh:'aurora_refresh='+c.aurora_refresh}; }
async function open_(b,user){ const ctx=await b.newContext({viewport:{width:1280,height:800}}), pg=await ctx.newPage(); pg.setDefaultTimeout(30000);
 pg.on('pageerror',e=>errs.push(String(e).slice(0,160))); pg.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409|503)/.test(m.text())) errs.push(m.text().slice(0,160)); });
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
 const spent=await pg.textContent('[data-adm-desk="lab"] [data-adm-spent]'); await change();
 await pg.waitForFunction(s=>document.querySelector('[data-adm-desk="lab"] [data-adm-spent]').textContent!==s, spent);
 const now=await pg.$eval(row+' select',e=>e.value); ok('the picked role '+role+' survives a live redraw', now===role, 'select shows '+now); }
async function setRole(pg,user,role,change){
 const row=`[data-adm-user="${user}"]`; await pickHolds(pg,user,role,change); await pg.click(row+' [data-adm-do="role"]');
 await pg.waitForSelector('[data-adm-waiting] [data-adm-do="yes"]'); const before=await roleIn(pg,user), asked=await pg.textContent('[data-adm-waiting] span');
 const [r]=await Promise.all([pg.waitForResponse(x=>x.url().endsWith('/admin/decide')), pg.click('[data-adm-waiting] [data-adm-do="yes"]')]);
 return {before, asked, code:r.status()}; }
/* every door with one already issued token */
async function doors(c){ const out={};
 for(const [n,m,p,body] of [['state','GET','/state?desktop=lab'],['admin','GET','/admin'],['ask','POST','/say',{text:'why is rain wet',desktop:'lab'}],
   ['budget','POST','/budget',{desktop:'lab',amount:999}],['setting','POST','/settings',{key:'sys.airgap',value:true}],['role','POST','/admin/role',{user:'x',role:'Viewer'}],['everywhere','GET','/workspace'],
   ['board','GET','/board?desktop=lab'],['desktops','GET','/desktops'],['settings','GET','/settings'],['team','GET','/team?desktop=lab'],['meetings','GET','/meetings?desktop=lab'],
   ['group','POST','/team/group',{desktop:'lab',name:'door test',people:[],agents:[]}],['post','POST','/team/post',{desktop:'lab',group:'none',text:'hello'}],
   ['meeting','POST','/meeting/start',{desktop:'lab',name:'door test'}],['roomkey','POST','/meeting/token',{desktop:'lab',room:'lab-x'}],['model','POST','/model/ask',{desktop:'lab',text:'hello'}],['decide','POST','/decide',{desktop:'lab',id:'none',decision:'approve'}]]){
  const [s,j]=await raw(m,p,c,body); out[n]=[s,j&&j.error||'']; }
 return out; }
const N=18, dead=d=>Object.values(d).length===N&&Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1]));
const codes=d=>Object.entries(d).map(([k,v])=>k+' '+v[0]).join(', ');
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
 d=await doors(ada.access); ok('control, ada as Admin: no door answers 401; admin, ask, budget, setting accepted', Object.values(d).every(v=>v[0]!==401)&&d.admin[0]===200&&d.ask[0]===200&&d.budget[0]===200&&d.setting[0]===200, codes(d));
 await raw('POST','/settings',(await signIn('omar')).access,{key:'sys.airgap',value:false});
 const ch=await setRole(pg,'ada','Viewer',ask);
 ok('the request is the one picked', ch.asked.includes('Admin to Viewer'), ch.asked);
 d=await doors(ada.access); const left=claims(ada.access).exp-Math.floor(Date.now()/1000);
 ok('the Admin window approve answers 200', ch.code===200, 'role shown before the yes: '+ch.before);
 ok('ada demoted: her old token is refused on '+N+' of '+N+' doors at once', dead(d), codes(d));
 ok('that old token still says Admin and has time left', claims(ada.access).realm_access.roles.includes('Admin')&&left>0, 'expires in '+left+' s');
 const page=await raw('GET','/',ada.access,null,'text/html'); ok('old token gets the sign-in page, not the workspace', /Sign in to AURORA/.test(String(page[1])), page[0]);
 const ren=await raw('POST','/signin/renew',ada.refresh,{}); const fresh=(ren[2].find(x=>x.startsWith('aurora_token='))||'').split(';')[0];
 ok('renewal gives a token with the new role', ren[0]===200&&claims(fresh).realm_access.roles.includes('Viewer')&&!claims(fresh).realm_access.roles.includes('Admin'), ren[0]);
 d=await doors(fresh); ok('ada renewed as Viewer: reads, and changes nothing', d.state[0]===200&&d.admin[0]===403&&['ask','budget','setting','role','group','post','meeting','roomkey','model','decide'].every(k=>d[k][0]===409), codes(d));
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
/* the plant phase starts its own stack: only the wizard's four people and two desktops */
async function seed(){ const person=(u,role,desks)=>({name:u+' Test',email:u+'@acme.test',username:u,password:PW,role,desktops:desks});
 const s=await raw('POST','/setup',null,{code:CODE,workspace:'Acme Robotics',desktops:['Lab','Yard'],model:'stand-in',
  owner:person('omar','Owner',['Lab','Yard']),people:[person('ada','Admin',['Lab','Yard']),person('bob','Admin',['Lab']),person('lena','Member',['Lab'])]});
 ok('setup makes 4 people and 2 desktops', s[0]===200&&s[1].people===4, s[0]);
 await raw('POST','/say',(await signIn('lena')).access,{text:'why is rain wet',desktop:'lab'}); }
/* after a restart of the slice: the same old token */
async function again(){ const d=await doors(fs.readFileSync(SAVE,'utf8')); ok('after a slice restart the old token is still refused on '+N+' of '+N, dead(d), codes(d)); }
/* run with the door check removed from the live code: this check MUST fail */
const job=async()=>{ const l=await signIn('lena'); await raw('POST','/say',l.access,{text:'why is snow white',desktop:'lab'}); };
/* run with the KEEP PICK line removed from the live page code: this check MUST fail */
async function pick(b){ const pg=await openAdmin(b); await pickHolds(pg,'bob','Viewer',job); }
async function plant(b){ const bo=await signIn('bob'), pg=await openAdmin(b); const ch=await setRole(pg,'bob','Viewer',job); ok('approve answers 200', ch.code===200);
 const d=await doors(bo.access); ok('bob demoted: his old token is refused on '+N+' of '+N+' doors at once', dead(d), codes(d)); }
/* E0141 folded as written: the door reads the renamed person and Keycloak rows keep their subjects. MUST fail. */
async function naive(){ const o=await signIn('omar'), v=await raw('GET','/admin',o.access), lena=v[1].users.find(u=>u.username==='lena');
 const h=await raw('POST','/admin/role',o.access,{user:lena.id,role:'Viewer'}), r=await raw('POST','/admin/decide',o.access,{id:h[1].held,decision:'approve'});
 ok('approve answers 200', r[0]===200, r[0]+' '+(r[1].error||'')); }
/* Keycloak stopped: expected codes GET /admin 503, approve 503, nothing changed; after start, approve 200 */
async function outage(b){ const pg=await openAdmin(b), o=await signIn('omar');
 const v=await raw('GET','/admin',o.access), ada=v[1].users.find(u=>u.username==='ada'); const h=await raw('POST','/admin/role',o.access,{user:ada.id,role:'Member'});
 ok('a change for ada is held before the outage', h[0]===200&&!!h[1].held, h[0]);
 const state=()=>execSync(DC+" ps -a --format '{{.State}}' keycloak",{encoding:'utf8'}).trim();
 execSync(DC+' stop keycloak',{stdio:'ignore'}); ok('Keycloak is stopped', state()==='exited', state());
 const a=await raw('GET','/admin',o.access); ok('outage: GET /admin answers 503', a[0]===503, a[0]);
 const d=await raw('POST','/admin/decide',o.access,{id:h[1].held,decision:'approve'}); ok('outage: approve answers 503', d[0]===503, d[0]);
 await pg.waitForFunction(()=>/cannot reach/.test(document.querySelector('[data-adm]').textContent),null,{timeout:60000}).catch(()=>{});
 const rows=await pg.locator('[data-adm-user]').count(), text=await pg.textContent('[data-adm]'); ok('outage: the window says so and shows 0 people', rows===0&&/cannot reach/.test(text), rows+' rows: '+text.slice(0,90));
 ok('Keycloak is still stopped after those checks', state()==='exited', state());
 execSync(DC+' start keycloak',{stdio:'ignore'}); const health=()=>execSync("docker inspect -f '{{.State.Health.Status}}' $("+DC+" ps -q keycloak)",{encoding:'utf8'}).trim(); for(let n=0;n<70&&health()!=='healthy';n++) await pg.waitForTimeout(5000); ok('Keycloak is healthy again', health()==='healthy', health());
 let d2; for(let n=0;n<10;n++){ d2=await raw('POST','/admin/decide',(await signIn('omar')).access,{id:h[1].held,decision:'approve'}); if(d2[0]!==503) break; await pg.waitForTimeout(3000); }
 ok('after start the held change is approved: 200', d2[0]===200, d2[0]+' '+(d2[1].error||''));
 await pg.waitForFunction(()=>(document.querySelector('[data-adm-user="ada"] [data-adm-role]')||{}).textContent==='Member',null,{timeout:30000}).catch(()=>{});
 ok('the window recovers with no reload and shows ada as Member', await roleIn(pg,'ada').catch(()=>'no row')==='Member'); }
(async()=>{ await new Promise(r=>fwd.listen(PORT,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{ await ({main,again,seed,pick,plant,naive,outage})[mode](b); }catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,4).join(' ')); }
 ok('no page errors or console errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log(mode+': checks failed: '+fails); await b.close(); fwd.close(); process.exit(fails?1:0); })();
