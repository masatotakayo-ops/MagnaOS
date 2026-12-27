/* Served at /setup only. The mockup's wizard keeps its screens; this adds the fields the server needs
   and sends the answers to POST /setup. Nothing is created until the server says so. */
(function(){
 window.AURORA_SETUP=true;   /* bridge.js: nobody is signed in, so it reads nothing */
 const F={model:'',code:'',user:'',pass:'',people:[{name:'',username:'',email:'',password:'',role:'Member',desktop:''}],why:'',models:[]};
 const E=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const desks=()=>{ const Z=WIZ.state; return (Z.desks||(Z.path==='me'?['Personal','Work']:Z.tpl==='office'?['Work','Finance','Personal']:['Plant','Finance','Personal'])).filter(d=>d.trim().toLowerCase()!=='personal'); };
 const field=(k,lab,type,v)=>`<label class="wz2-f"><span class="lbl">${lab}</span><input class="fi" type="${type||'text'}" data-srv="${k}" value="${E(v)}" autocomplete="off" aria-label="${lab}"></label>`;
 const pick=(k,lab,opts,v)=>`<label class="wz2-f"><span class="lbl">${lab}</span><select class="fi" data-srv="${k}" aria-label="${lab}">${opts.map(o=>`<option value="${E(o)}"${o===v?' selected':''}>${E(o)}</option>`).join('')}</select></label>`;
 function panel(step){
  if(step==='models') return `<div class="sy-sech"><b>Model this workspace asks</b></div>${pick('model','Model on this server',F.models,F.model)}`;
  const d=desks();
  return `<div class="sy-sech"><b>Create on your server</b><span class="sy-dim">Sign-in accounts for the owner and your people</span></div>
   ${field('code','Setup code from the server','password',F.code)}${field('user','Owner user name','text',F.user)}${field('pass','Owner password, 12 characters or more','password',F.pass)}
   ${F.people.map((p,i)=>`<div class="wz2-g2" data-srvrow="${i}">${field(i+'.name','Person name','text',p.name)}${field(i+'.username','Person user name','text',p.username)}${field(i+'.email','Person email','email',p.email)}${field(i+'.password','Person password','password',p.password)}${pick(i+'.role','Role',['Member','Admin','Viewer'],p.role)}${pick(i+'.desktop','Desktop',d,p.desktop||d[0])}</div>`).join('')}
   <button type="button" class="btn o sm" data-srvadd>Add a person</button>
   <p role="alert" data-srvwhy style="color:#ff9a9a">${E(F.why)}</p>`;
 }
 function draw(){
  const s=document.querySelector('.wz2-step'); if(!s) return; const step=s.dataset.step;
  if((step!=='models'&&step!=='review')||s.querySelector('[data-srvbox]')) return;
  s.insertAdjacentHTML('beforeend',`<div data-srvbox>${panel(step)}</div>`);
 }
 const redraw=()=>{ const b=document.querySelector('[data-srvbox]'); if(b) b.remove(); draw(); };
 function keep(e){ const k=e.target.dataset&&e.target.dataset.srv; if(!k) return; const m=k.match(/^(\d+)\.(\w+)$/); if(m) F.people[+m[1]][m[2]]=e.target.value; else F[k]=e.target.value; }
 document.addEventListener('input',keep); document.addEventListener('change',keep);
 async function send(){
  const Z=WIZ.state, d=desks();
  const body={code:F.code,workspace:Z.name,desktops:d,model:F.model,airgap:Z.net==='airgap',
   owner:{name:Z.owner.name,email:Z.owner.email,username:F.user,password:F.pass},
   people:F.people.filter(p=>p.username||p.name||p.email).map(p=>({name:p.name,username:p.username,email:p.email,password:p.password,role:p.role,desktops:[p.desktop||d[0]]}))};
  F.why='Creating the workspace'; redraw();
  const r=await fetch('/setup',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(r.ok){ localStorage.removeItem('aurora.setup.v2'); location.replace('/'); return; }
  F.why=(await r.json()).error; redraw();
 }
 /* capture phase: the mockup's own Finish only changes the page, so it is stopped here */
 document.addEventListener('click',e=>{ const t=e.target.closest&&e.target.closest('[data-wz2="finish"],[data-srvadd]'); if(!t) return;
  e.preventDefault(); e.stopImmediatePropagation();
  if(t.hasAttribute('data-srvadd')){ F.people.push({name:'',username:'',email:'',password:'',role:'Member',desktop:''}); redraw(); } else send(); },true);
 async function start(){
  if(!window.WIZ){ setTimeout(start,100); return; }
  /* nobody works here yet: the mockup's sample windows must not open over the wizard */
  document.head.insertAdjacentHTML('beforeend','<style>section.win:not([data-id="setup"]){display:none!important}</style>');
  const o=await (await fetch('/setup/options')).json(); F.models=o.models; F.model=o.models[0]||'';
  const en=document.getElementById('enter'); if(en&&en.offsetParent!==null) en.click();
  setTimeout(()=>{ WIZ.reset(); WIZ.state.owner.name=''; WIZ.open();
   new MutationObserver(draw).observe(document.body,{childList:true,subtree:true}); draw(); window.__setupReady=true; },900);
 }
 start();
})();
