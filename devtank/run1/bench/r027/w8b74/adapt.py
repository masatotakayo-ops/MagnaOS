def rep(p, a, b, n=1):
    s = open(p).read(); assert s.count(a) == n, (p, a, s.count(a)); open(p, 'w').write(s.replace(a, b))
rep('places_lib.js', '// Shared by backing.js and live_places.js:', '// Shared by places_backing.js and places_check.js:')
rep('places_backing.js', "require('./lib')", "require('./places_lib')")
P = 'places_check.js'
rep(P, "require('./lib')", "require('./places_lib')")
rep(P, "const STORY=", "const BOSS=process.env.BOSS||'ada';   // the admin of Plant: 'ada' on the seeded realm, the Owner on a wizard-built one\nconst STORY=")
rep(P, "L.signIn(b,'ada','plant')", "L.signIn(b,BOSS,'plant')")
rep(P, """ await until(ada,async()=>(await api(ada,'/state?desktop=plant'))[1].open.length>0); ok('the Plant group set-up is approved by an admin', (await approve())>0);""",
""" if(process.env.USED) await approve();   // an earlier stage set the group up: decide whatever still waits
 else { await until(ada,async()=>(await api(ada,'/state?desktop=plant'))[1].open.length>0); ok('the Plant group set-up is approved by an admin', (await approve())>0); }""")
rep(P, "drop('ada',", "drop(BOSS,", 2)
A = 'admin_check.js'
rep(A, "const [ip,mip,mode]=process.argv.slice(2), {CODE,PW,SAVE,SHOTS}=process.env,", "const [ip,mip,mode]=process.argv.slice(2), {CODE,PW,SAVE,SHOTS}=process.env, DESK=process.env.DESK||'lab',")
rep(A, """async function doors(c){ const out={};
 for(const [n,m,p,body] of [['state','GET','/state?desktop=lab'],['admin','GET','/admin'],['ask','POST','/say',{text:'why is rain wet',desktop:'lab'}],
   ['budget','POST','/budget',{desktop:'lab',amount:999}],""", """const WINDOWS=['team','meetings','inbox','calendar','files'];     // the doors the other merged entries added
async function doors(c){ const out={};
 for(const [n,m,p,body] of [...WINDOWS.map(w=>[w,'GET','/'+w+'?desktop='+DESK]),
   ['group','POST','/team/group',{desktop:DESK,name:'zz door'}],['room','POST','/meeting/token',{desktop:DESK,room:'zz'}],
   ['save','POST','/files',{desktop:DESK,project:'home',path:'door.txt',content:'x'}],['book','POST','/calendar',{desktop:DESK,title:'door',people:[],start:4000000000,end:4000000600}],
   ['state','GET','/state?desktop='+DESK],['admin','GET','/admin'],['ask','POST','/say',{text:'why is rain wet',desktop:DESK}],
   ['budget','POST','/budget',{desktop:DESK,amount:999999}],""")
rep(A, "['role','POST','/admin/role',{user:'x',role:'Viewer'}]", "['role','POST','/admin/role',{user:'x',role:'Viewer'}]", 1)
s = open(A).read()
head, rest = s.split("async function main(b){", 1)
head = head.replace("""'[data-adm-desk="lab"] [data-adm-spent]'""", "`[data-adm-desk=\"${DESK}\"] [data-adm-spent]`")
head = head.replace("""await pg.waitForFunction(s=>document.querySelector('[data-adm-desk="lab"] [data-adm-spent]').textContent!==s, spent);""",
                    """await pg.waitForFunction(([s,d])=>document.querySelector(`[data-adm-desk="${d}"] [data-adm-spent]`).textContent!==s, [spent,DESK]);""")
