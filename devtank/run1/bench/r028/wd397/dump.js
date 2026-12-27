const {chromium}=require('playwright'), states=require('./states');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']});
 const p=await (await b.newContext({viewport:{width:1280,height:800}})).newPage(); await p.addInitScript(l=>localStorage.setItem('aurora.lang',l),process.env.L||'ar');
 p.on('pageerror',e=>console.log('PAGEERR '+e));
 await p.goto(process.env.BASE+'/'); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 await p.evaluate(()=>AURORA_OPEN('settings')); await p.waitForTimeout(1500);
 const all=new Map();
 const grab=async(state,id='settings')=>{ const got=await p.evaluate(id=>{ const win=document.querySelector('.win[data-id="'+id+'"]'); if(!win) return ['NOWIN']; const out=[];
   for(const e of [win,...win.querySelectorAll('*')]){ if(e.closest('script,style,svg,[data-user]')) continue; for(const n of e.childNodes) if(n.nodeType===3&&/[A-Za-z]/.test(n.nodeValue)) out.push(n.nodeValue.trim());
    for(const a of ['placeholder','aria-label','title','data-tip']) if(e.hasAttribute(a)&&/[A-Za-z]/.test(e.getAttribute(a))) out.push(e.getAttribute(a)); } return out; },id);
  for(const g of got) if(!all.has(g)) all.set(g,state); };
 await states(p,grab);
 await p.evaluate(()=>AURORA_OPEN('admincenter')); await p.waitForTimeout(1500); await grab('admin','admincenter');
 require('fs').writeFileSync(process.argv[2],JSON.stringify([...all.keys()],null,0)); console.log(all.size); await b.close(); })();
