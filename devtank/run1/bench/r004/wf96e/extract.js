// Opens the mockup, dumps every registered setting and every Admin center page's action buttons.
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1440,height:900}});
 const errs=[]; pg.on('pageerror',e=>errs.push(String(e)));
 await pg.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await pg.goto('file://'+path.resolve(__dirname,'../../spec/mockup.html')+'?noboot'); await pg.waitForTimeout(3000);
 const out=await pg.evaluate(()=>({setx:Object.keys(SETX),pages:ADMC.pages}));
 out.defs=await pg.evaluate(()=>{const l=SETX.defs||SETX.DEFS||(SETX.all&&SETX.all())||(SETX.list&&SETX.list())||[];
   return l.map(d=>typeof d==='string'?SETX.def(d):d).map(d=>({key:d.key,label:d.label,sec:d.sec,scope:d.scope,source:d.source,adminOnly:!!d.adminOnly,bound:!!d.bind}))});
 out.actions={};
 for(const p of out.pages){
  out.actions[p.id]=await pg.evaluate(async id=>{ADMC.open(id); await new Promise(r=>setTimeout(r,700));
    const w=document.querySelector('[data-id="admincenter"]')||document; const o={};
    w.querySelectorAll('[data-ad]').forEach(e=>{const k=e.dataset.ad; const t=(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,40); o[k]=o[k]||[]; if(o[k].length<3&&!o[k].includes(t)) o[k].push(t)});
    return o},p.id);
 }
 out.errors=errs; await b.close();
 fs.writeFileSync(path.join(__dirname,'mockup_dump.json'),JSON.stringify(out,null,1));
 console.log('settings',out.defs.length,'pages',out.pages.length,'errors',errs.length);
})();
