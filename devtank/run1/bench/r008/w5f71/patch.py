import sys
p = "master/aurora_contracts/adapters/agentverse.py"
s = open("old/e0042.py").read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)
sub('''def safe_path(root, rel):
    """''', '''def hidden(parts):
    # agentd resolves a relative path against the engine's HOME (fs.rs:31), so ".claude/settings.json" is the
    # same file as "~/.claude/settings.json". Engine permissions, hooks, keys, and shell start files are all dot
    # names. Refusing every dot name also refuses .gitignore: deny by default.
    return any(p.startswith(".") and p not in (".", "..") for p in parts)

def safe_path(root, rel):
    """''')
sub('''or "\\0" in rel or ".." in rel.split("/")):''', '''or "\\0" in rel or ".." in rel.split("/") or hidden(rel.split("/"))):''')
sub('''        raise perm.Refused("path leaves the project through a link")
    return full''', '''        raise perm.Refused("path leaves the project through a link")
    if hidden(os.path.relpath(full, base).split(os.sep)):
        raise perm.Refused("path reaches a hidden file through a link")
    return full''')
sub('self.project_root = project_root   # name -> directory of that project\'s files',
    'self.project_root = project_root   # name -> AURORA\'s view of that project\'s agentd HOME, nothing narrower')
sub('not NAME.match(str(args[k]))', 'not NAME.fullmatch(str(args[k]))')   # "$" lets "p\\n" through
open(p, "w").write(s)

m = "master/tests/mock_cloudd.py"
s = open(m).read()
sub('self.rfile.read(length)', 'self.server.bodies.append(self.rfile.read(length))')
sub('server.seen = []', 'server.seen, server.bodies = [], []')
sub('data = json.dumps(req["body"]).encode() if req["body"] is not None else None',
    'b = req["body"]\n        data = b if b is None or isinstance(b, bytes) else json.dumps(b).encode()')
open(m, "w").write(s)
