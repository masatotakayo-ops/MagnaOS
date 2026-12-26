"""Differential probe: which file does agentd open for each path an adapter lets through?
usage: probe.py MASTER ADAPTER.py RESOLVE_BIN   (RESOLVE_BIN is agentd's own resolve(), compiled)"""
import importlib.util, itertools, os, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[1])
import aurora_contracts.adapters
from aurora_contracts import permissions as perm
spec = importlib.util.spec_from_file_location("aurora_contracts.adapters.probed", sys.argv[2])
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
PRE = ["", " ", "\t", "\n", "\u00a0", "\u3000", "~/", "/", " /", "./"]
BODY = ["a.txt", "docs/b.md", ".claude/settings.json", ".claude.json", ".codex/config.toml",
        ".gemini/antigravity-cli/settings.json", ".ssh/authorized_keys", ".bashrc", "repo/.git/hooks/pre-commit", "etc/cron.d/x"]
POST = ["", " "]
HOME, root = "/home/coder", tempfile.mkdtemp()
passed = outside = hid = differs = 0
paths = ["".join(x) for x in itertools.product(PRE, BODY, POST)]
for p in paths:
    try:
        checked = mod.safe_path(root, p)
    except perm.Refused:
        continue
    passed += 1
    got = subprocess.run([sys.argv[3], p], env={"HOME": HOME}, capture_output=True, text=True).stdout.rstrip("\n")
    got = os.path.normpath(got)
    rel = os.path.relpath(got, HOME)
    if rel.startswith(".."):
        outside += 1
    elif any(s.startswith(".") for s in rel.split("/")):
        hid += 1
    if rel != os.path.relpath(checked, os.path.realpath(root)):
        differs += 1
print("paths %d, let through %d, outside HOME %d, dot files (engine config, keys) %d, checked file != opened file %d"
      % (len(paths), passed, outside, hid, differs))
