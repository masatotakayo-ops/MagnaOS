def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
edit('master/aurora_slice/web.py',[("location.replace('/')}),120000)</script>","location.replace('/')},()=>{}),120000)</script>")])
edit('master/deploy/outage_browser.js',[("&&(await board(seed)).jobs.length===n+1);","&&(await board(seed)).jobs.filter(j=>j.text.includes('after '+mode+'?')).length===1);"),
 ("const n=s.jobs.length, holds=s.decide.length;\n  ","")])
