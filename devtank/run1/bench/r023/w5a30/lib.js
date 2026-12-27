// Opening a mockup screen by id. ids: app/<key>, au/<section>, admin/<page>, setup/<n>, settings/<sec>, store/<view>, panel/<name>
const {chromium}=require('/opt/node22/lib/node_modules/playwright');
const HOOK="\nwindow.__inv={apps:()=>Object.keys(APPS),open:k=>open(k),shut:()=>Object.keys(st.wins).forEach(k=>{st.wins[k].remove();delete st.wins[k];})};";
const hook=html=>{const i=html.lastIndexOf('\n}\n\n</script>'); if(i<0) throw new Error('closing block not found'); return html.slice(0,i)+HOOK+html.slice(i);};
const PANELS={'panel/login-gate':'#gate','panel/top-bar':'#bar','panel/home-hello':'#hello','panel/simple-mode':'#simple','panel/desktop-widgets':'#widgets','panel/dock':'#dock','panel/chat-bar':'#cbar','panel/command-bar':'#cmd','panel/toasts':'#toasts','panel/notifications':'.nfw','panel/time-of-day':'.tdw'};
// apps that are only a shell or a second name for another screen
const ALIAS={aurora:'au/*',store:'store/*',settings:'settings/*',admincenter:'admin/*',setup:'setup/*',identity:'admin/*',orgchart:'admin/orgchart',admin:'admin/*',compliance:'admin/compliance'};
async function text(p,id){
 const [kind,k]=id.split('/');
 return p.evaluate(async([kind,k,sel])=>{ const wait=()=>new Promise(r=>setTimeout(r,220));
  const read=e=>e?(e.innerText||e.textContent||'').replace(/[ \t]+/g,' '):null;
  if(kind==='panel') return read(document.querySelector(sel));
  __inv.shut();
  const app={au:'work',admin:'admincenter',setup:'setup',settings:'settings',store:'store'}[kind]||k;
  __inv.open(app); await wait();
  const front=()=>document.querySelector('.win.front');
  const q={au:`[data-au="${k}"]`,admin:`[data-ad="go"][data-v="${k}"]`,setup:`[data-wz2="goto"][data-v="${k}"]`,settings:`[data-st="sec"][data-v="${k}"]`,store:`[data-sxview="${k}"]`}[kind];
  if(q){ const b=front()&&front().querySelector(q); if(!b) return null; b.click(); await wait(); }
  return read(front()); },[kind,k,PANELS[id]]);
}
async function screens(p){
 const out=[]; const apps=await p.evaluate(()=>__inv.apps());
 const sub=async(app,sel,attr)=>p.evaluate(async([app,sel,attr])=>{__inv.shut(); __inv.open(app); await new Promise(r=>setTimeout(r,500)); const w=document.querySelector('.win.front'); return w?[...new Set([...w.querySelectorAll(sel)].map(e=>e.getAttribute(attr)))]:[];},[app,sel,attr]);
 for(const s of await sub('work','[data-au]','data-au')) out.push('au/'+s);
 for(const s of await sub('admincenter','[data-ad="go"]','data-v')) if(!/^(arun|kenji|priya|hana|chen|nora|ravi|tomas|sofia|lena|grace|marcus|aisha|felix|lucia|omar|r\d+|d\d+|daniel|Hermes 1)$/.test(s)) out.push('admin/'+s);
 for(const s of await sub('setup','[data-wz2="goto"]','data-v')) out.push('setup/'+s);
 for(const s of await sub('settings','[data-st="sec"]','data-v')) out.push('settings/'+s);
 for(const s of await sub('store','[data-sxview]','data-sxview')) out.push('store/'+s);
 const inShell=['decide','ask','work','wall','flows','evolve','agents','projects','files','people','groups','artifacts','inbox','meetings','calendar'];
 for(const a of apps) if(!inShell.includes(a)&&!ALIAS[a]) out.push('app/'+a);
 for(const k of Object.keys(PANELS)) out.push(k);
 await p.evaluate(()=>__inv.shut());
 return out;
}
module.exports={chromium,hook,screens,text,PANELS,ALIAS};
