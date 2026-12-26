#!/usr/bin/env python3
"""MASTER = E0009 master + E0007, E0008, E0010, E0011, E0012 + downgrades, reuse citations, acceptance tests.
Every path:line below is resolved by regex; a regex that matches nothing stops the build. Counts come from the rows."""
import json, os, re, sys
W = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(W+"/../../.."); B = "/tmp/claude-0/s/810509977660/bench"
E = "bench/r003/w0563/ev/"; P = E+"prior/"
seen = {}
def L(path, rx):
    for n, l in enumerate(open(os.path.join(B, path), errors="ignore").read().split("\n"), 1):
        if re.search(rx, l): seen[f"{path}:{n}"] = l.strip()[:140]; return f"{path}:{n}"
    sys.exit(f"NO MATCH {path} {rx}")
old = open(R+"/bench/r002/wf2fd/MASTER.md").read()
def cells(l): return [c.strip() for c in l.strip().strip("|").split("|")]
sec = lambda n: old.split(f"\n## {n}. ")[1].split("\n## ")[0]
order, rows = [], {}
for l in sec(1).split("\n"):
    c = cells(l) if l.startswith("| ") else []
    if len(c) == 6 and c[1] in ("covered","partial","missing"):
        ev = [x.strip() for x in c[4].split(";")]
        ev = [P+"refs.txt" if x=="out/refs.txt" else x.replace("bench/r002/wf2fd/out/",P).replace("bench/r001/w961d/ev/",P) for x in ev]
        ev = [x for x in ev if not x.endswith("refs.txt")]
        note = c[5].replace("bench/r001/w961d/ev/",P)
        order.append(c[0]); rows[c[0]] = dict(st=c[1], comp=c[2], how=c[3], ev=ev, note=note)
def edit(i, st=None, comp=None, how=None, add=(), note=None, more=""):
    r = rows[i]
    if st: r["st"] = st
    if comp: r["comp"] = comp
    if how: r["how"] = how
    r["ev"] += [x for x in add if x not in r["ev"]]
    if note: r["note"] = note
    if more: r["note"] += " " + more
RS = "buzz/crates/buzz-relay/src/"; NR = "not run here because the relay needs Rust crates that are not cached and cells may not fetch large dependencies"
# E0010 (schema run here) is the base for these three; E0007 adds the enforcing lines and three gaps
edit("people", comp="Buzz + AURORA identity-key service", how="AURORA keeps one Buzz key per Keycloak user and signs events; POST /events, /query",
  add=[P+"buzz_schema.txt", L(RS+"handlers/ingest.rs", r"verify_event\(&event_for_verify\)"), L("buzz/crates/buzz-db/src/store/dm.rs", r"const MAX_DM_PEOPLE"), L(RS+"handlers/command_executor.rs", r"if people > MAX_DM_PEOPLE"), L(RS+"router.rs", r'\.route\("/events"')],
  note="Identity is a key pair; every event is signature checked. Schema run here. A DM holds at most 9 people, caller included, agents not counted; the mockup picker allows 9 others, so AURORA caps it at 8 other people. Missing: AURORA client screen and the Keycloak to key mapping. "+NR+".")
edit("agents", comp="Buzz + AgentVerse engines + AURORA bridge", how="Agent key with an owner, role bot (kind 9000); AURORA publishes kind 10100 {channel_add_policy: owner_only}; GET and POST /agents/api/agents",
  add=[P+"buzz_schema.txt", L("buzz/migrations/0001_initial_schema.sql", r"channel_add_policy\s+channel_add_policy NOT NULL DEFAULT 'anyone'"), L(RS+"handlers/channel_authz.rs", r'"owner_only" => \{'), L(RS+"handlers/side_effects.rs", r"^async fn handle_agent_profile")],
  note="Schema run here (person and bot agent in one private channel). Default add policy is anyone, so the AURORA bridge must set owner_only when it creates each agent. The latest schema has no owner foreign key (orphan owner accepted), so the bridge checks the owner exists. Missing: bridge from Buzz agent key to agentd engines, and agent categories (no such field found). "+NR+".")
edit("groups", comp="Buzz channels (never the Buzz group type) + AURORA groups service", how="Create channel 9007 as stream or forum, put user 9000, remove user 9001, members 39002, roles 39003",
  add=[P+"buzz_schema.txt", L(RS+"handlers/groups.rs", r"then_some\(GROUP_PEOPLE_ONLY\)"), L("buzz/migrations/0121_group_channel_type.sql", r"ADD VALUE|ALTER TYPE")],
  note="The Buzz type named group takes people only, so AURORA Groups map to channels of type stream (chat, threads, canvases) or forum. Six roles. Schema run here. Missing: AURORA client screen. "+NR+".")
