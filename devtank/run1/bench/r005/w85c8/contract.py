#!/usr/bin/env python3
"""Covered law for a contested row: covered only if every link kind resolves to a code line AND no gap holds.
Link kinds are a closed set (declare, deliver, list, act); an unknown kind is refused.  A gap is a test on
the source that is true while the piece is missing; a partial row names it and the AURORA service that closes it.
usage: contract.py [BENCH_ROOT]"""
import re, sys, os
B = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/810509977660/bench"
KINDS = ("declare", "deliver", "list", "act")
def read(p):
    try: return open(os.path.join(B, p), errors="replace").read()
    except OSError: return ""
def line(p, rx):
    for n, l in enumerate(read(p).split("\n"), 1):
        if re.search(rx, l) and not l.lstrip().startswith(("//", "#", "/*", "*", "<!--")): return n
def block(p, rx):
    m = re.search(rx, read(p), re.S); return m.group(1) if m else None
def no_field():          # wall: the record the dashboard returns has no worker, task, or state-of-work field
    b = block("NOCA/internal/vmdashboard/types.go", r"type VMView struct \{(.*?)\n\}")
    return b is not None and not re.search(r"(?i)worker|agent|task|held", b)
def loopback_only():     # deskagent: the shipped Windows/Linux client refuses a brain on another machine
    return "the brain must be on this machine (loopback)" in read("freefall/clients/core/src/transport.rs")
C = "AgentVerse-OS/"
ROWS = {
 "vscode": {"links": [("declare", C+"templates/incus/main.tf", r'^module "code-server"'),
                      ("deliver", C+"bootstrap/install.sh", r"coder_cli templates push cloudos-incus"),
                      ("list", C+"cloudd/src/service.rs", r"/apps/\{\}/\", ws\.owner_name"),
                      ("act", C+"desktop/src/lib/Agents.svelte", r"wm\.open\(`ws:.*a\.url")], "gap": None},
 "wall": {"links": [("list", "NOCA/internal/vmdashboard/server.go", r"func \(s \*Server\) handleVMs")],
          "gap": (no_field, "AURORA Workforce service")},
 "deskagent": {"links": [("declare", "freefall/src/freefall/mcp/__init__.py", r"async def freefall_act"),
                         ("declare", "skyfall/swift/Sources/SkyfallSession/AgentLink.swift", r"enum Tool")],
               "gap": (loopback_only, "AURORA Device Bridge")},
}
def judge(spec):
    out = []
    for kind, p, rx in spec["links"]:
        if kind not in KINDS: raise ValueError("unknown link kind " + kind)
        n = line(p, rx)
        out.append((kind, p, n))
    if any(n is None for *_, n in out): return "unproven", out
    return ("partial" if spec["gap"] and spec["gap"][0]() else "covered"), out
if __name__ == "__main__":
    for k, s in ROWS.items():
        st, ch = judge(s)
        svc = " missing piece built by " + s["gap"][1] if st == "partial" else ""
        print(f"{k}: {st}{svc}")
        for kind, p, n in ch: print(f"  {kind:8}{p}:{n}")
