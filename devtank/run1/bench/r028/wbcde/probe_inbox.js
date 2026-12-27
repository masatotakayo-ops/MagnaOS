/* the first steps of places_check.js, with what the server holds and what the Inbox window shows, side by side */
const L=require(process.env.DEPLOY+'/places_lib.js');
const STORY='Chase the delayed shipment in line3_shipment.json with SolderCo and tell Plant leads';
(async()=>{ const b=await L.start(), ada=await L.signIn(b,'omar','plant'), lena=await L.signIn(b,'lena','plant');
 await L.show(lena,'inbox');
 const approve=async()=>{ const [,s]=await L.api(ada,'/state?desktop=plant'); for(const id of s.open) await L.api(ada,'/decide',{desktop:'plant',id,decision:'approve'}); return s.open.length; };
 await L.until(ada,async()=>(await L.api(ada,'/state?desktop=plant'))[1].open.length>0); console.log('set-up approved', await approve());
 console.log('say', JSON.stringify(await L.api(lena,'/say',{desktop:'plant',text:STORY})));
 await L.show(lena,'inbox');
 for(let i=0;i<12;i++){ const [code,v]=await L.api(lena,'/inbox?desktop=plant');
  console.log(i, code, 'server holds', JSON.stringify((v.items||[]).filter(m=>m.source==='decide').map(m=>m.subject.slice(0,50))), 'window decide rows', await lena.locator('.win [data-pl="inbox"] [data-pl-item="decide"]').count(), 'window', await lena.locator('.win [data-pl="inbox"]').count());
  await lena.waitForTimeout(2500); }
 console.log('page errors', JSON.stringify(L.errs)); L.done(); await b.close(); })().catch(e=>{ console.log('crash '+e); process.exit(1); });
