#!/usr/bin/env python3
"""Plant one change in copies of the cited clone files; the verdict must move the stated way."""
import os, shutil, subprocess, tempfile, contract as C
FILES = sorted({p for s in C.ROWS.values() for _, p, _ in s["links"]} |
               {"NOCA/internal/vmdashboard/types.go", "freefall/clients/core/src/transport.rs"})
SRC = C.B
def run(path, old, new, row):
    with tempfile.TemporaryDirectory() as t:
        for f in FILES:
            os.makedirs(os.path.join(t, os.path.dirname(f)), exist_ok=True); shutil.copy(os.path.join(SRC, f), os.path.join(t, f))
        p = os.path.join(t, path); s = open(p).read(); assert old in s, (path, old); open(p, "w").write(s.replace(old, new))
        C.B = t; v = C.judge(C.ROWS[row])[0]; C.B = SRC; return v
A = "AgentVerse-OS/"
CASES = [("vscode", "unproven", A+"templates/incus/main.tf", 'module "code-server"', 'module "none"'),
 ("vscode", "unproven", A+"bootstrap/install.sh", "coder_cli templates push", "true"),
 ("vscode", "unproven", A+"cloudd/src/service.rs", "/apps/{}/", "/x/{}/"),
 ("vscode", "unproven", A+"desktop/src/lib/Agents.svelte", "else wm.open(`ws:", "else void (`ws:"),
 ("wall", "covered", "NOCA/internal/vmdashboard/types.go", "Status      string", "TaskID      string `json:\"t\"`\n\tStatus      string"),
 ("deskagent", "covered", "freefall/clients/core/src/transport.rs", "the brain must be on this machine (loopback)", "ok")]
ok = 0
for row, want, p, old, new in CASES:
    got = run(p, old, new, row); ok += got == want; print(f"{'OK ' if got == want else 'BAD'} {row}: {os.path.basename(p)} changed -> {got}")
try: C.judge({"links": [("guess", A+"LICENSE", "x")], "gap": None}); print("BAD unknown kind accepted")
except ValueError: ok += 1; print("OK  unknown link kind refused")
print(f"{ok}/{len(CASES)+1}"); raise SystemExit(ok != len(CASES)+1)
