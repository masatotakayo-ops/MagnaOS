// Writes data/setting_types.json from the running mockup. Usage: node dump_types.js SPEC_FOLDER [--check]
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const b=await chromium.launch(); const pg=await b.newPage();
 await pg.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await pg.goto('file://'+path.resolve(process.argv[2],'mockup.html')+'?noboot'); await pg.waitForTimeout(4000);
 const defs=await pg.evaluate(()=>SETX.defs.map(d=>({key:d.key,type:d.type,opts:d.type==='select'?d.opts.map(o=>o.v):null,free:!!d.free,min:d.min??null,max:d.max??null,step:d.step??null})));
 await b.close();
 const out={}; defs.sort((a,c)=>a.key<c.key?-1:1).forEach(d=>{
  out[d.key]= d.key==='aur.gate' ? {kind:'fixed',value:true}            // constitution III: the gate has no off switch
   : d.type==='toggle' ? {kind:'bool'} : d.type==='text' ? {kind:'text'}
   : d.type==='range' ? {kind:'range',min:d.min,max:d.max,step:d.step}
   : d.free ? {kind:'minutes'} : {kind:'choice',of:d.opts};});
 const text=JSON.stringify(out,null,1)+'\n', file=path.join(__dirname,'..','aurora_contracts','data','setting_types.json');
 if(process.argv[3]==='--check'){const same=fs.readFileSync(file,'utf8')===text; console.log('setting_types.json',same?'matches the mockup':'DRIFTED'); process.exit(same?0:1);}
 fs.writeFileSync(file,text); console.log('settings',defs.length);
})();
