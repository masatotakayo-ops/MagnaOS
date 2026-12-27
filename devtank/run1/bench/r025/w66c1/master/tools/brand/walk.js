const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'/opt/node22/lib/node_modules/playwright');
const TABS='[data-st="sec"],[data-st="hist"],[data-artab],[data-arview],[data-etab],[data-sxtab],[data-sxview],[data-tmptab],[data-tmtab],[data-wtvtab],[data-wview],[data-xtab],[role=tab],.sy-seg button';
const READ=(root)=>{ const out=[]; const R=document.querySelector(root)||document.body;
 const seen=el=>{ for(let e=el;e;e=e.parentElement){ const c=getComputedStyle(e); if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0) return false; } return el.getClientRects().length>0; };
 const add=(el,text,how)=>{ const c=getComputedStyle(el); out.push({t:text.replace(/\s+/g,' ').trim(),f:c.fontFamily.split(',')[0].replace(/["']/g,'').trim(),w:c.fontWeight,how,
   tag:el.tagName.toLowerCase(),cls:String(el.getAttribute('class')||'').slice(0,40)}); };
 const W=document.createTreeWalker(R,NodeFilter.SHOW_TEXT); let n; while(n=W.nextNode()){ const p=n.parentElement; if(!p||/^(SCRIPT|STYLE|TEMPLATE)$/.test(p.tagName)) continue;
   if(n.nodeValue.trim()&&seen(p)) add(p,n.nodeValue,'text'); }
 for(const el of R.querySelectorAll('[placeholder],[title],[aria-label]')) if(seen(el)) for(const a of ['placeholder','title','aria-label']) if(el.getAttribute(a)) add(el,el.getAttribute(a),a);
 return out; };
(async()=>{ const [url,tok]=process.argv.slice(2); const res={screens:{},errors:[],outside:[],fonts:[]};
 const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1440,height:900},extraHTTPHeaders:{Authorization:'Bearer '+tok}});
 await pg.route('**/*',r=>{ const u=r.request().url(); if(u.startsWith(url)||u.startsWith('data:')||u.startsWith('blob:')) return r.continue(); res.outside.push(u.slice(0,90)); return r.abort(); });
 pg.on('console',m=>{ if(m.type()==='error') res.errors.push(m.text().slice(0,160)); }); pg.on('pageerror',e=>res.errors.push(String(e).slice(0,160)));
 pg.on('response',r=>{ if(r.status()>=400) res.errors.push(r.status()+' '+r.url()); if(r.url().includes('/fonts/')) res.fonts.push([r.url().split('/').pop(),r.status()]); });
 const wait=ms=>pg.waitForTimeout(ms);
 /* the walk needs a handle on the mockup's one code block: added here, never served by the stack */
 await pg.route(url+'?noboot',async r=>{ const resp=await r.fetch(); const h=await resp.text(); const i=h.lastIndexOf('\n}\n\n</script>'); if(i<0) throw new Error('closing block not found');
   await r.fulfill({response:resp,body:h.slice(0,i)+'\nwindow.__P={apps:()=>Object.keys(APPS),open:i=>open(i),close:i=>close(i),wins:()=>Object.keys(st.wins),ask:q=>answer(q)};\n'+h.slice(i)}); });
 await pg.goto(url+'?noboot',{waitUntil:'load'}); await wait(1500);
 res.screens.gate=await pg.evaluate(READ,'body');
 if(await pg.$('#enter')){ await pg.click('#enter',{force:true}); await wait(1200); }
 res.screens.desktop=await pg.evaluate(READ,'body');
 for(const a of await pg.evaluate('__P.apps()')){ await pg.evaluate(a=>__P.open(a),a); await wait(250);
   if((await pg.evaluate('__P.wins()')).includes(a)){ const root='.win[data-id="'+a+'"]'; res.screens['app:'+a]=await pg.evaluate(READ,root);
     const n=await pg.evaluate(([r,q])=>{ const w=document.querySelector(r); return w?w.querySelectorAll(q).length:0; },[root,TABS]);
     for(let i=0;i<n;i++){ const ok=await pg.evaluate(([r,q,i])=>{ const w=document.querySelector(r); const e=w&&w.querySelectorAll(q)[i]; if(!e) return false; e.click(); return true; },[root,TABS,i]);
       if(!ok) continue; await wait(60); if(!(await pg.$(root))) await pg.evaluate(a=>__P.open(a),a); res.screens['app:'+a+'#'+i]=await pg.evaluate(READ,root); } await pg.evaluate(a=>__P.close(a),a); await wait(120); } }
 await pg.evaluate(t=>__P.ask(t),process.env.REQUEST); await wait(1500); await pg.evaluate(()=>window.SLICE.pull()); await wait(500);
 for(const a of ['work','decide','activity','ledger']){ await pg.evaluate(a=>__P.open(a),a); await wait(400); if((await pg.evaluate('__P.wins()')).includes(a)){ res.screens['live:'+a]=await pg.evaluate(READ,'.win[data-id="'+a+'"]'); } }
 res.screens['live:desktop']=await pg.evaluate(READ,'body');
 res.faces=await pg.evaluate(()=>[...document.fonts].map(f=>f.family.replace(/"/g,'')+' '+f.weight+' '+f.status));
 await b.close(); process.stdout.write(JSON.stringify(res)); })().catch(e=>{ console.error(e); process.exit(1); });
