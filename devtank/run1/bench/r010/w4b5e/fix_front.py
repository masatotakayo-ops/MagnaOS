import re, shutil, pathlib
def sub(f, old, new, n=1):
    t = open(f).read(); assert t.count(old) == n, (f, old, t.count(old)); open(f, "w").write(t.replace(old, new))
W = "../../r008/w5f71/master/"; I = "../../r008/w60bf/master/"
# E0044: dot names refused, ids matched whole
shutil.copy(W + "aurora_contracts/adapters/agentverse.py", "master/aurora_contracts/adapters/agentverse.py")
# E0048: one pinned RS256 front, with the area grants E0053 added
shutil.copy(I + "aurora_contracts/identity.py", "master/aurora_contracts/identity.py")
i = "master/aurora_contracts/identity.py"
sub(i, 'admin_of=_names(c.get("aurora_admin_of", [])), expires=float(until))',
       'admin_of=_names(c.get("aurora_admin_of", [])), expires=float(until),\n                              grants=_names(c.get("aurora_grants", [])))')
f = "master/aurora_contracts/front.py"
t = open(f).read()
a, b = t.index("_SHA256 = bytes"), t.index("def front_call")
t = t[:a] + t[b:]
t = t.replace("import base64, hashlib, hmac, http.client, json", "import http.client, json").replace(
    "from . import permissions as perm", "from . import permissions as perm\nfrom .identity import _SHA256, authenticate as verify_token")
open(f, "w").write(t)
sub("master/tests/test_front.py", '"exp"', '"typ": "Bearer", "exp"') if open("master/tests/test_front.py").read().count('"exp"') == 1 else None
x = open(I + "tests/mock_cloudd.py").read().replace("cloudd_routes.json", "front_routes.json")
open("master/tests/mock_cloudd.py", "w").write(x)
shutil.copy(I + "tests/cloudd_routes.json", "master/tests/front_routes.json")
shutil.copy(I + "tests/test_identity.py", "master/tests/test_identity.py")
sub("master/check.py", '"front": "front",', '"front": "front", "identity": "identity",')
ids = [l for l in open(I + "breaks.py").read().splitlines() if l.startswith(" ('identity'")]
t = open("master/breaks.py").read()
# E0047's breaks of the removed token check are covered by the identity breaks
drop = [l for l in t.splitlines() if l.startswith(" ('front'") and not any(s in l for s in ())]
src = open(f).read()
for l in drop:
    old = eval(l.strip().rstrip(","))[2]
    if old not in src:
        t = t.replace(l + "\n", "")
t = t.replace("BREAKS = [\n", "BREAKS = [\n" + "\n".join(ids) + "\n"
    + " ('identity', 'aurora_contracts/identity.py', 'grants=_names(c.get(\"aurora_grants\", [])))', 'grants=frozenset())'),\n"
    + " ('adapters/agentverse', 'aurora_contracts/adapters/agentverse.py', 'return any(p.startswith(\".\") and p not in (\".\", \"..\") for p in parts)', 'return False'),\n")
open("master/breaks.py", "w").write(t)
open("master/tests/test_adapters.py", "a").write('''
@pytest.mark.parametrize("path", [".claude/settings.json", ".bashrc", "a/.ssh/authorized_keys", "~/.claude/settings.json"])
def test_agentverse_refuses_engine_settings_and_other_dot_files(path, ledger, owner, tmp_path):
    ad, sent = av(ledger, tmp_path)
    with pytest.raises(perm.Refused):
        ad.call(owner, "write_file", "plant", {"name": "p", "path": path, "content": "x"})
    assert sent == []
''')
open("master/tests/test_identity.py", "a").write('''
def test_area_grants_come_only_from_the_token():
    assert verify(token("Member", aurora_grants=["Personnel: confidential"])).grants == {"Personnel: confidential"}
    with pytest.raises(perm.Refused):
        verify(token("Member", aurora_grants="Personnel: confidential"))
''')
