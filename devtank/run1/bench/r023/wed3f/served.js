// node served.js <base> <user> <password> <label>: signs in like a person, opens every app of the served page.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
(async()=>{
 const [base,user,pw,label,shot]=process.argv.slice(2), host=new URL(base).host;
 const b=await chromium.launch(), c=await b.newContext(), p=await c.newPage();
 const out={label,requests:0,outside:[],console:[],pageerrors:[],failed:[],bad:[]};
 c.on('request',r=>{ const u=r.url(); if(/^(data|blob|about):/.test(u)) return; out.requests++; if(new URL(u).host!==host) out.outside.push(u); });
 c.on('requestfailed',r=>out.failed.push(r.url()+' '+r.failure().errorText));
 c.on('response',r=>{ if(r.status()>=400) out.bad.push(r.status()+' '+r.url()); });
 p.on('console',m=>{ if(m.type()==='error'||m.type()==='warning') out.console.push(m.type()+' '+m.text().slice(0,200)); });
 p.on('pageerror',e=>out.pageerrors.push(String(e).slice(0,200)));
 await p.goto(base+'/'); out.landed=new URL(p.url()).pathname;
 await p.fill('[name=username]',user); await p.fill('[name=password]',pw); await p.click('button'); await p.waitForFunction(()=>window.SLICE);
 out.signedIn=new URL(p.url()).pathname;
 await p.waitForTimeout(6000);                       // the boot film and the two switched-off demo timers
 await p.click('#enter',{timeout:15000}); await p.waitForTimeout(1500);
 const apps=await p.evaluate(()=>SLICE.apps()); out.apps=apps.length; out.opened=0; out.notOpened=[];
 for(const id of apps){ await p.evaluate(i=>SLICE.show(i),id); await p.waitForTimeout(200); if(await p.$('.win[data-id="'+id+'"]')) out.opened++; else out.notOpened.push(id);
   await p.evaluate(()=>document.querySelectorAll('.win').forEach(w=>w.remove())); }
 await p.evaluate(()=>SLICE.pull()); await p.waitForTimeout(500);
 await p.evaluate(()=>document.fonts.ready);
 out.fonts=await p.evaluate(async()=>{ const got=[]; for(const f of ["500 14px Inter","600 14px Inter","400 11px 'DM Mono'","500 11px 'DM Mono'"]) got.push((await document.fonts.load(f)).length>0); return got; });
 out.cookieVisibleToScript=await p.evaluate(()=>document.cookie.includes('aurora_token'));
 // a reload without the boot-skip flag is what a person does; an outside fetch must be refused by the policy
 if(shot) await p.screenshot({path:shot});
 console.log(JSON.stringify(out)); await b.close();
})().catch(e=>{ console.log('CRASH '+e); process.exit(1); });
