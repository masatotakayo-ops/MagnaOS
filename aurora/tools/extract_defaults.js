// Fresh browser, no saved state: dump every setting's effective default, its type, choices and lock.
// Usage: node extract_defaults.js SPEC_FOLDER [OUT_FILE]
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const spec=process.argv[2];
 const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1440,height:900}});
 await pg.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await pg.goto('file://'+path.join(spec,'mockup.html')+'?noboot'); await pg.waitForTimeout(4000);
 const out=await pg.evaluate(()=>SETX.defs.map(d=>({key:d.key,type:d.type,get:SETX.get(d.key),def:d.def===undefined?null:d.def,
   bound:!!d.bind,opts:d.type==='select'?d.opts.map(o=>o.v):null,free:!!d.free,min:d.min??null,max:d.max??null,step:d.step??null,locked:!!SETX.isLocked(d.key)})));
 await b.close(); out.sort((a,c)=>a.key<c.key?-1:1);
 fs.writeFileSync(process.argv[3]||path.join(__dirname,"..","aurora_contracts","data","mockup_defaults.json"),JSON.stringify(out,null,1)+'\n');
 console.log('settings',out.length,'locked',out.filter(d=>d.locked).length);
})();
