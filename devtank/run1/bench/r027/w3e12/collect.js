const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']}); const B=process.env.BASE,T=JSON.parse(process.env.TOKS);
 const c=await b.newContext({viewport:{width:1280,height:800},extraHTTPHeaders:{Authorization:'Bearer '+T.lena}}); const p=await c.newPage(); await p.goto(B+'/'); await p.waitForTimeout(1500);
 if(await p.locator('#gate').isVisible()){ await p.locator('#gate .btn').first().click(); await p.waitForTimeout(2200); }
 const all=await p.evaluate(()=>AURORA_APPS()); const out={};
 const grab=sel=>p.evaluate(sel=>{ const s=[]; for(const root of document.querySelectorAll(sel)){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT); let n=root; do{ if(n.nodeType===3){ const e=n.parentElement; if(!e.closest('script,style,svg,[data-user]')&&/[A-Za-z]/.test(n.nodeValue)) s.push(n.nodeValue.replace(/\s+/g,' ').trim()); } else if(!n.closest('script,style,svg,[data-user]')) for(const a of ['placeholder','aria-label','title','data-tip']) if(/[A-Za-z]/.test(n.getAttribute(a)||'')) s.push(n.getAttribute(a).replace(/\s+/g,' ').trim()); }while((n=w.nextNode())); } return s; },sel);
 out.shell=await grab('body');
 for(const id of all){ await p.evaluate(()=>document.querySelectorAll('.win [aria-label="Close"]').forEach(x=>x.click())); await p.waitForTimeout(150); await p.evaluate(id=>AURORA_OPEN(id),id); await p.waitForTimeout(450); out[id]=await grab('.win[data-id="'+id+'"]'); }
 require('fs').writeFileSync(process.argv[2],JSON.stringify(out));
 const u=new Set(Object.values(out).flat()); console.log('apps',all.length,'unique',u.size,'chars',[...u].join('').length); await b.close(); })();
