// node team_check.js <url> <password> <compose project> [shots]: People, Groups, Agents on Buzz and Meetings on
// LiveKit, driven in a real browser. What the screen says is compared with the relay, read separately.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {execFileSync,spawnSync}=require('child_process');
const [url,PW,PROJECT,SHOTS]=process.argv.slice(2);
const MO=process.env.MO||'mo', ADMIN=process.env.ADMIN||'ada', HERE=__dirname, ASK='@Yield Analyst what is late on Line 2 zq7?', HELLO='Morning, Line two zq7';
const SAMPLE=/Oven 2 alarmed|Fabline|Line 3 yield|Sofia|Kenji|Codex|Supplier review|Morning Mei/i;
let fails=0; const ok=(n,c,x='')=>{ if(!c) fails++; console.log((c?'PASS':'FAIL')+'  '+n+(x?'  ('+String(x).slice(0,260)+')':'')); };
const compose=a=>execFileSync('docker',['compose','-p',PROJECT,'-f',HERE+'/compose.yaml','--env-file',HERE+'/.env',...a],{encoding:'utf8'});
/* The relay read without team.py or the browser: a member's signed query from inside the slice container. */
const relay=()=>JSON.parse(compose(['exec','-T','slice','python','-c',`
import json; from aurora_slice import buzz_live
b=buzz_live.LiveBuzz(namespace="plant"); c=b.channel("line-two")
ev=b.post("/query",[{"kinds":[39000]},{"kinds":[39002]},{"#h":[c],"kinds":[9]}],"${ADMIN}")[1]
m=[e for e in ev if e["kind"]==39000 and ["d",c] in e["tags"]]
print(json.dumps({"meta":m and m[-1]["tags"],"agent":b.pubkey("yield-analyst"),"msgs":[[e["pubkey"],e["content"],e["id"]] for e in ev if e["kind"]==9]}))`]));

async function person(b,user,desk='plant'){
 const c=await b.newContext({viewport:{width:1440,height:900}}); const p=await c.newPage(); const errors=[], outside=[];
 p.on('pageerror',e=>errors.push(String(e))); p.on('console',m=>{ if(m.type()==='error') errors.push(m.text()+' '+(m.location().url||'')); });
 p.on('request',r=>{ const u=r.url(); if(!u.startsWith(url)&&!/^(data|blob):/.test(u)) outside.push(u); });
 await p.goto(url+'/?noboot'); await p.fill('[name=username]',user); await p.fill('[name=password]',PW);
 await Promise.all([p.waitForNavigation(),p.click('button')]); errors.length=0;
 await p.goto(url+'/?noboot&desktop='+desk); await p.waitForFunction(()=>window.SLICE); await p.click('#enter'); await p.waitForTimeout(1800);
 return {c,p,errors,outside};
}
const show=async(p,app)=>{ await p.evaluate(()=>document.querySelectorAll('.win [data-close]').forEach(b=>b.click())); await p.waitForTimeout(500);
 await p.evaluate(a=>{ const b=document.createElement('button'); b.dataset.liveOpen=a; document.body.appendChild(b); b.click(); b.remove(); },app); await p.waitForTimeout(900); };
const text=(p,app)=>p.evaluate(a=>{ const e=document.querySelector(`.win [data-live="${a}"]`); return e?e.innerText.replace(/\s+/g,' '):''; },app);
const until=async(fn,secs=40)=>{ const t=Date.now(); for(;;){ let v=false; try{ v=await fn(); }catch(e){} if(v||Date.now()-t>secs*1000) return v; await new Promise(r=>setTimeout(r,700)); } };
const approve=async(p,re)=>{ await show(p,'decide'); const card=p.locator('.win [data-slice]').filter({hasText:re}).first();
 await card.waitFor({timeout:30000}); await card.locator('[data-slice-ok]').click(); await p.waitForTimeout(2500); };
const api=(p,path,body)=>p.evaluate(async([path,body])=>{ const r=await fetch(path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:undefined); return [r.status,await r.json()]; },[path,body]);

