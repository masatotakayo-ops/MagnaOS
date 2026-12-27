// Chromium against the RUNNING stack. argv: base-ip mode(setup|verify) ; env CODE, PW
const {chromium}=require('playwright'), net=require('net');
const [ip,mode]=process.argv.slice(2), {CODE,PW,SHOTS}=process.env, BASE='http://127.0.0.1:18765';
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+x+')':'')); };
const errs=[], outside=[];
async function page(b){ const pg=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); pg.setDefaultTimeout(20000);
 pg.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 pg.on('console',m=>{ if(m.type()==='error'&&!/status of (401|403|409)/.test(m.text())) errs.push(m.text().slice(0,160)); });
 pg.on('request',r=>{ const u=r.url(); if(!u.startsWith('data:')&&!u.startsWith('blob:')&&new URL(u).host!=='127.0.0.1:18765') outside.push(u); });
 return pg; }
const post=(pg,path,body)=>pg.evaluate(async([p,b])=>{ const r=await fetch(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}); return [r.status,await r.json()]; },[path,body]);
const good=()=>({code:CODE,workspace:'Second Try',desktops:['Lab','Yard'],model:'stand-in',owner:{name:'Eve X',email:'eve@acme.test',username:'eve',password:PW},people:[]});
const shot=(pg,n)=>SHOTS?pg.screenshot({path:SHOTS+'/'+n+'.png'}):null;
async function setup(b){
 const pg=await page(b);
 await pg.goto(BASE+'/'); ok('empty server: an unsigned browser lands on setup', new URL(pg.url()).pathname==='/setup', pg.url());
 await pg.waitForFunction(()=>window.__setupReady); await pg.waitForSelector('.wz2-step[data-step="welcome"]'); await pg.waitForTimeout(1500);
 const go=(sel)=>pg.locator('.wz2 '+sel).first().click(), step=()=>pg.evaluate(()=>(document.querySelector('.wz2-step')||{dataset:{}}).dataset.step);
 // the wizard redraws itself on a field's change event, which can swallow the click that follows: blur first, then repeat until the step moves
 const blur=async()=>{ await pg.evaluate(()=>document.activeElement&&document.activeElement.blur()); await pg.waitForTimeout(400); };
 const click=async(sel,done)=>{ for(let n=0;n<5;n++){ await blur(); await go(sel); await pg.waitForTimeout(500); if(await done()) return; } throw new Error('no effect: '+sel); };
 const next=async()=>{ const from=await step(); await click('[data-wz2="next"]',async()=>await step()!==from); };
 const to=async id=>{ const i=await pg.evaluate(id=>WIZ.steps.indexOf(id),id); await click(`.wz2-rail [data-wz2="goto"][data-v="${i}"]`,async()=>await step()===id); };
 await next(); await go('[data-wz2="path"][data-v="company"]'); await next();
 await pg.fill('[data-wz2q="name"]','Acme Robotics'); await next();
 await pg.fill('[data-wz2q="oname"]','Omar Haddad'); await pg.fill('[data-wz2q="oemail"]','omar@acme.test');
 await to('desks'); await go('[data-wz2="dkadd"]'); await pg.keyboard.type('Quality'); await blur();
 await to('models'); await pg.selectOption('[data-srv="model"]','stand-in-large'); await shot(pg,'1-model');
 await to('review');
 await pg.fill('[data-srv="code"]','wrong'); await pg.fill('[data-srv="user"]','omar'); await pg.fill('[data-srv="pass"]',PW);
 const person=async(i,n,d)=>{ await pg.fill(`[data-srv="${i}.name"]`,n+' Test'); await pg.fill(`[data-srv="${i}.username"]`,n.toLowerCase()); await pg.fill(`[data-srv="${i}.email"]`,n.toLowerCase()+'@acme.test'); await pg.fill(`[data-srv="${i}.password"]`,PW); await pg.selectOption(`[data-srv="${i}.desktop"]`,d); };
 await person(0,'Lena','Plant'); await pg.click('[data-srvadd]'); await person(1,'Pete','Finance');
 await go('[data-wz2="finish"]');
 await pg.waitForFunction(()=>/refused/.test((document.querySelector('[data-srvwhy]')||{}).textContent||''));
 ok('wrong code: the wizard shows the rule', (await pg.textContent('[data-srvwhy]'))==='setup refused: the setup code is wrong', await pg.textContent('[data-srvwhy]'));
 await pg.fill('[data-srv="code"]',CODE); await shot(pg,'2-review');
 await Promise.all([pg.waitForURL(BASE+'/',{timeout:60000}), go('[data-wz2="finish"]')]);
 await pg.waitForSelector('form#f');
 ok('Finish creates the workspace and shows the sign-in page', true);
}
async function signIn(b,user){
 const pg=await page(b); await pg.goto(BASE+'/');
 if(!await pg.locator('form#f').count()){ ok(user+': the served sign-in page', false, pg.url()); return pg; }
 await pg.fill('[name=username]',user); await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]);
 await pg.waitForSelector('#wkB',{state:'attached'}); await pg.waitForTimeout(1500);
 return pg; }
