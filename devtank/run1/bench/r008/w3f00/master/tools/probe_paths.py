"""Ask an adapter and agentd's own resolve() about many paths and names. usage: probe_paths.py MASTER RESOLVE_BIN
An escape is a path the adapter accepts that agentd would open outside the project (HOME = project)."""
import itertools, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
from aurora_contracts import permissions as perm
from aurora_contracts.adapters import agentverse as av
tmp = tempfile.mkdtemp(); root = os.path.join(tmp, "proj"); os.makedirs(root + "/d")
os.symlink(tmp + "/nowhere", root + "/dangling"); os.symlink(tmp, root + "/up"); os.symlink("..", root + "/d/rel")
ATOMS = ["", "a", "d", "rel", "dangling", "up", "..", ".", "~", " ", "\t", "\n", "\u00a0", "\u0085", "\u2028", "\x1c", "/", "etc", "~u", "%2e%2e"]
paths = sorted({"".join(t) for n in (1, 2, 3) for t in itertools.product(ATOMS, repeat=n)})
accepted = []
for p in paths:
    try:
        av.safe_path(root, p); accepted.append(p)
    except perm.Refused:
        pass
escapes = []
base = os.path.realpath(root)
for p in accepted:
    r = subprocess.run([os.path.abspath(sys.argv[2]), p], capture_output=True, text=True, env={"HOME": root})
    out = r.stdout[:-1]
    if out.startswith("BadRequest"):
        continue
    full = os.path.realpath(out)
    if full != base and not full.startswith(base + os.sep):
        escapes.append(p)
names = [n for n in ("p\n", "p ", "p/q", "p\x00", "..", "P", "p%2f") if av.NAME.match(n) and _ok] if False else []
a = av.AgentVerse(None, None, None, lambda n: root)
bad_names = []
for n in ("p\n", "p ", "p/q", "p\x00", "..", "P"):
    try:
        a.validate(a.by_name["delete_project"], {"name": n}); bad_names.append(n)
    except perm.Refused:
        pass
print("paths tried %d, accepted %d, escapes %d %r" % (len(paths), len(accepted), len(escapes), escapes[:4]))
print("malformed project names accepted: %d %r" % (len(bad_names), bad_names))