(async()=>{
 const b=await chromium.launch({args:['--no-proxy-server']});
 const ada=await person(b,ADMIN); const A=ada.p;
 await show(A,'groups'); await until(async()=>(await text(A,'groups')).includes('New group'));
 ok('Groups is the live screen, with no mockup people or messages', (await text(A,'groups')).includes('New group')&&!SAMPLE.test(await A.locator('.win').last().innerText()), (await text(A,'groups')).slice(0,120));
 await A.fill('[data-t-in="gname"]','Line two'); await A.check('[data-t-pick="lena"]').catch(()=>{}); 
 const picked=await A.locator('[data-t-pick="lena"]').count();
 await A.click('[data-t-form="group"] button.btn'); await A.waitForTimeout(2500);
 ok('a group made in the interface waits: nothing in Buzz yet', !relay().meta.length, JSON.stringify(relay().meta));
 await approve(A,/Make the private group Line two/);
 let r=relay(); const flat=JSON.stringify(r.meta||[]);
 ok('after the yes, the relay holds it as a private stream', flat.includes('["private"]')&&flat.includes('["t","stream"]')&&flat.includes('["name","Line two"]'), flat);
 await show(A,'groups'); await until(async()=>(await A.locator('.win [data-t="group"]').count())>0);
 await A.locator('.win [data-t="group"]').filter({hasText:'Line two'}).click(); 
 ok('the screen shows the group from Buzz with its agent', await until(async()=>/Private stream in Buzz/.test(await text(A,'groups'))&&/Yield Analyst/.test(await text(A,'groups'))), (await text(A,'groups')).slice(0,200));
 await A.fill('[data-t-in="draft"]',HELLO); await A.press('[data-t-in="draft"]','Enter');
 ok('a typed message is in Buzz and shows verified', await until(async()=>relay().msgs.some(m=>m[1]===HELLO)&&(await A.locator('.win [data-msg][data-from="'+ADMIN+'"] [data-verified="true"]').count())===1));
 await A.fill('[data-t-in="draft"]',ASK); await A.press('[data-t-in="draft"]','Enter');
 const held=await until(async()=>(await api(A,'/board?desktop=plant'))[1].decide.find(d=>/asks to post in Line two/.test(d.title)),60);
 r=relay(); ok('the agent post waits in Decide, nothing signed by the agent in Buzz', !!held&&!r.msgs.some(m=>m[0]===r.agent), held&&held.title);
 const draft=held?held.body:'';
 /* the approve control is offered only to who may: a plant member who did not ask sees the hold and no button */
 const other=await person(b,MO); await show(other.p,'decide'); await other.p.waitForTimeout(3000);
 const seen=await other.p.locator('.win [data-live="decide"]').innerText(), btns=await other.p.locator('.win [data-slice-ok]').count();
 const tried=held?await api(other.p,'/decide',{desktop:'plant',id:held.id,decision:'approve'}):[0];
 ok('a Member who did not ask: the post is listed, no approve control, the API refuses', /Line two/.test(seen)&&btns===0&&tried[0]===409&&!relay().msgs.some(m=>m[0]===r.agent), btns+' '+JSON.stringify(tried)); await other.c.close();
 await approve(A,/asks to post in Line two/);
 r=relay(); const sent=r.msgs.filter(m=>m[0]===r.agent);
 ok('after the yes, exactly the approved bytes are in Buzz, signed by the agent key', sent.length===1&&sent[0][1]===draft, JSON.stringify(sent).slice(0,200));
 await show(A,'groups'); await A.locator('.win [data-t="group"]').filter({hasText:'Line two'}).click();
 const card=A.locator('.win [data-msg][data-from="yield-analyst"]');
 ok('the agent post shows in the group screen with a verified signature', await until(async()=>(await card.count())===1&&(await card.innerText()).includes('Signature verified')&&(await card.innerText()).includes('Agent')&&(await card.innerText()).includes(r.agent.slice(0,16))), (await card.count())?await card.innerText():'no card');
 let led=(await api(A,'/board?desktop=plant'))[1];
 ok('the desktop Ledger has the post, and every signature verifies', led.chain_ok&&led.entries.some(e=>e.type==='message.post'&&e.actor==='yield-analyst'), led.entries.slice(0,4).map(e=>e.type+':'+e.actor).join(' '));
 if(SHOTS) await A.screenshot({path:SHOTS+'/groups.png'});
 await show(A,'people'); ok('People lists the members Buzz has', await until(async()=>/lena/i.test(await text(A,'people'))&&/Line two/.test(await text(A,'people'))), (await text(A,'people')).slice(0,200));
 await show(A,'agents'); ok('Agents lists the agent with its Buzz groups', await until(async()=>/Yield Analyst [^A]*Line two/.test(await text(A,'agents'))), (await text(A,'agents')).slice(0,200));
 /* a second person, not an admin */
 const lena=await person(b,'lena'); const L=lena.p;
 await show(L,'groups'); ok('a member of the group sees it and its messages', await until(async()=>(await L.locator('.win [data-t="group"]').filter({hasText:'Line two'}).count())===1));
 const no=await api(L,'/team/group',{desktop:'plant',name:'Lena only'}); ok('a Member cannot make a group: the server refuses', no[0]===409&&/may not access/.test(no[1].error), JSON.stringify(no));
 lena.errors.length=0;
 const mo=await person(b,MO); const mt=await api(mo.p,'/team?desktop=plant');
 ok('a plant member outside the group sees neither it nor its messages', mt[0]===200&&!JSON.stringify(mt[1]).includes(HELLO)&&!mt[1].groups.some(g=>g.name==='Line two'), JSON.stringify(mt[1].groups.map(g=>g.name)));
 const pete=await person(b,'pete','finance'); const pt=await api(pete.p,'/team?desktop=plant'); ok('a person on another desktop is refused', pt[0]===403, pt[0]);
 /* meetings */
 await show(A,'meetings'); await A.fill('[data-t-in="name"]','Standup zq7'); await A.press('[data-t-in="name"]','Enter');
 const room='plant-standup-zq7', rc=A.locator(`.win [data-room="${room}"]`);
 ok('a meeting started in the interface is a running LiveKit room', await until(async()=>(await rc.count())===1&&(await rc.innerText()).includes('Running')&&(await rc.innerText()).includes('nobody')), (await rc.count())?await rc.innerText():'');
 await rc.locator('[data-t="invite"]').click();
 ok('invited, not yet joined: the screen says waiting, not joined', await until(async()=>(await rc.locator('[data-waiting]').count())===1&&!(await rc.innerText()).includes('Yield Analyst joined')));
 const {spawn}=require('child_process'); let out='';
 const runner=spawn('python3',['-B',HERE+'/agent_runner.py',PROJECT,ADMIN,'plant','12000'],{stdio:['ignore','pipe','pipe']}); runner.stdout.on('data',d=>out+=d); runner.stderr.on('data',d=>out+=d);
 const done=new Promise(res=>runner.on('close',res));
 ok('the agent is shown in the room while it is connected', await until(async()=>/In the room now: Yield Analyst/.test(await rc.innerText())));
 if(SHOTS) await A.screenshot({path:SHOTS+'/meeting.png'});
 ok('the join shows in the meeting screen with its Ledger entry', await until(async()=>/Yield Analyst joined[^]*Ledger entry \d+/.test(await rc.innerText())), (await rc.innerText()).replace(/\s+/g,' '));
 await done; ok('the runner made a real media join', /connected/.test(out), out.trim().slice(-200));
 led=(await api(A,'/board?desktop=plant'))[1];
 const shown=Number(((await rc.innerText()).match(/Ledger entry (\d+)/)||[])[1]);
 ok('that entry number is a signed meeting.join in the desktop Ledger', led.entries.some(e=>e.seq===shown&&e.type==='meeting.join'&&e.actor==='yield-analyst'), shown);
 await show(A,'ledger'); ok('and the Ledger screen shows it', await until(async()=>/meeting\.join/.test(await text(A,'ledger'))));
 /* two controls: with the data blocked, the screen must not keep or invent anything */
 await show(A,'groups'); await until(async()=>(await A.locator('.win [data-msg]').count())>0);
 await A.route(/\/team(\?|$)/,x=>x.abort());
 ok('GET /team blocked: unavailable, no group, no message', await until(async()=>/cannot be reached/.test(await text(A,'groups')))&&(await A.locator('.win [data-msg], .win [data-t="group"]').count())===0, (await text(A,'groups')).slice(0,120));
 await A.unroute(/\/team(\?|$)/);
 await show(A,'meetings'); await until(async()=>(await rc.count())===1); await A.route(/\/meetings(\?|$)/,x=>x.abort());
 ok('GET /meetings blocked: unavailable, no room', await until(async()=>/cannot be reached/.test(await text(A,'meetings')))&&(await A.locator('.win [data-room]').count())===0);
 await A.unroute(/\/meetings(\?|$)/);
 compose(['stop','buzz']); await show(A,'groups');
 ok('Buzz stopped: the group screen says unavailable and keeps nothing', await until(async()=>/cannot be reached/.test(await text(A,'groups')),40)&&(await A.locator('.win [data-msg]').count())===0, (await text(A,'groups')).slice(0,120));
 compose(['start','buzz']);
 ok('Buzz back: the messages return', await until(async()=>(await A.locator('.win [data-msg]').count())>=2||((await A.locator('.win [data-t="group"]').filter({hasText:'Line two'}).click({timeout:500}).catch(()=>{})),false),60));
 const words=[]; for(const a of ['people','groups','agents','meetings']){ await show(A,a); await A.waitForTimeout(1200); const t=await text(A,a); if(!t||/\u2014|\s\/\s|[a-z]\/[a-z]/i.test(t)) words.push(a+': '+t.slice(0,80)); }
 ok('no em dash or copy slash on the four screens', !words.length, words.join(' | '));
 const bad=[ada,mo,pete].flatMap(x=>x.outside); ok('no request to an outside host', !bad.length, bad.slice(0,3).join(' '));
 ok('no page errors', !ada.errors.filter(e=>!/Failed to load resource/.test(e)).length, ada.errors.slice(0,4).join(' | '));
 console.log('team_check: '+fails+' failed'); await b.close(); process.exit(fails?1:0);
})().catch(e=>{ console.log('FAIL  the walk stopped  ('+String(e).slice(0,300)+')'); process.exit(1); });
