def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
edit('master/aurora_slice/bridge.js',[("renderDock(); renderWidgets(); renderSimple();\n","renderDock(); renderWidgets(); renderSimple();\n  const bar=document.getElementById('aulive'); if(bar) bar.style.display=LIVE?'':'none';   // its \"All quiet\" is read from the emptied lists\n")])
edit('master/deploy/outage_browser.js',[("open orders:/);","open orders:|All quiet/);"),
 ("  'no read timeout':","  'status line left on':{rule:'claims nothing waits',red:['kill','pause','503'],swap:t=>t.replace(\"bar.style.display=LIVE?'':'none';\",'')},\n  'no read timeout':")])
