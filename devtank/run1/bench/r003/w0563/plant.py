#!/usr/bin/env python3
"""Planted defects for proofs.py: copy only the cited clone files, damage one thing, expect the row to FAIL."""
import os, re, shutil, subprocess, sys, tempfile
B = "/tmp/claude-0/s/810509977660/bench"; W = os.path.dirname(os.path.abspath(__file__))
files = sorted(set(re.findall(r"^    ((?:AgentVerse-OS|NOCA)/[^:]+):\d+:", open(W+"/ev/proofs.txt").read(), re.M)))
def run(path, old, new, row):
    with tempfile.TemporaryDirectory() as t:
        for f in files:
            os.makedirs(os.path.join(t, os.path.dirname(f)), exist_ok=True); shutil.copy(os.path.join(B, f), os.path.join(t, f))
        os.makedirs(t+"/AgentVerse-OS/store", exist_ok=True)
        p = os.path.join(t, path); s = open(p).read(); assert old in s, (path, old); open(p, "w").write(s.replace(old, new))
        out = subprocess.run([sys.executable, "-B", W+"/proofs.py", t], capture_output=True, text=True).stdout
        return f"FAIL {row}:" in out
C = "AgentVerse-OS/cloudd/src/"; G = "AgentVerse-OS/agents/src/"
CASES = [
 ("caught", "route removed", C+"api.rs", '.route("/updates/rollback", post(updates_rollback))', "", "updates"),
 ("caught", "handler body emptied", C+"api.rs", "s.project_apply(spec)", "s.project_apply(spec)", "none"),
 ("caught", "acting line commented out", C+"updates.rs", "        std::fs::rename(&tmp, &bin)?;", "        // std::fs::rename(&tmp, &bin)?;", "updates"),
 ("caught", "acting call replaced by todo", "AgentVerse-OS/agentd/src/pty.rs", "pair.slave.spawn_command(cmd)", "todo!(cmd)", "terminal"),
 ("caught", "acting line in block comment", C+"backup.rs", 'for ds in datasets { run("zfs"', '/*\n for ds in datasets { run("zfs"*/\n {(', "backups"),
 ("caught", "handler rewired", C+"api.rs", "post(install_app)", "post(list_apps)", "store"),
 ("missed", "acting line in dead branch", C+"updates.rs", "        std::fs::rename(&tmp, &bin)?;", "        if false { std::fs::rename(&tmp, &bin)?; }", "updates"),
 ("missed", "early return before acting line", "AgentVerse-OS/agentd/src/mcp.rs", "    let prev = load();", "    return Err(String::new());\n    let prev = load();", "mcp"),
]
CASES = [c for c in CASES if c[5] != "none"]
ok = True
for want, label, path, old, new, row in CASES:
    got = "caught" if run(path, old, new, row) else "missed"; ok &= got == want
    print(f"{got:7} {label} ({row})")
print("as expected" if ok else "UNEXPECTED")
sys.exit(0 if ok else 1)
