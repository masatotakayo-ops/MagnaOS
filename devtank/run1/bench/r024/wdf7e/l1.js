// Chromium against the RUNNING stack. argv: base-ip password user
const {chromium}=require('playwright');
const [ip,PW]=process.argv.slice(2), BASE='http://127.0.0.1:'+(18000+process.pid%1500);
const net=require('net');        // loopback forwarder: the stack publishes no host port
const fwd=net.createServer(c=>{ const u=net.connect(8765,ip); c.pipe(u).pipe(c); c.on('error',()=>u.destroy()); u.on('error',()=>c.destroy()); });
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+x+')':'')); };
(async()=>{
 await new Promise(r=>fwd.listen(+BASE.split(':')[2],'127.0.0.1',r));
 const b=await chromium.launch({args:['--no-proxy-server']});
 const pg=await (await b.newContext()).newPage();
 let errs=[], outside=[], seen=[], bad=[];
 pg.on('console',m=>{ if(m.type()==='error'||m.type()==='warning') errs.push(m.type()+': '+m.text().slice(0,200)); });
 pg.on('pageerror',e=>errs.push('pageerror: '+String(e).slice(0,200)));
 pg.on('request',r=>{ const u=r.url(); if(u.startsWith('data:')||u.startsWith('blob:')) return; seen.push(u); if(new URL(u).host!==BASE.slice(7)) outside.push(u); });
 pg.on('response',r=>{ if(r.status()>=400) bad.push(r.status()+' '+r.url()); });
 // test hook only: the served page's own open() and app list, added in the browser, nothing else changed
 await pg.route(BASE+'/', async rt=>{ const r=await rt.fetch(); const body=(await r.text()).replace('window.SLICE={','window.__t={open,st,setTheme,themes:()=>THEMES.map(t=>t[0]),apps:()=>Object.keys(APPS)};window.SLICE={'); await rt.fulfill({response:r,body}); });
 await pg.goto(BASE+'/',{waitUntil:'networkidle'});
 ok('unsigned browser gets the sign-in page', await pg.locator('form#f').count()===1);
 await pg.evaluate(()=>document.fonts.ready);
 ok('sign-in page: no console errors', !errs.length, errs.join(' | '));
 const text=await pg.evaluate(()=>document.body.innerText+[...document.querySelectorAll('input')].map(i=>i.placeholder).join(' '));
 ok('sign-in copy: no em dash, no slash', !/[\u2014\/]/.test(text));
 await pg.fill('[name=username]','lena'); await pg.fill('[name=password]','wrong'); await pg.click('button');
 await pg.waitForFunction(()=>why.textContent);
 ok('wrong password: message names the rule', (await pg.textContent('#why'))==='sign-in refused: the user name or password is wrong', await pg.textContent('#why'));
 errs=[]; bad=[];                       // the one expected 401
 await pg.fill('[name=password]',PW);
 await Promise.all([pg.waitForNavigation({waitUntil:'load'}), pg.click('button')]);
 await pg.waitForTimeout(13000);          // past the mockup's own timers
 ok('signed in: the mockup is served', await pg.evaluate(()=>!!window.__t), await pg.title());
 const ids=await pg.evaluate(()=>__t.apps()); const broken=[];
 for(const id of ids){ const e=await pg.evaluate(async id=>{ try{ __t.open(id); }catch(x){ return String(x); } await new Promise(r=>setTimeout(r,250)); return __t.st.wins[id]?'':'no window'; },id); if(e) broken.push(id+': '+e); }
 ok('every app window opens', !broken.length, ids.length+' apps '+broken.join(' | '));
 const th=await pg.evaluate(()=>__t.themes());
 for(const t of th){ await pg.evaluate(t=>__t.setTheme(t),t); await pg.waitForTimeout(900); }
 ok('every theme switches', th.length>2, th.join(' '));
 // the one screen that asks for another font adds its link on load
 const link=await pg.evaluate(()=>{ const l=document.getElementById('hm-figtree'); return l?l.getAttribute('href'):'not added'; });
 ok('late font link points at the stack', link==='/fonts/fonts.css'||link==='not added', link);
 const faces=await pg.evaluate(async()=>{ const out={}; for(const f of ['500 14px Inter','600 14px Inter','400 14px "DM Mono"','500 14px "DM Mono"']){ const l=await document.fonts.load(f); out[f]=l.length>0&&l.every(x=>x.status==='loaded'); } return out; });
 ok('Inter 500, 600 and DM Mono load from the stack', Object.values(faces).every(Boolean), JSON.stringify(faces));
 const st1=await pg.evaluate(async()=>{ const r=await fetch('/say',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:'status'})}); const s=await fetch('/state'); return [r.status,s.status,(await s.json()).chain_ok]; });
 ok('page calls the service on its cookie (say, state)', st1[0]===200&&st1[1]===200&&st1[2]===true, JSON.stringify(st1));
 ok('no script can read the token', (await pg.evaluate(()=>document.cookie))==='');
 const rn=await pg.evaluate(async()=>(await fetch('/signin/renew',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})).status);
 ok('renewal gives a new token', rn===200, String(rn));
 ok('signed in: no console errors or warnings', !errs.length, errs.slice(0,6).join(' | '));
 ok('no response of 400 or more', !bad.length, bad.slice(0,6).join(' | '));
 ok('no request to any outside host', !outside.length, seen.length+' requests; '+outside.slice(0,4).join(' '));
 const blocked=await pg.evaluate(async()=>{ try{ await fetch('https://example.com/'); return false; }catch(e){ return true; } });
 ok('the browser itself refuses an outside call', blocked && errs.some(e=>/Content Security Policy|connect-src/.test(e)), errs.slice(-1)[0]);
 errs=[];
 await pg.evaluate(()=>fetch('/signout',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}));
 await pg.goto(BASE+'/'); ok('after sign-out the sign-in page is back', await pg.locator('form#f').count()===1);
 console.log('browser checks failed: '+fails); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  '+e); process.exit(2); });
