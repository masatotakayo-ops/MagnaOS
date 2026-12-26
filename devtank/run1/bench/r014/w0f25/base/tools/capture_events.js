// Run the corrected mockup, drive its event sites, and save every payload it really emits.
// Usage: node capture_events.js <mockup.html> <out.json>
const path=require('path'),fs=require('fs'),{execSync}=require('child_process');
const {chromium}=require(path.join(execSync('npm root -g').toString().trim(),'playwright'));
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1440,height:900}});
 await p.route('**/*',r=>/^(file|data):/.test(r.request().url())?r.continue():r.abort());
 await p.goto('file://'+path.resolve(process.argv[2])+'?noboot'); await p.waitForTimeout(2500);
 await p.evaluate(()=>{ window.SEEN=[]; AUR.on('*',e=>SEEN.push({type:e.type,data:JSON.parse(JSON.stringify(e.data))})); });
 const step=async(f,ms=400)=>{ try{ await p.evaluate(f); }catch(e){ console.error('step failed: '+e.message.split('\n')[0]); } await p.waitForTimeout(ms); };
 await step(()=>AUR.cmds.flatMap(f=>f()||[]).filter(c=>/demo event|budget warning|policy block/i.test(c.l)).forEach(c=>c.r()),2000);
 await step(()=>SETX.set('me.sound',false));
 await step(()=>TEACH.start(),6000); await step(()=>TEACH.finish(),6000);
 await step(()=>TEACH.start(),3500); await step(()=>TEACH.discard());
 await step(()=>TEACH.switchTo(1),1500); await step(()=>TEACH.switchTo(0),1500);
 await step(()=>WIZ.open('company'),600); await step(()=>WIZ.finish(),800);
 const click=async sel=>{ await step('(()=>{const e=document.querySelector('+JSON.stringify(sel)+'); if(!e) throw new Error("no "+'+JSON.stringify(sel)+'); e.click();})()'); };
 await step(()=>open('groups'),1500);
 for(let i=0;i<3;i++) await click('[data-tmrxadd]');
 await step(()=>open('inbox'),1500);
 await click('[data-ucact="job"]:not([disabled])');
 const out=await p.evaluate(()=>SEEN);
 fs.writeFileSync(process.argv[3],JSON.stringify(out,null,1)+'\n'); console.log('captured',out.length,'events of',new Set(out.map(e=>e.type)).size,'types'); await b.close();
})();
