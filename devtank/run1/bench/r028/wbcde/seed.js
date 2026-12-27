/* live stack: the admin approves the held group on the plant desktop and a member posts and starts a meeting, through the API */
const {chromium}=require('playwright');
(async()=>{ const b=await chromium.launch({args:['--no-proxy-server']});
 const as=async who=>{ const c=await b.newContext(), p=await c.newPage(); await p.goto(process.env.BASE+'/'); await p.fill('[name=username]',who); await p.fill('[name=password]',process.env.PW); await Promise.all([p.waitForNavigation(),p.click('button[type=submit]')]); await p.waitForTimeout(1000); return p; };
 const call=(p,path,body)=>p.evaluate(async([path,body])=>{ const r=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined); return [r.status,await r.json()]; },[path,body]);
 const boss=await as('omar'), lena=await as('lena');
 console.log('airgap off', JSON.stringify(await call(boss,'/settings',{key:'sys.airgap',value:false})).slice(0,200)); const board=(await call(boss,'/board?desktop=plant'))[1];
 console.log('holds', JSON.stringify(board.decide.map(d=>[d.id,d.title,d.may_approve])));
 const g=board.decide.find(d=>/Make the private group/.test(d.title));
 if(g) console.log('approve', JSON.stringify(await call(boss,'/decide',{desktop:'plant',id:g.id,decision:'approve'})));
 const t=(await call(lena,'/team?desktop=plant'))[1]; console.log('groups', JSON.stringify(t.groups.map(x=>x.name)));
 if(t.groups.length) console.log('post', (await call(lena,'/team/post',{desktop:'plant',group:t.groups[0].slug,text:'Oven two is back.'}))[0]);
 const meet=await call(lena,'/meeting/start',{desktop:'plant',name:'standup'}); console.log('meeting', JSON.stringify(meet)); const gr=await call(boss,'/team/group',{desktop:'plant',name:'Line two',people:['lena'],agents:['yield-analyst']}); console.log('group', JSON.stringify(gr)); if(gr[0]===200){ console.log('approve', JSON.stringify(await call(boss,'/decide',{desktop:'plant',id:gr[1].held,decision:'approve'}))); console.log('post', JSON.stringify(await call(lena,'/team/post',{desktop:'plant',group:'line-two',text:'Oven two is back.'}))); console.log('meeting', JSON.stringify(await call(lena,'/meeting/start',{desktop:'plant',name:'standup'}))); }
 console.log('holds after', (await call(boss,'/board?desktop=plant'))[1].decide.length);
 await b.close(); })().catch(e=>{ console.log(String(e)); process.exit(1); });
