#!/usr/bin/env python3
"""python3 -B build.py : base_E0022.md (round 4 master) + contested rows, settings split, re-check fixes -> MASTER.md."""
import os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import contract as K
s = open("base_E0022.md").read()
def cells(l): return [c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
def row(text, i):
    r = [l for l in text.split("\n") if l.startswith(f"| {i} |") and len(cells(l)) == 6]; assert len(r) == 1, (i, len(r)); return r[0]
def tags(l): return "".join(" " + t for t in re.findall(r"\[lic: [^\]]+\]", l))
def put(i, c):
    global s; old = row(s, i); s = s.replace(old, "| " + " | ".join(c) + " |" , 1)
def at(p, rx):   # any line, comments too
    n = next((n for n, l in enumerate(K.read(p).split("\n"), 1) if re.search(rx, l)), None); assert n, (p, rx); return f"{p}:{n}"
# 1. vscode: one rule, all four links resolve
st, chain = K.judge(K.ROWS["vscode"]); assert st == "covered"
c = cells(row(s, "vscode")); c[1] = st
c[3] = "Workspace app slug code-server: template module, template push, app URL from cloudd, Desktop opens it"
c[4] = "; ".join([f"{p}:{n}" for _, p, n in chain] + [at("AgentVerse-OS/templates/incus/main.tf", r"Without internet"), "ev/contract.txt", "ev/open_ide.txt"])
c[5] = ("Open action run here: AgentVerse's own ide() and hasIde(), recorder window manager (ev/open_ide.txt). Editor itself not run here: needs KVM and Incus. "
  "Same rule as projects (Incus is not in a clone either). Limit: the module and extensions are fetched from the internet with a floating version, so an air-gapped install has no editor until the airgap service mirrors them (see airgap), or the store code-server app is used.")
put("vscode", c)
c = cells(row(s, "airgap")); c[4] += "; " + at("AgentVerse-OS/templates/incus/main.tf", r'registry\.coder\.com/coder/code-server')
c[5] += " The code-server module (version ~> 1.0) and Open VSX extensions need the internet: mirror and pin them."; put("airgap", c)
# 2. wall
c = cells(row(s, "wall")); assert K.judge(K.ROWS["wall"])[0] == "partial"
c[2] = "NOCA VM dashboard + AURORA Workforce service"; c[4] += "; " + at("NOCA/internal/vmdashboard/types.go", r"type VMView struct") + "; ev/desk.txt; ev/contract.txt"
c[5] = "Lists target VMs only: VMView has six VM fields, none for worker, agent, task, or held state, which the mockup wall shows and counts. Missing: the AURORA Workforce service joins VM, sandbox, and task records. Not run here: needs running target VMs (KVM)."
put("wall", c)
# 3. deskagent: E0019 tool lists + E0023 relay + E0024 bridge as one row
c = cells(row(s, "deskagent")); assert K.judge(K.ROWS["deskagent"])[0] == "partial"
c[2] = "Freefall + Skyfall + AURORA Device Bridge"
c[3] = "On the person's machine: MCP client of both (closed tool list, one step per gate decision), then TLS and sign-in to the server"
c[4] = "; ".join(["ev/desk_probe.txt", "ev/desk.txt", "ev/contract.txt", at("freefall/src/freefall/mcp/__init__.py", r"async def freefall_observe"),
  at("freefall/src/freefall/mcp/__init__.py", r"async def freefall_set_mode"), at("freefall/clients/core/src/transport.rs", r"the brain must be on this machine"),
  at("skyfall/swift/Sources/SkyfallSession/AgentLink.swift", r"enum Tool"), at("skyfall/swift/Sources/SkyfallSession/AgentRelay.swift", r'case "tools/list"'),
  at("skyfall/swift/Sources/SkyfallApp/main.swift", r'"--mcp"')])
c[5] = ("Freefall MCP, 9 tools listed by its real server here: observe, run_task, task_status, tasks, act, point, decide, stop, set_mode (names prefixed freefall_). "
  "Skyfall MCP, 9 tools read from source, not run here (needs macOS on Apple silicon): look, click, type, press, scroll, drag, open, screenshot, stop. "
  "Missing: the server-connected mode the mockup shows; Windows and Linux clients refuse a brain on another machine. The AURORA Device Bridge built from outside relays and gates both. "
  "Limits: any same-user process can skip the relay; Skyfall approvals stay clicks on the Mac.")
put("deskagent", c)
# 4. eight-row re-check fixes (E0024)
c = cells(row(s, "workers")); c[4] += "; " + at("NOCA/internal/vmdashboard/server.go", r'"/ws/vm')
c[5] += " Watch is the noVNC proxy /ws/vm to the target VM (not run here); the screen is in that VM, not inside the OpenShell sandbox, which holds the agent (" + at("NOCA/README.md", r"provides the sandbox the agent runs in") + ")."; put("workers", c)
c = cells(row(s, "personal")); c[3] = c[3].split(" Checked:")[0]; c[4] = re.sub(r"; buzz/crates/buzz-relay/src/router\.rs:\d+", "", c[4]); put("personal", c)
# 5. settings and Admin center split (E0021), licence tags kept
w = open("../../r004/wf96e/CHANGES.txt").read()
for i in ("settings", "admincenter"):
    old = row(s, i); c = cells(row(w, i)); c[5] += tags(old); put(i, c)
# 6. header, counts, notes
s = s.replace("10 covered, 30 partial, 15 missing", "11 covered, 29 partial, 15 missing", 1)
s = s.replace("Downgraded from the round 3 merge: wall, vscode, deskagent (E0013, E0014).",
  "Round 5: vscode is covered again (four-link chain, ev/contract.txt); wall and deskagent stay partial.")
s += ("\n## Round 5 changes\n\nThis section overrides older text.\n\n"
  "Covered law: a contested row is covered only if declare, deliver, list, and act links each resolve to a code line and no gap test holds (contract.py; test_contract.py 7 of 7). "
  "It proves presence of lines, not that they run.\n\n"
  "Planted defects on the round 3 route proof (bench/r003/w0563/plant.py): 7 planted, 5 caught, 2 missed (dead branch, early return). The claim of 6 of 6 is wrong: its sixth case replaced a string with itself and is filtered out (ev/plant_r003.txt).\n\n"
  "Rows changed: vscode, airgap, wall, deskagent, workers, personal, settings, admincenter.\n")
open("MASTER.md", "w").write(s)
