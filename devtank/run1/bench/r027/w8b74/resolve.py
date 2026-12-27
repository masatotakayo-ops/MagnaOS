import re, sys
def sub(path, start, new, count=1):
    """Replace the conflict block(s) beginning at marker text `start` with `new`."""
    s = open(path).read()
    i = s.index(start)
    depth, j = 0, i
    for m in re.finditer(r'^(<{7}|>{7}).*\n', s[i:], re.M):
        depth += 1 if m.group(1)[0] == '<' else -1
        if depth == 0:
            j = i + m.end(); break
    open(path, 'w').write(s[:i] + new + s[j:])
def block(path, n=0):
    s = open(path).read()
    return s
S = 'deploy/staging/slice_service.py'
sub(S, '<<<<<<< ours\n<<<<<<< ours\nfrom', 'from aurora_slice import (admin, answer, board, brand, core, desktops, first_run, meeting, mocks, model, places,\n                          server, settings_api, team, verify, web, workspace)\nimport keycloak, keycloak_admin, keycloak_setup\n')
sub(S, '<<<<<<< ours\n            return setup', '            # one door: the wizard names the person, then the role change law judges the token\n            return office.door(setup.person(identity.authenticate(tok, keys, keycloak.ISSUER, keycloak.AUDIENCE, time.time())), tok)\n')
sub(S, '<<<<<<< ours\n                html =', '                html = places.page(admin.page(settings_api.page(html)))   # after every other rewrite of the page\n')
s = open(S).read()
# GET: team and meetings, then inbox, calendar, files
s = s.replace('<<<<<<< ours\n            if u.path in ("/team"', '            if u.path in ("/team"').replace('                    return self._json(503, {"error": str(e)})\n=======\n            if u.path in ("/inbox"', '                    return self._json(503, {"error": str(e)})\n            if u.path in ("/inbox"')
s = s.replace('                        top.anchor(who[1], boards.get(who[1])[0].ledger)\n>>>>>>> r026/w7206\n', '                        top.anchor(who[1], boards.get(who[1])[0].ledger)\n')
s = s.replace('<<<<<<< ours\n                elif self.path.startswith("/team/")', '                elif self.path.startswith("/team/")').replace('p, desktop, self.path, a)\n=======\n                elif self.path in places.PATHS:', 'p, desktop, self.path, a)\n                elif self.path in places.PATHS:').replace('p, desktop, DATA, a)\n>>>>>>> r026/w7206\n', 'p, desktop, DATA, a)\n')
open(S, 'w').write(s)

W = 'aurora_slice/web.py'
s = open(W).read()
s = re.sub(r'<<<<<<< ours\n.*?=======\n(.*?)>>>>>>> [^\n]*\n', r'\1', s, flags=re.S); open(W, 'w').write(s)

B = 'aurora_slice/bridge.js'
s = open(B).read()
parts = re.findall(r'<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n', s, flags=re.S)
a, b = parts[0]
def rep(t, old, new):
    assert t.count(old) == 1, old
    return t.replace(old, new)
# one rule per screen: no answer from the server, the labelled notice (E0138); else E0135's rights and marking
a = rep(a, 'function workBody(){ const L=', "function workBody(){ if(!LIVE) return away('work','Work');\n   const L=")
a = rep(a, '<div class="kb">${head()}', '<div class="kb">')
a = rep(a, 'function decideBody(){ const D=', "function decideBody(){ if(!LIVE) return away('decide','Decide');\n   const D=")
a = rep(a, 'height:100%;box-sizing:border-box">${head()}', 'height:100%;box-sizing:border-box">')
a = rep(a, 'if(!B) return `<div data-live="ledger">${head()}</div>`;', "if(!B) return away('ledger','Ledger');")
a = rep(a, 'style="padding:4px 2px">${head()}', 'style="padding:4px 2px">')
a2, b2 = parts[1]
it = iter([a, b2])
s = re.sub(r'<<<<<<< ours\n.*?=======\n.*?>>>>>>> [^\n]*\n', lambda m: next(it), s, flags=re.S)
assert 'head()' not in s
open(B, 'w').write(s)

I = 'deploy/INVENTORY.md'
s = open(I).read()
def inv(m):
    ours, theirs = m.group(1).splitlines(True), m.group(2).splitlines(True)
    cal = [l for l in theirs if l.startswith('| au/calendar ')]
    return ''.join([l for l in ours if not l.startswith('| au/calendar ')] + cal)
s = re.sub(r'<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n', inv, s, flags=re.S); open(I, 'w').write(s)
