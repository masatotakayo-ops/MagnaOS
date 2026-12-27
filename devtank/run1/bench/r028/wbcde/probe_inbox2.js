/* air-gap off, the held start approved: the next hold must show in the Inbox window as the server holds it */
const L=require(process.env.DEPLOY+'/places_lib.js');
(async()=>{ const b=await L.start(), ada=await L.signIn(b,'omar','plant'), lena=await L.signIn(b,'lena','plant');
 console.log('airgap off', JSON.stringify(await L.api(ada,'/settings',{key:'sys.airgap',value:false})));
 await L.show(lena,'inbox');
 const [,s]=await L.api(ada,'/state?desktop=plant'); for(const id of s.open) console.log('approve',id,(await L.api(ada,'/decide',{desktop:'plant',id,decision:'approve'}))[0]);
 for(let i=0;i<14;i++){ const [code,v]=await L.api(lena,'/inbox?desktop=plant');
  const rows=await lena.locator('.win [data-pl="inbox"] [data-pl-item="decide"]').allInnerTexts();
  console.log(i, code, 'server holds', JSON.stringify((v.items||[]).filter(m=>m.source==='decide').map(m=>m.subject.slice(0,40))), 'window', await lena.locator('.win [data-pl="inbox"]').count(), 'rows', JSON.stringify(rows.map(t=>t.replace(/\s+/g,' ').slice(0,90))));
  await lena.waitForTimeout(2500); if(i===2) await L.show(lena,'inbox'); }
 console.log('page errors', JSON.stringify(L.errs)); L.done(); await b.close(); })().catch(e=>{ console.log('crash '+e); process.exit(1); });
