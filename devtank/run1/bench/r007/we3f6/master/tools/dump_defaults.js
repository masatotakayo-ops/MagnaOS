// Ask the running mockup for every setting's default. Usage: node dump_defaults.js MOCKUP.html OUT.json
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const [mock,out]=process.argv.slice(2);
 const b=await chromium.launch();
 try{
  const pg=await b.newPage({viewport:{width:1440,height:900}});   // new profile: no stored state
  await pg.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
  await pg.goto('file://'+path.resolve(mock)+'?noboot');
  await pg.waitForFunction(()=>window.SETX&&SETX.defs.length>=92,null,{timeout:60000});
  await pg.waitForTimeout(3000);
  const rows=await pg.evaluate(()=>SETX.defs.map(d=>({key:d.key,type:d.type,declared:d.def===undefined?null:d.def,
    bound:!!d.bind,shown:SETX.get(d.key)===undefined?null:SETX.get(d.key),options:(d.opts||[]).map(o=>o.v),
    min:d.min??null,max:d.max??null,free:!!d.free,sampleLock:!!SETX.locks[d.key]})));
  fs.writeFileSync(out,JSON.stringify(rows.sort((a,b)=>a.key<b.key?-1:1),null,1)+'\n');
  console.log('settings',rows.length);
 } finally { await b.close(); }
})().catch(e=>{console.error(e);process.exit(1)});
