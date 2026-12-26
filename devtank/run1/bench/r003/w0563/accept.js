// Acceptance test per feature. S: the screen named in features.json opens. A: asking routes to that screen or does it.
// Usage: node accept.js [mockup.html]. For AURORA: expose window.__m() -> {APPS, st, open, route(q) -> {act,t}} and pass its URL.
const {chromium}=require('/opt/node22/lib/node_modules/playwright'); const fs=require('fs'), path=require('path'), os=require('os');
const W=__dirname, SPEC=path.join(W,'../../spec'); const src=process.argv[2]||path.join(SPEC,'mockup.html');
(async()=>{
 const F=require(path.join(SPEC,'features.json')), Q=require(path.join(W,'phrases.json'));
 let url=src, tmp;
 if(!/^https?:/.test(src)){ let h=fs.readFileSync(src,'utf8'); if(!h.includes('window.__m=')) h=h.replace('\nfunction chatDraw(){','\nwindow.__m=()=>({APPS,st,open,route});\nfunction chatDraw(){');
   tmp=fs.mkdtempSync(path.join(os.tmpdir(),'acc-')); fs.writeFileSync(path.join(tmp,'m.html'),h); url='file://'+path.join(tmp,'m.html'); }
 const b=await chromium.launch(); const rows=[];
 for(const f of F){
   const ctx=await b.newContext({viewport:{width:1400,height:900}}); const p=await ctx.newPage();
   await p.goto(url+'?noboot'); await p.waitForFunction('typeof window.__m=="function"',null,{timeout:8000}); await p.waitForTimeout(1500);
   rows.push(await p.evaluate(async ([id,scr,q])=>{ const m=window.__m(); let r={}; try{ r=m.route(q)||{}; }catch(e){ r={t:'error '+e.message}; }
     let S=false; try{ const known=!!m.APPS[scr]; m.open(scr); await new Promise(z=>setTimeout(z,900)); const w=scr==='aurora'?Object.values(m.st.wins)[0]:m.st.wins[scr]; S=known&&!!w&&w.textContent.trim().length>40; }catch(e){}  /* aurora opens a family window */
     const A=r.act===scr?'screen':/^The Analyst has this/.test(r.t||'')?'fallback':/^Done/.test(r.t||'')?'done':'other';
     return {id,S,A,act:r.act||'',reply:(r.t||'').slice(0,70)}; },[f.id,f.mockup,Q[f.id]])); await ctx.close();
 }
 await b.close(); if(tmp) fs.rmSync(tmp,{recursive:true,force:true});
 for(const r of rows) console.log(`${r.id.padEnd(13)} S=${r.S?'pass':'FAIL'} A=${r.A==='screen'||r.A==='done'?'pass':'FAIL'} (${r.A} ${r.act}) ${r.reply}`);
 const n=k=>rows.filter(k).length;
 console.log(`screens ${n(r=>r.S)}/55; ask reaches screen ${n(r=>r.A==='screen')}, says done ${n(r=>r.A==='done')}, other answer ${n(r=>r.A==='other')}, generic fallback ${n(r=>r.A==='fallback')}`);
 process.exit(rows.every(r=>r.S&&(r.A==='screen'||r.A==='done'))?0:1);
})();
