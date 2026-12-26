#!/usr/bin/env python3 -I
"""AURORA <-> AgentVerse boundary contract, checked against the AgentVerse source. Usage: python3 -I boundary.py [clone]"""
import re,sys,json,pathlib,collections
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/810509977660/bench/AgentVerse-OS')
src=lambda p:(ROOT/p).read_text()
def line(p,needle):
    for i,l in enumerate(src(p).splitlines(),1):
        if needle in l: return f"{p}:{i}"
    raise AssertionError(f"not found in {p}: {needle}")
def routes(p,a=None,b=None):
    t=src(p)
    if a: t=t[t.index(a):]
    if b: t=t[:t.index(b)]
    out=[]
    for l in t.splitlines():
        m=re.search(r'\.route\("([^"]+)",\s*(.*)',l)
        if not m: continue
        for meth in re.findall(r'(?<![A-Za-z_])(get|post|put|delete|patch|any)\(',m.group(2)):
            out.append((meth.upper(),m.group(1)))
    return out
core=[(m,'/api'+p) for m,p in routes('cloudd/src/api.rs','pub fn router(','async fn desktop(') if not p.startswith('/api')]
agents=[(m,p) for m,p in routes('agents/src/main.rs') if p.startswith('/agents/api')]
internal=routes('cloudd/src/api.rs','pub fn internal_router(','pub const INTERNAL_KEY_HEADER')
doc=src('cloudd/src/api.rs'); doc=doc[doc.index('paths('):doc.index('components(')]
documented=[x.strip() for x in doc[6:].rstrip(' \n),').split(',') if x.strip()]

# THE CONTRACT: first match wins, default deny. rank: viewer < member < admin < owner; guest gets nothing here.
RANK={'guest':0,'viewer':1,'member':2,'admin':3,'owner':4}
RULES=[ # (methods, path regex, minimum role)
 ('*',     r'/api/internal/.*',                                   None),
 ('POST',  r'/api/hosts/register',                                'guest'),   # credential is the install code
 ('GET',   r'/api/hosts/install/.*',                              'guest'),
 ('POST',  r'/agents/api/hooks/[^/]+',                            'guest'),   # credential is the webhook token
 ('*',     r'/api/(accounts|gate|hosts|updates|backups|setup|system)(/.*)?', 'admin'),
 ('*',     r'/api/apps/[^/]+/settings(/.*)?',                     'admin'),
 ('*',     r'/api/projects/[^/]+/(ptys|browser|fs|git)(/.*)?',    'member'),
 ('GET',   r'/api/.*',                                            'viewer'),
 ('*',     r'/api/projects/[^/]+/sessions(/.*)?',                 'member'),
 ('*',     r'/api/.*',                                            'admin'),
 ('GET',   r'/agents/api/.*',                                     'viewer'),
 ('*',     r'/agents/api/(settings|notify|voice|prices)(/.*)?',   'admin'),
 ('*',     r'/agents/api/.*',                                     'member'),
]
def need(method,path):
    if path.startswith('/agents/api/core/'):          # relay to cloudd (agents/src/proxy.rs): judge the inner path
        path='/api/'+path[len('/agents/api/core/'):]
    if any(s in ('.','..') for s in path.split('/')) or '%' in path: return None
    if method=='GET' and re.fullmatch(r'/api/projects/[^/]+/(ptys/[^/]+/ws|sessions/[^/]+/ws|browser/ws)',path): return 'member'  # GET upgrade that writes
    for m,rx,role in RULES:
        if (m=='*' or m==method) and re.fullmatch(rx,path): return role
    return None
def allow(role,method,path):
    n=need(method,path); return n is not None and RANK[role]>=RANK[n]

if __name__=='__main__':
    facts={'no_authorization':line('cloudd/src/api.rs','API has no authorization'),
      'core_upstream_env':line('cloudd/src/config.rs','env_or("CLOUDD_EDGE_CLOUDD_UPSTREAM"'),
      'agents_upstream_env':line('cloudd/src/config.rs','env_or("CLOUDD_EDGE_AGENTS_UPSTREAM"'),
      'pinned_used_as_given':line('cloudd/src/config.rs','if self.edge_upstreams_pinned {'),
      'edge_config_owned_by_cloudd':line('cloudd/src/service.rs','self.edge.load(&cfg)'),
      'relay_route':line('agents/src/main.rs','/agents/api/core/{*path}'),
      'apps_bypass_cloudd':line('cloudd/src/caddy.rs','app.manifest.endpoint.service'),
      'license':line('README.md','Apache-2.0. The apps'),
      'openapi':line('cloudd/src/api.rs','"/openapi.json"')}
    fill=lambda p:re.sub(r'\{[^}]+\}','x1',p)
    allr=core+agents
    unclassified=[r for r in allr if r[1]!='/agents/api/core/{*path}' and need(r[0],fill(r[1])) is None]
    assert not unclassified, unclassified
    assert not allow('owner','GET','/api/internal/secrets/a/b') and not allow('owner','GET','/agents/api/core/internal/secrets/a/b')
    assert not allow('owner','GET','/api/../x') and not allow('guest','GET','/api/projects')
    for r in core:                                     # relay gives no privilege: same answer by either door
        p=fill(r[1])
        for role in RANK: assert allow(role,r[0],p)==allow(role,r[0],'/agents/api/core/'+p[5:])
    assert not allow('member','PUT','/agents/api/core/backups') and allow('admin','PUT','/api/backups')
    assert not allow('viewer','GET','/api/projects/a/ptys/1/ws')
    hostnet=sorted({p.parent.name for p in (ROOT/'store').rglob('compose.y*ml') if re.search(r'network_mode:\s*[\'"]?host',p.read_text(errors='ignore'))})
    res={'core_operations':len(core),'core_paths':len({p for _,p in core}),'openapi_listed_operations':len(documented),
         'agents_operations':len(agents),'internal_operations':len(internal),
         'min_role_counts':dict(collections.Counter(need(m,fill(p)) for m,p in allr if 'core/{' not in p)),
         'store_apps_on_host_network':len(hostnet),'facts':facts,
         'rust_lines':{d:sum(len(f.read_text().splitlines()) for f in (ROOT/d/'src').rglob('*.rs')) for d in ('cloudd','agents','agentd')}}
    print(json.dumps(res,indent=1)); print('CONTRACT OK: all routes classified, deny by default, relay equivalent')