edit("channels", comp="AgentVerse channels + AURORA settings service", add=[L("AgentVerse-OS/agents/src/main.rs", r'"/agents/api/notify/channels"')], more="AURORA settings service writes these routes behind the proxy.")
edit("devices", comp="AgentVerse PWA + Tauri + AURORA device registry service", how="POST /agents/api/push/subscribe; Tauri invoke_handler",
  add=[L("AgentVerse-OS/agents/src/main.rs", r'"/agents/api/push/subscribe"')], more="The AURORA device registry service records each subscription per user and owns the list and removal.")
edit("network", comp="Tailscale (in AgentVerse) + Headscale + AURORA network setup service", how="AURORA runs tailscale up --login-server on the host, then reads /api/setup/tailscale",
  add=[L("AgentVerse-OS/cloudd/src/setup.rs", r'run\("tailscale", &\["up", "--timeout"')], note="cloudd runs tailscale up with no --login-server, so the AURORA network setup service sets the Headscale login server itself with the tailscale command (CLI flag from Tailscale documentation; not run here because it needs Headscale, which is not cloned). Missing: that service and Headscale (not cloned).")
edit("widgets", comp="AgentVerse desktop + AURORA interface", add=[L("AgentVerse-OS/cloudd/src/api.rs", r'"/widgets/feed"')], more="The AURORA interface draws them from GET /api/widgets/feed.")
# E0008: add its acting lines and limits
edit("files", add=[L("AgentVerse-OS/cloudd/src/files.rs", r"pub async fn file_list")], more="Host roots are plain std::fs; project roots go through Incus. All running projects are listed as roots; no cross-project copy or search.")
edit("terminal", add=[L("AgentVerse-OS/agentd/src/pty.rs", r"spawn_command")], more="agentd needs no KVM or GPU; it is unbuilt only for lack of Rust crates.")
edit("gate", add=[L("AgentVerse-OS/cloudd/src/gate.rs", r"^pub fn render_caddyfile")])
edit("workers", comp="NOCA + OpenShell + AURORA gate adapter that answers NOCA's pause", add=[P+"noca_probe.out.json", L("NOCA/agent/src/noca_agent/orchestrator.py", r"approval_required=lambda"), L("NOCA/cmd/task.go", r"^\s*if .*[Cc]odex|return .*[Cc]odex")],
  more="Real agent CLI with a mock model (E0008): rm -rf and ls both stop with 0 effects; approve runs once, deny 0 times; --approve-tools never pauses. The pause holds tool calls, not effects, and Codex sandboxes never pause.")
edit("mcp", more="MCP rollout writes configs for claude, codex, and gemini (agentd/src/mcp.rs:124); the other engines get them only over ACP.")
edit("updates", more="Rollback restores the previous cloudd binary only, not Store manifests or app data.")
edit("flows", more="The event trigger reads AgentVerse core events only.")
# Downgrades (reading the code that acts against the feature text)
edit("wall", st="partial", comp="NOCA VM dashboard + AURORA wall service", add=[L("NOCA/internal/vmdashboard/server.go", r"func \(s \*Server\) handleVMs"), L("NOCA/internal/vmdashboard/server.go", r'case "127.0.0.1", "localhost", "::1"')],
  note="Downgraded from covered: /api/vms returns stored VM records (id, name, status, desktop address), with no task or agent state, and only for VM targets; the server listens on loopback only. Missing: the AURORA wall service that joins NOCA tasks, sandboxes, and VMs into all workers.")
edit("deskagent", st="partial", comp="Freefall + Skyfall + AURORA server adapter", add=[L("freefall/src/freefall/server/__init__.py", r"if proof is None and self\.owner_only"), L("freefall/src/freefall/cli.py", r'serve\.add_argument\("--host", default="127.0.0.1"\)')],
  note="Downgraded from covered: the Freefall brain tests ran here, but its server is a local brain (default 127.0.0.1, sessions proven by an owner token from the app that started it). Missing: an authenticated connection to the AURORA server. Skyfall needs macOS on Apple silicon (skyfall/swift/Package.swift:7), not run here.")
for i, r in rows.items():
    if r["st"] == "covered": r["ev"].append(E+"proofs.txt")
