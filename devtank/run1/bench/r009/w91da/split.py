p='aurora_contracts/permissions.py'; t=open(p).read()
old='sources = [data_class] if isinstance(data_class, str) else list(data_class)'
assert old in t
open(p,'w').write(t.replace(old,'sources = list(data_class) if isinstance(data_class, (tuple, list, set, frozenset)) else [data_class]'))
p='tests/test_permissions.py'; t=open(p).read()
i=t.index('# ---- the same rules at the adapter'); j=t.index('# ---- settings: who may change what')
head=t[:t.index('# ---- every role, people and agents')]
new=t[t.index('# ---- every role, people and agents'):i]
adapt=t[i:j]; sett=t[j:]
new=new.replace('import json, threading, http.client\nfrom http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\nfrom aurora_contracts import adapters as A\nfrom aurora_contracts.settings import Settings\n\n','')
open(p,'w').write(head+new.rstrip()+"\n")
common='''
import threading, http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

P = perm.Principal
PLANT = frozenset({"plant"})
PER, SOON = "Personnel: confidential", 4e9

def who(role, kind="person", **k):
    k.setdefault("desktops", PLANT)
    if role == "Guest":
        k.setdefault("expires", SOON)
    return P("u", role, kind=kind, owner="mo" if kind == "agent" else "", **k)

'''
open('tests/test_adapters.py','a').write("\n"+common+adapt.rstrip()+"\n")
helpers='''
P = perm.Principal
PLANT = frozenset({"plant"})

def who(role, kind="person", **k):
    k.setdefault("desktops", PLANT)
    if role == "Guest":
        k.setdefault("expires", 4e9)
    return P("u", role, kind=kind, owner="mo" if kind == "agent" else "", **k)

def ok(f, *a, **k):
    try:
        f(*a, **k)
        return True
    except perm.Refused:
        return False

'''
open('tests/test_settings.py','a').write("\n\n"+sett.split("\n",1)[0]+"\n"+helpers+sett.split("\n",1)[1])
p='breaks.py'; t=open(p).read()
for o,n in [('if p.role != "Owner" and desktop not in p.desktops and desktop not in p.admin_of:','if p.role != "Owner" and desktop not in p.desktops and not delegated(p, desktop):'),
            ("'now >= p.expires', 'now > p.expires'","'>= p.expires:', '> p.expires:'"),
            ('if rank(data_class) > rank(p.clearance):','if not all(cleared(p, s) for s in sources):')]:
    assert o in t,o
    t=t.replace(o,n)
open(p,'w').write(t)