# fold: the same law on a wizard-built stack that other stages have already used (no Admins yet)
fold = r'''/* mode fold: the wizard's people (no Admin among them). The Owner makes moe an Admin in the window, then demotes him. */
async function fold(b){
 const omar=await signIn('omar'), lena=await signIn('lena');
 const held=await raw('POST','/budget',omar.access,{desktop:DESK,amount:100000}); await raw('POST','/decide',omar.access,{desktop:DESK,id:held[1].held,decision:'approve'});
 let d=await doors(lena.access); ok('Member: admin, role, budget, and setting doors refused', d.admin[0]===403&&d.role[0]===409&&d.budget[0]===409&&d.setting[0]===409&&d.ask[0]===200, codes(d));
 const lp=await open_(b,'lena'); await openSettings(lp); await lp.waitForTimeout(1500);
 ok('Member: no Admin center button is offered', await lp.locator('[data-adm-open]').count()===0); await lp.context().close();
 const pg=await openAdmin(b);
 const shown=await pg.$$eval('[data-adm-user]',l=>l.map(e=>e.dataset.admUser+'='+e.querySelector('[data-adm-role]').textContent+(e.querySelector('select')?'+':'')).sort());
 ok('Admin window lists the 5 wizard people; the Owner is offered no change of himself', JSON.stringify(shown)===JSON.stringify(['lena=Member+','moe=Member+','omar=Owner','pete=Member+','vic=Viewer+']), shown.join(' '));
 const row=`[data-adm-desk="${DESK}"]`, limit=()=>pg.textContent(row+' [data-adm-limit]');
 const budget=async v=>{ await pg.fill(row+' input',String(v)); await pg.click(row+' [data-adm-do="budget"]'); await pg.waitForSelector(row+' [data-adm-do="byes"]'); };
 const yes=async()=>{ await Promise.all([pg.waitForResponse(x=>x.url().endsWith('/decide')), pg.click(row+' [data-adm-do="byes"] >> nth=-1')]); await pg.waitForTimeout(800); };
 const ask=()=>raw('POST','/say',lena.access,{text:'why is the sky blue',desktop:DESK});
 const up=await setRole(pg,'moe','Admin',ask); ok('a wizard-made Member is made an Admin in the window', up.code===200&&up.asked.includes('Member to Admin'), up.code+' '+up.asked);
 await pg.waitForFunction(()=>document.querySelector('[data-adm-user="moe"] [data-adm-role]').textContent==='Admin',null,{timeout:20000}).catch(()=>{});
 ok('window shows moe as Admin, from Keycloak', await roleIn(pg,'moe')==='Admin', await roleIn(pg,'moe'));
 ok('3 desktop rows show budget and spend', (await pg.locator('[data-adm-desk]').count())===3, DESK+' limit '+await limit());
 await budget(0); let a=await ask(); ok('budget held, not yet applied: the next job still runs', a[0]===200, a[0]);
 const n0=await asked(); await yes();
 await pg.waitForFunction(d=>document.querySelector(`[data-adm-desk="${d}"] [data-adm-limit]`).textContent==='0',DESK,{timeout:15000}).catch(()=>{});
 ok('after the yes the window shows the new budget', await limit()==='0', await limit());
 const got=[]; for(let i=0;i<3;i++) got.push(await ask());
 ok('lowered budget: 3 of 3 next jobs refused', got.every(x=>x[0]===409&&/desktop budget/.test(x[1].error)), got.map(x=>x[0]).join(',')+' '+got[0][1].error);
 ok('lowered budget: the model was asked 0 more times', await asked()===n0, (await asked()-n0));
 await budget(100000); await yes(); a=await ask(); ok('raised budget: the next job runs again', a[0]===200&&await asked()===n0+1, a[0]+', model asks +'+(await asked()-n0));
 const moe=await signIn('moe');
 d=await doors(moe.access); ok('control, moe as Admin: admin, ask, budget, setting, and the 5 window reads accepted', ['admin','ask','budget','setting',...WINDOWS].every(k=>d[k][0]===200), codes(d));
 await raw('POST','/settings',(await signIn('omar')).access,{key:'sys.airgap',value:false});
 const ch=await setRole(pg,'moe','Viewer',ask);
 ok('the request is the one picked', ch.asked.includes('Admin to Viewer'), ch.asked);
 d=await doors(moe.access); const left=claims(moe.access).exp-Math.floor(Date.now()/1000), N=Object.keys(d).length;
 ok('the Admin window approve answers 200', ch.code===200);
 ok('moe demoted: his old token is refused on '+N+' of '+N+' doors at once, the merged windows included', Object.values(d).every(v=>v[0]===401&&/your role changed/.test(v[1])), codes(d));
 ok('that old token still says Admin and has time left', claims(moe.access).realm_access.roles.includes('Admin')&&left>0, 'expires in '+left+' s');
 const page=await raw('GET','/',moe.access,null,'text/html'); ok('old token gets the sign-in page, not the workspace', /Sign in to AURORA/.test(String(page[1])), page[0]);
 const ren=await raw('POST','/signin/renew',moe.refresh,{}); const fresh=(ren[2].find(x=>x.startsWith('aurora_token='))||'').split(';')[0];
 ok('renewal gives a token with the new role', ren[0]===200&&claims(fresh).realm_access.roles.includes('Viewer')&&!claims(fresh).realm_access.roles.includes('Admin'), ren[0]);
 d=await doors(fresh); ok('moe renewed as Viewer: reads, and changes nothing', d.state[0]===200&&d.inbox[0]===200&&d.admin[0]===403&&['ask','budget','setting','role','save','book','group'].every(k=>d[k][0]>=400&&d[k][0]<500), codes(d));
 await pg.waitForFunction(()=>document.querySelector('[data-adm-user="moe"] [data-adm-role]').textContent==='Viewer',null,{timeout:20000}).catch(()=>{}); ok('window shows moe as Viewer, from Keycloak', await roleIn(pg,'moe')==='Viewer', await roleIn(pg,'moe'));
 if(SHOTS) await pg.screenshot({path:SHOTS+'/admin.png'});
 fs.writeFileSync(SAVE,moe.access);
}
'''
rest = rest.replace("await ({main,again,pick,plant})[mode](b)", "await ({main,again,pick,plant,fold})[mode](b)")
rest = rest.replace("after a slice restart the old token is still refused on 7 of 7'", "after a slice restart the old token is still refused on every door'")
rest = rest.replace("{text:'why is snow white',desktop:'lab'}", "{text:'why is snow white',desktop:DESK}")
open(A, 'w').write(head + fold + "async function main(b){" + rest)