# reuse-first cache, one judgement per missing row (listing text and licence only; nothing built or read)
REUSE = {"inbox":("leeguooooo/mail-use","could deliver the Gmail and IMAP part; not Teams, Zoom, Webex, or Buzz"),
 "artifacts":("ether/etherpad","could deliver text editing (also suitenumerique/docs); no versioned model across types"),
 "calendar":("natelindev/tsdav","could deliver CalDAV sync; no find-a-time"),
 "opcap":("callstack/agent-device","can drive apps; gives no capability cards or score"),
 "autonomy":("openguardrails/openguardrails","could deliver policy enforcement (also NVIDIA/Nomos); no earned trust levels"),
 "settings":("Flagsmith/flagsmith","stores flags only; no candidate delivers scopes, locks, history, and undo together"),
 "admincenter":("hasinhayder/tyro-dashboard","none fits: a Laravel admin panel, not an admin over Keycloak and Buzz"),
 "orgchart":("whackyhack/Splunk-org-chart","none fits"),
 "integrations":("Vexa-ai/vexa","could deliver meeting join and transcripts for Teams and Zoom; not Webex or messages"),
 "workspace":("egret-data/platform","none fits: a data platform"), "desktops":("LikhithSP/MacOS-Web-Simulator","none fits: a simulator"),
 "scapes":("programmersd21/wallr","none fits: a native wallpaper engine"), "events":("mohak34/opencode-notifier","none fits: hooks for a coding agent"),
 "fidelity":("americanexpress/jest-image-snapshot","delivers the screen-match test only, not the interface"),
 "operability":("gonzaroman/acornix","none fits")}
missing = [i for i in order if rows[i]["st"] == "missing"]
assert sorted(missing) == sorted(REUSE), (missing, list(REUSE))
for i, (name, verdict) in REUSE.items():
    d = json.load(open(f"{W}/ev/reuse/{i}.json"))
    hit = [x for x in d["results"] if x["full_name"] == name]
    lic = hit[0]["license"] if hit else sys.exit("no candidate "+name)
    edit(i, add=[E+f"reuse/{i}.json"], more=f"Reuse cache: {name} ({lic}{', excluded by licence' if hit[0]['excluded'] else ''}): {verdict}.")
