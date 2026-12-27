import json,re
todo=json.load(open('todo.json')); D={}
for f in ['ar/a.txt','ar/b.txt']:
    for l in open(f):
        i,ar=l.rstrip('\n').split('|',1); D[todo[int(i)][1]]=ar
P=[]
for f in ['ar/t.txt','ar/p.txt','ar/c.txt']:
    try: lines=open(f).read().splitlines()
    except FileNotFoundError: continue
    for l in lines:
        if not l: continue
        k,rest=l.split('|',1)
        if k=='R':
            rx,ar=rest.rsplit('|',1) if rest.count('|')==1 else (rest[:rest.rindex('$|')+1], rest[rest.rindex('$|')+2:])
            P.append([rx,ar])
        else:
            en,ar=rest.split('|',1); D.setdefault(en,ar)
js="""/* Arabic for the windows arabic.js does not cover (Store, Engines, MCP, Terminal, Code, Devices, Network, Updates,
   Backups, Channels, Compliance, Org chart, Integrations, Passwords, Widgets, Scapes, home, wizard, toasts).
   Data only: the one translator is arabic.js. Not AURORA's words, so marked translate="no" and left in English:
   store descriptions and names that a publisher wrote (Runtipi, Coolify, Umbrel), and source code lines. */
window.AURORA_AR_MORE={d:%s,
p:%s};
window.AURORA_AR_KEEP=function(root){
 const all=s=>[...(root.matches&&root.matches(s)?[root]:[]),...root.querySelectorAll(s)];
 const keep=e=>{ e.setAttribute('translate','no'); e.setAttribute('dir','ltr'); };
 const card=c=>{ if(c.querySelector('.sx-src:is(.r,.c,.u)')) c.querySelectorAll('.sx-d,.sx-cn b,.sx-ico').forEach(keep); };
 all('.sx-card').forEach(card); if(root.closest&&root.closest('.sx-card')) card(root.closest('.sx-card'));
 all('.wt-code').forEach(keep);
};
"""%(json.dumps(D,ensure_ascii=False,separators=(',',':')),json.dumps(P,ensure_ascii=False,separators=(',',':')))
open('tree/aurora_slice/arabic_windows.js','w').write(js)
print(len(D),len(P))
open('tree/aurora_slice/arabic_windows.js','a').write("""/* Phone width: the three two-column layouts (Admin center pages, the wizard, window headers) stack or fold to
   icons, so the content gets the width. Both languages. */
document.head.insertAdjacentHTML('beforeend','<style data-ar-phone>@media (max-width:480px){'+
 '.win .adc-b{grid-template-columns:44px minmax(0,1fr)}.win .adc-nav{padding-inline:4px}.win .adc-ng{display:none}.win .adc-ni{justify-content:center;padding-inline:0;gap:0;font-size:0}.win .adc-ni>:not(svg){display:none}'+
 '.win .adc-hd{flex-wrap:wrap}.win .adc-web{display:none}'+
 '.win .wz2{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}.win .wz2-rail{flex-direction:row;flex-wrap:wrap;padding:6px;border:0;overflow:visible}.win .wz2-rail>:not(.wz2-ri){display:none}.win .wz2-ri{width:auto;padding:2px}.win .wz2-ri>:not(.wz2-rn){display:none}'+
 '}</style>');
""")