async function verify(b){
 const want={lena:['Plant','Personal'],pete:['Finance','Personal'],omar:['Finance','Plant','Quality','Personal']};
 for(const u of Object.keys(want)){
  const pg=await signIn(b,u);
  const en=pg.locator('#enter'); if(await en.isVisible()) await en.click();
  await pg.waitForTimeout(1200);
  await pg.evaluate(()=>document.getElementById('wkB').click()); await pg.waitForTimeout(500);
  const shown=await pg.evaluate(()=>[...document.querySelectorAll('.wk-card')].filter(e=>e.getClientRects().length).map(e=>(e.querySelector('.wk-cn')||e).textContent.trim()));
  ok(u+' sees only their desktops in the switcher', JSON.stringify(shown)===JSON.stringify(want[u]), JSON.stringify(shown));
  await shot(pg,'3-'+u);
  const api=await pg.evaluate(async()=>(await (await fetch('/desktops')).json()).desktops);
  ok(u+': /desktops gives the same', JSON.stringify(api)===JSON.stringify(want[u].map(x=>x.toLowerCase())), JSON.stringify(api));
  if(u==='lena'){
   const r=await pg.evaluate(async()=>{ const r=await fetch('/state?desktop=finance'); return [r.status,(await r.json()).error]; });
   ok('lena is refused on finance, by name of the rule', r[0]===403&&r[1]==='no such desktop', JSON.stringify(r));
   const n=await pg.evaluate(()=>[window.COMPANY.n,document.body.innerText.includes('Fabline')]);
   ok('the page carries the workspace name', n[0]==='Acme Robotics'&&!n[1], JSON.stringify(n));
   const m=await post(pg,'/model/ask',{text:'hello',desktop:'plant'}); ok('lena asks the model', m[0]===200, JSON.stringify(m));
   const w=await post(pg,'/setup',Object.assign(good(),{code:'nope'})); ok('wrong code after setup: named rule', w[1].error==='setup refused: the setup code is wrong', JSON.stringify(w));
   const s=await post(pg,'/setup',good()); ok('setup cannot run twice', s[0]===409&&s[1].error==='setup refused: this workspace is already set up', JSON.stringify(s).slice(0,200));
  }
  await pg.context().close();
 }
}
(async()=>{ await new Promise(r=>fwd.listen(18765,'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 try{ if(mode==='setup') await setup(b); await verify(b); }catch(e){ ok('the run finished', false, String(e).split('\n').slice(0,3).join(' ')); }
 ok('no page errors', !errs.length, errs.slice(0,3).join(' | ')); ok('no outside requests', !outside.length, outside.slice(0,3).join(' '));
 console.log('browser checks failed: '+fails); await b.close(); fwd.close(); process.exit(fails?1:0); })();