n = {s: sum(r["st"]==s for r in rows.values()) for s in ("covered","partial","missing")}
table = ["| id | status | component or AURORA service | interface used | evidence | note |", "|---|---|---|---|---|---|"]
table += [f"| {i} | {r['st']} | {r['comp']} | {r['how']} | {'; '.join(r['ev'])} | {r['note']} |" for i, r in ((i, rows[i]) for i in order)]
# interfaces (E0012)
tsv = [l.split("\t") for l in open(W+"/ev/prior/interfaces.tsv").read().split("\n")[1:] if l]
itab = [f"- {f}: {nm} ({c}), {p+':'+ln if p!='-' else 'no line: '+rx}{', behind proxy' if 'proxy' in v else ''}" for f,c,nm,p,ln,rx,v in tsv if rows[f]["st"]!="covered"]
acc = open(W+"/ev/accept.txt").read().strip().split("\n")
fails = lambda k: " ".join(l.split()[0] for l in acc[:-1] if k in l)
bom = json.load(open(W+"/ev/prior/bom.json"))
gate = [l for l in open(W+"/ev/prior/licence_gate.txt").read().split("\n") if re.match(r"(DUTY|OK|BLOCK)", l)]
ifc = open(W+"/ev/ifcheck.txt").read().strip() if os.path.exists(W+"/ev/ifcheck.txt") else "(run ifcheck)"
proofs = open(W+"/ev/proofs.txt").read().strip().split("\n")[-1]
plant = open(W+"/ev/plant.txt").read().strip()
lk = [L("agents/livekit-agents/pyproject.toml", r"livekit-local-inference"), L("agents/livekit-agents/livekit/agents/inference/vad.py", r"^from livekit\.local_inference"), L("agents/MODEL_LICENSE", r"Limitation on Use")]
rd = [L("buzz/deploy/compose/compose.yml", r"image: redis:7-alpine"), L("buzz/docker-compose.yml", r"image: redis:7-alpine"), L("buzz/deploy/compose/compose.yml", r"image: pgsty/silo")]
s2 = sec(2).split("\n",1)[1].strip().replace("bench/r001/wf2c1/",P).replace("bench/r001/w55ef/",P)
s4 = sec(4).split("\n",1)[1].strip().replace("bench/r002/wf2fd/out/",P)
s4 = "\n".join(l for l in s4.split("\n") if not l.startswith(("| LiveKit turn-detection","| Buzz stack images")))
s5 = sec(5).split("\n",1)[1].strip(); s7 = sec(7).split("\n",1)[1].strip()
doc = f"""# MASTER: AURORA G1 INVENTORY (second master, round 3)

Result: {n['covered']} covered, {n['partial']} partial, {n['missing']} missing, of 55. No feature has been shown impossible by any route; no kill criterion is met (AgentVerse is Apache-2.0; KVM hosting itself was not testable here).

Status rule: covered = run here, or cannot run here for a hardware, daemon, or OS reason and the source shows it, with a proof a checker can rerun. Code that could run but was not built is partial.
Changes from E0009 (13 covered, 27 partial, 15 missing): wall and deskagent covered to partial. E0007, E0008, E0010, E0011, and E0012 are merged.

Paths: clone paths are relative to /tmp/claude-0/s/810509977660/bench; paths starting bench/ are relative to the run folder. All evidence files are under bench/r003/w0563/ev. Cited lines resolved by regex are printed in {P}refs.txt. Rebuild: python3 -B bench/r003/w0563/build.py.

## 1. Gap matrix (L1, L4)

""" + "\n".join(table) + f"""

## 2. AgentVerse base (L2)

{s2}

## 3. What ran here (L3)

| experiment | result | saved output, rerun |
|---|---|---|
| Proof per covered row (route with handler, then the acting line in each body) | {proofs} | {E}proofs.txt; python3 -B bench/r003/w0563/proofs.py |
| Planted defects on that proof | 6 of 6 caught; 2 missed: a dead branch and an early return | {E}plant.txt; python3 -B bench/r003/w0563/plant.py |
| AgentVerse gate.rs renderer compiled with rustc | default 403 no grant, 2 granted routes, key quoted | {P}gate_spike.txt; sh {P}gate_spike.sh |
| NOCA approval pause, control tests, scripted model | 42 passed, 11 subtests passed | {P}noca_approval.txt; {P}noca_approval.sh (installs about 120 MB) |
| NOCA real agent CLI, mock model and desktop (E0008) | rm -rf held with 0 effects; approve 1 run; deny 0 runs | {P}noca_probe.out.json; {P}noca_probe.py |
| Buzz 167 migrations on PostgreSQL 16 (E0010) | 0 failures; person and bot agent in one private channel | {P}buzz_schema.txt; sh {P}buzz_run.sh |
| Freefall tests (commit a85dec9) | 1209 tests, 0 failures, 12 skipped (saved record; needs installed test dependencies) | {P}pytest.txt |
| Hover guard (commit de6046f) | guard tests 2 of 2; keyword matcher holds 9 of 32 effects, injection matcher 2 of 6 | {P}hover/out; sh {P}hover/run.sh |
| Store manifests | 978 | {E}proofs.txt |

Proof limits: it shows the code path exists. It cannot see a dead branch or early return, whether the code runs, who may call it, or whether it fully meets the feature text.

{plant}

## 4. Licences

{s4}
| LiveKit local inference and turn-detection models | LiveKit Model License (not open source) | {', '.join(lk)} | No, with duties: see below. |
| pgsty/silo (Buzz object store) | AGPL-3.0, fetched ({E}fetch/pgsty_silo_main_LICENSE) | {rd[2]} | No as a separate unmodified service; offer its source. |
| Redis image redis:7-alpine | 7.4 and later: RSALv2 or SSPLv1; 7.2: BSD-3-Clause, both fetched ({E}fetch) | {rd[0]}, {rd[1]} | Not sellable as is in a hosted bundle without review. |

Settled facts:
- livekit-local-inference is a hard dependency of livekit-agents, not optional: {lk[0]} lists it and {lk[1]} imports it at module top. Meetings with agents therefore ship it. AURORA can sell that bundle under the model licence: use only with LiveKit Agents, do not use output to develop other models, keep the copyright notice ({lk[2]}). Meetings without agents or captions can ship LiveKit server alone.
- Redis: Buzz pins only the major tag 7-alpine, which floats past 7.2. AURORA must not sell it as is: pin redis:7.2-alpine or use Valkey (an image override, no fork; not run here).
- silo: AGPL-3.0, sellable only as a separate unmodified service with a source offer; any S3-compatible store may replace it (not run here).

Bill of materials from E0011 ({len(bom) if isinstance(bom,list) else len(bom.get('components',bom.get('parts',[])))} rows, {P}bom.json). Law: every part enters it with licence and mode; the build blocks unknown licences, GPL or AGPL when linked, and source-available licences when AURORA ships them. 978 of 978 store manifests carry no licence field, so AURORA preinstalls no store app until its row exists. Gate output (python3 licence_gate.py bom.json):

```
""" + "\n".join(gate) + f"""
```

## 5. Plan assumptions that fail

{s5}
- NOCA's pause holds tool calls, not effects, and Codex sandboxes never pause (E0008): the AURORA gate cannot rest on it alone.
- Buzz's group type refuses agents (E0010), and agents default to add policy anyone (E0007).
- The NOCA dashboard is not a workforce wall, and the Freefall brain is not a server for remote desktops (this master).

## 6. Outside interface for every row not covered (E0012)

Each line declares the interface; none was called, so sufficiency is not shown. Check: python3 -I {P}ifcheck.py check bench/r003/w0563/matrix.md {P}interfaces.tsv

```
{ifc}
```

""" + "\n".join(itab) + f"""

## 7. Acceptance tests (forecast for the next gates)

T1 screen: the feature's mockup screen opens. T2 ask: one plain sentence reaches that screen or does the act. Run: node bench/r003/w0563/accept.js (mockup baseline) or with a URL of AURORA that exposes window.__m() returning APPS, st, open, and route. Sentences: {E}../phrases.json, written once by this cell and not tuned.

Baseline on the mockup ({E}accept.txt): {acc[-1]}. Planted check ({E}accept_planted.txt): one removed screen and one broken route are both caught.
Forecast: AURORA passes G-final only at 55 of 55 on T1 and T2. The mockup routes {sum('A=pass' in l for l in acc[:-1])} of 55, so asking is not specified by the mockup for the rest. Failing T2 today: {fails('A=FAIL')}.

Journeys (pass or fail, to run once a server exists; none run here):

| id | journey | passes only if |
|---|---|---|
| J1 | A project without a grant calls db.gate, then the Owner grants db and it calls again | first call 403 no grant, second reaches the database, the project never sees the key |
| J2 | An agent on a NOCA worker is asked to delete a file, and the approver says no | one item appears in Decide, the file still exists, the Ledger has the job and the refusal |
| J3 | The same delete inside a Codex sandbox | the AURORA gate still holds it (NOCA alone will not) |
| J4 | A member, not an admin, asks AURORA to add a user | refused through the proxy, and the direct cloudd and agents ports are unreachable |
| J5 | A Finance desktop is set to local models only, then asked a question | no request leaves the server (packet capture), and the answer is labelled local |
| J6 | A second person's agent is added to a private channel by a non-owner | refused with policy owner_only |

## 8. Where entries disagreed, and what was kept

{s7}
| wall: E0009 says covered | partial | NOCA/internal/vmdashboard/server.go lists VM records only and listens on loopback only. |
| deskagent: E0009 says covered | partial | freefall server is a local brain; the server connection E0009 itself says AURORA writes does not exist. |
| people, agents, groups: E0007 and E0010 both rewrite them | E0010 as base, E0007's enforcing lines and gaps added | E0010 ran the schema here; E0007 names the add policy default and the DM cap. |
| gate, files, terminal, workers: E0008 and E0009 rows differ | E0009's status, E0008's lines and limits added | E0009 ran the gate renderer; E0008 ran the worker pause with the real CLI. |
| files, terminal: E0008 says agentd and host files need no hardware | covered | The features are project files and project tools, which run in Incus containers. |

## 9. Weakest link and open debts

Weakest: asking. Every app must be operable by asking; no component provides it (operability and opcap are missing) and the mockup routes few of the sentences. Next: build the AURORA capability-card format and drive one adopted route through it behind the role proxy, then run J1 and J4.
Open: build cloudd, agents, agentd, Buzz, and LiveKit once in a shared cache; run the sign-in proxy; anything needing KVM, a GPU, macOS, or vendor clouds; Rust and npm transitive licences.
"""
open(W+"/matrix.md","w").write("\n".join(table)+"\n")
open(W+"/MASTER.md","w").write(doc)
refs = dict(seen)
for r in rows.values():
    for x in r["ev"]:
        m = re.match(r"(.+):(\d+)$", x)
        if m and not x.startswith("bench/"):
            refs.setdefault(x, open(os.path.join(B, m[1]), errors="ignore").read().split("\n")[int(m[2])-1].strip()[:140])
open(W+"/ev/prior/refs.txt","w").write("".join(f"{k}: {v}\n" for k, v in sorted(refs.items())))
print(n)
