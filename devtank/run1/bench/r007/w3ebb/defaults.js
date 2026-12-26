// Load the mockup (?noboot) and print every registered setting's starting value.
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1440,height:900}});
 await pg.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await pg.goto('file://'+path.resolve(__dirname,'../../spec/mockup.html')+'?noboot'); await pg.waitForTimeout(3000);
 const out=await pg.evaluate(()=>SETX.defs.map(d=>{let v=SETX.get(d.key); let how=d.bind?'bind':'def';
   if(v===undefined&&d.val!==undefined){v=d.val;how='val'}
   return {key:d.key,how,type:d.type,value:v===undefined?null:v,undef:v===undefined,opts:(d.opts||[]).map(o=>o.v)}}));
 await b.close(); fs.writeFileSync(path.join(__dirname,'defaults.json'),JSON.stringify(out,null,1)); console.log(out.length,'settings');})();
