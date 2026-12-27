const {chromium}=require('playwright'); const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const c=await b.newContext({viewport:{width:320,height:640},reducedMotion:'reduce',extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}); const p=await c.newPage(); await p.goto(B+'/'); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 await p.evaluate(()=>AURORA_OPEN('airgap')); await p.waitForTimeout(900);
 console.log(await p.evaluate(()=>{ const box=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e); return (e.id?'#'+e.id:'')+'.'+e.className+' '+[r.left,r.top,r.right,r.bottom].map(Math.round)+' '+s.position+' z'+s.zIndex+' h='+s.height+' mh='+s.maxHeight;};
   const w=document.querySelector('.win'); const out=['win '+box(w), 'style '+w.getAttribute('style')]; let a=w.parentElement; while(a&&a!==document.body){ out.push('par '+box(a)); a=a.parentElement; }
   for(const q of ['button.cs-seg','button.cs-go','button.sd-osc','#dock','#top']){ let e=document.querySelector(q); if(!e) continue; while(e.parentElement&&e.parentElement!==document.body) e=e.parentElement; out.push(q+' root '+box(e)); let f=document.querySelector(q); while(f&&getComputedStyle(f).position==='static') f=f.parentElement; out.push(q+' posd '+box(f)); }
   return out.join('\n'); }));
 await p.screenshot({path:'shots/airgap.png'}); await b.close(); })();
