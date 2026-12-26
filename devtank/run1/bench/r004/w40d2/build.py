#!/usr/bin/env python3
"""python3 -B build.py : base_E0018.md + E0014 and E0013 downgrades + E0015 and E0017 results + licence citations -> MASTER.md.
Every path:line is found by regex here; a regex that matches nothing stops the build."""
import collections, json, os, re, subprocess, sys
W = os.path.dirname(os.path.abspath(__file__)); os.chdir(W); sys.dont_write_bytecode = True
import licence_lint as LL
def L(p, rx):
    for n, l in enumerate(open(LL.resolve(p), errors="replace").read().split("\n"), 1):
        if re.search(rx, l): return f"{p}:{n}"
    sys.exit(f"NO MATCH {p} {rx}")
def lic(*c): return " [lic: " + ", ".join(c) + "]"
text = open("base_E0018.md").read()
def sub(old_rx, new, count=1):
    global text
    text, n = re.subn(old_rx, lambda m: new, text, count=count, flags=re.M)
    assert n >= 1, old_rx

APACHE, MIT = r"^\s*Apache License", r"^MIT License"
AV = L("AgentVerse-OS/LICENSE", APACHE); NO = L("NOCA/LICENSE", APACHE); OS_ = L("OpenShell/LICENSE", APACHE)
BZ = L("buzz/LICENSE", APACHE); LK = L("livekit/LICENSE", APACHE); AG = L("agents/LICENSE", APACHE)
FF = L("freefall/LICENSE", MIT); SF = L("skyfall/LICENSE", MIT); HV = L("hover/LICENSE", MIT)
TA = L("tauri/LICENSE-APACHE-2.0", APACHE); TM = L("tauri/LICENSE-MIT", MIT)
AFF, GNU = r"GNU AFFERO", r"GNU GENERAL PUBLIC"
U = {n: L(f"upstream/{n}.LICENSE", rx) for n, rx in [("coder", AFF), ("filestash", AFF), ("onlyoffice", AFF), ("silo", AFF), ("komodo", GNU)]}
LM = L("agents/MODEL_LICENSE", r"LIVEKIT MODEL LICENSE")
LDEP = L("agents/livekit-agents/pyproject.toml", r'"livekit-local-inference')
LPKG = L("ev/upstream/livekit-local-inference.json", r"LicenseRef-LiveKit-Model")
R72 = L("upstream/redis-7.2.COPYING", r"Redistribution and use"); VK = L("upstream/valkey-8.0.COPYING", r"BSD|Redistribution and use")
R74a = L("upstream/redis-7.4.LICENSE.txt", r"RSAL|Redis Source Available"); R74b = L("upstream/redis-7.4.LICENSE.txt", r"Server Side Public|SSPL")
R88 = L("upstream/redis-8.8.0.LICENSE.txt", r"AFFERO|AGPL")
CR = L("buzz/deploy/compose/compose.yml", r"image: redis:"); CS = L("buzz/deploy/compose/compose.yml", r"image: pgsty/silo")

# 1. statuses moved by run evidence that the base did not take (E0014, E0013)
def row_edit(i, note, ev, status=None):
    global text
    out = []
    for l in text.split("\n"):
        if l.startswith(f"| {i} |"):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", l.strip().strip("|"))]; assert len(c) == 6, i
            if status: c[1] = status
            c[4] = "; ".join([c[4]] + ev); c[5] = (c[5] + " " + note).strip()
            l = "| " + " | ".join(c) + " |"
        out.append(l)
    text = "\n".join(out)
row_edit("wall", "Downgraded to partial (E0013, E0014): the VM view carries no agent or task field and the dashboard listens on loopback; Missing: the AURORA wall service that joins NOCA tasks and VMs.",
    [L("NOCA/internal/vmdashboard/server.go", r"func \(s \*Server\) handleVMs"), L("NOCA/internal/vmdashboard/server.go", r'case "127.0.0.1", "localhost"')], "partial")
row_edit("vscode", "Downgraded to partial (E0014): code-server is only a remote module declaration here. Missing: code-server itself (not in any clone, not run).",
    [L("AgentVerse-OS/templates/incus/main.tf", r"code-server")], "partial")
row_edit("deskagent", "Downgraded to partial (E0013): the Freefall server is a local brain (default 127.0.0.1); Missing: an authenticated connection to the AURORA server.",
    [L("freefall/src/freefall/cli.py", r'serve\.add_argument\("--host", default="127.0.0.1"')], "partial")
# E0017: Buzz mapping results
for i, note in [("people", "E0017: the mockup DM picker must allow 8 others."), ("agents", "E0017: the AURORA Bridge service key is recorded owner with policy owner_only and adds the agent after role and clearance checks."),
                ("groups", "E0017: classified channels must be private, because agents self-join open ones.")]:
    row_edit(i, note, ["ev/buzz_bridge_result.txt"])

# 2. licence citations in matrix rows and reuse rows
NAMES = {}
for l in text.split("\n"):
    m = re.match(r"\| \d+ \| (\w+) \| \S+ (\S+) \| (MIT|Apache-2\.0|BSD-3-Clause) \|", l)
    if not m: continue
    i, lc = m.group(1), m.group(3)
    repo = next(d for d in os.listdir(LL.R + "/bench/reuse/repos") if d.split("__")[1] == m.group(2))
    base = f"run1:bench/reuse/repos/{repo}/"
    f = next(x for x in sorted(os.listdir(LL.resolve(base[:-1]))) if x.upper().startswith(("LICENSE", "COPYING")))
    NAMES[i] = L(base + f, {"MIT": MIT + "|Permission is hereby", "Apache-2.0": APACHE, "BSD-3-Clause": "Redistribution and use"}[lc])
assert len(NAMES) == 15, len(NAMES)
new = []
for l in text.split("\n"):
    m = re.match(r"\| \d+ \| (\w+) \| \S+ \S+ \| (MIT|Apache-2\.0|BSD-3-Clause) \|", l)
    if m: l = l.rstrip(" |") + lic(NAMES[m.group(1)]) + " |"
    else:
        r = re.match(r"\| (\w+) \| (?:covered|partial|missing) \|", l)
        if r and r.group(1) in NAMES and "Reuse-first:" in l: l = l.rstrip(" |") + lic(NAMES[r.group(1)]) + " |"
    new.append(l)
text = "\n".join(new)
sub(r"(AgentVerse is Apache-2\.0; KVM hosting itself was not testable here\))\.", "AgentVerse is Apache-2.0; KVM hosting itself was not testable here)." + lic(AV))
sub(r"^- Licence: Apache-2\.0 \(AgentVerse-OS.*$", "- Licence: Apache-2.0 (" + AV + "). agentd's manifest says MIT (" + L("AgentVerse-OS/agentd/Cargo.toml", r'^license = "MIT"') +
    "), cloudd's says Apache-2.0 (" + L("AgentVerse-OS/cloudd/Cargo.toml", r'^license = "Apache-2\.0"') + "). Commit 9cf7afa.")

HS = L("upstream/headscale.LICENSE", r"Redistribution and use")
for i, c in [("artifacts", (U["onlyoffice"], U["filestash"])), ("network", (HS,))]:
    text = re.sub(rf"(?m)^(\| {i} \|.*?) \|$", lambda m: m.group(1) + lic(*c) + " |", text)
# 3. section 4: every licence fact with its file or manifest line
comp = [("AgentVerse OS","Apache-2.0",[AV],[L("AgentVerse-OS/cloudd/Cargo.toml",r'^license = ')]),
 ("NOCA","Apache-2.0",[NO],[L("NOCA/agent/pyproject.toml",r'^license = "Apache-2\.0"')]),
 ("OpenShell","Apache-2.0",[OS_],[L("OpenShell/Cargo.toml",r'^license = "Apache-2\.0"')]),
 ("Freefall","MIT",[FF],[L("freefall/pyproject.toml",r'^license = .*MIT')]),
 ("Skyfall","MIT",[SF],[]), ("Hover","MIT",[HV],[L("hover/package.json",r'"license": "MIT"')]),
 ("Block Buzz","Apache-2.0",[BZ],[L("buzz/Cargo.toml",r'^license = "Apache-2\.0"')]),
 ("LiveKit server","Apache-2.0",[LK],[]),
 ("LiveKit agents","Apache-2.0",[AG],[L("agents/livekit-agents/pyproject.toml",r'^license = "Apache-2\.0"')]),
 ("Tauri","Apache-2.0 or MIT",[TA,TM],[L("tauri/Cargo.toml",r'^license = "Apache-2\.0 OR MIT"')])]
s4 = ["## 4. Licences", "", "Clone paths are under the bench clones. upstream/ paths are licence files fetched or saved from outside the clones (no clone holds them). This is an engineering reading, not legal advice.", "",
      "### 4.0 The adopted components", "", "| component | licence | licence file | manifest line | forces AURORA code open? |", "|---|---|---|---|---|"]
for n, lc, f, m in comp:
    s4.append(f"| component {n} | {lc} | {', '.join(f)} | {', '.join(m) or 'no manifest field in the clone'} | No |")
s4 += ["", "NOCA and OpenShell start with 'All rights reserved' above the full Apache-2.0 text (" + L("NOCA/LICENSE", "All rights reserved") + ", " + NO + ", " + L("OpenShell/LICENSE","All rights reserved") + ", " + OS_ + ").",
       "", "### 4.1 Copyleft parts NOCA installs or vendors", "", "| part | licence (NOCA's own list) | installed or vendored at | duty |", "|---|---|---|---|"]
CSV = "NOCA/THIRD_PARTY_DEPENDENCIES.csv"
rows = open(LL.resolve(CSV)).read().split("\n")
SB, AGD, CX, DK = "NOCA/internal/sandboxpkg/assets/Dockerfile", "NOCA/agent/Dockerfile", "NOCA/3p_agents/codex/Dockerfile", "NOCA/internal/vm/desktop.go"
def inst(f, name):  # an install line of a Dockerfile or script naming the package
    return L(f, r"^(?!\s*#).*(?:^|[\s])" + re.escape(name) + r"(?:[\s\\=]|$)")
want = [("bash",[(SB,"bash"),(AGD,"bash")]),("ca-certificates",[(SB,"ca-certificates"),(AGD,"ca-certificates")]),("git",[(SB,"git"),(CX,"git"),(DK,"git")]),
 ("gnupg",[(SB,"gnupg")]),("iproute2",[(SB,"iproute2")]),("iptables",[(SB,"iptables")]),("procps",[(SB,"procps"),(AGD,"procps")]),("rsync",[(SB,"rsync")]),
 ("util-linux",[(SB,"util-linux")]),("wget",[(SB,"wget")]),("novnc",[(DK,"novnc")]),("python3-websockify",[(DK,"python3-websockify")]),
 ("gcc",[(DK,"gcc")]),("make",[(DK,"make")]),("Canonical Multipass",[])]
for name, sites in want:
    n = next(k for k, l in enumerate(rows, 1) if l.startswith(name + ","))
    lc = rows[n-1].split(",")[-1].replace("Mixed ", "")
    where = [inst(f, p) for f, p in sites]
    duty = "offer source when the image ships" if where and sites[0][0] != DK else ("installed on the user's VM from the distribution, not shipped by AURORA" if where else "no install line found in the clone: a host prerequisite, not shipped")
    s4.append(f"| {name} | {lc} | {', '.join(where) or 'none'} [lic: {CSV}:{n}] | {duty} |")
nv = next(k for k, l in enumerate(rows, 1) if l.startswith("noVNC,"))
s4.append("| noVNC (vendored, locally modified) | MPL-2.0 AND BSD-2-Clause AND BSD-3-Clause | NOCA/internal/vmdashboard/assets/vendor/novnc" + lic(f"{CSV}:{nv}",
    L("NOCA/third_party/licenses/vendor/noVNC/LICENSE.MPL-2.0", r"Mozilla Public License"), L("NOCA/third_party/licenses/vendor/noVNC/LICENSE.BSD-2-Clause", r"Redistribution and use")) + " | publish changed MPL files |")
s4 += ["", "These are separate programs or separate files, so none forces AURORA's code open. The list is the named apt or dnf packages, not everything the base images carry.",
 "", "### 4.2 Other copyleft and restricted parts", "", "| part | licence | pinned or named at | what it means |", "|---|---|---|---|",
 f"| Coder | AGPL-3.0 | {L('AgentVerse-OS/bootstrap/coder/docker-compose.yml', 'image: ghcr.io/coder/coder')} [lic: {U['coder']}] | unmodified separate service; changes must be offered to network users |",
 f"| Komodo | GPL-3.0 | {L('AgentVerse-OS/bootstrap/komodo/ferretdb.compose.yaml', 'komodo-core')} [lic: {U['komodo']}] | unmodified separate service; offer source if shipped |",
 f"| filestash (Store app) | AGPL-3.0 | {L('AgentVerse-OS/store/filestash/compose.yaml', 'image: machines/filestash')} [lic: {U['filestash']}] | optional app; do not link or modify |",
 f"| OnlyOffice (inside filestash) | AGPL-3.0 | {L('AgentVerse-OS/store/filestash/compose.yaml', 'image: onlyoffice')} [lic: {U['onlyoffice']}] | leave out of the default install |",
 f"| eSpeak NG data (Skyfall, optional) | GPL-3.0-or-later | skyfall notices [lic: {L('skyfall/THIRD_PARTY_NOTICES.md', 'eSpeak NG.*GPL-3')}] | ship without that voice until reviewed |",
 f"| elkjs (agents UI) | EPL-2.0 OR GPL-3.0-or-later | npm lock [lic: {L('AgentVerse-OS/agents/ui/package-lock.json', 'EPL-2.0 OR GPL-3.0')}] | take the EPL-2.0 choice; publish changes to it |",
 f"| LiveKit turn-detection models | LiveKit Model License | {L('agents/README.md', 'LiveKit Model License')} [lic: {LM}] | usable only with LiveKit Agents |",
 f"| n8n (Store app) | Sustainable Use License | {L('AgentVerse-OS/store/n8n-2/compose.yaml', 'image: n8nio/n8n')} [lic: {L('upstream/n8n.LICENSE', 'Sustainable Use License')}] | do not ship or preinstall |",
 f"| pgsty/silo (Buzz stack) | AGPL-3.0 | {CS} [lic: {U['silo']}] | unmodified separate service; offer source |",
 f"| redis:7-alpine (Buzz compose) | RSALv2 or SSPLv1 (from 7.4) | {CR} [lic: {R74a}, {R74b}] | BLOCKS: do not ship as is |",
 f"| Redis 7.2 or Valkey (AURORA override) | BSD-3-Clause | ev/redis.override.yml [lic: {R72}, {VK}] | ship this instead |",
 f"| Redis 8.8 (Buzz Helm chart) | RSALv2, SSPL, or AGPL, user's choice | chart default [lic: {R74a}, {R74b}, {R88}] | take AGPL as an unmodified service, or override |",
 "", "### 4.3 Can AURORA sell the bundle as is?", "",
 f"- No, because of the Redis image in Buzz's compose file ({CR}). The override to 7.2 clears it (E0015: the needed commands and Lua scripts load on BSD Redis; the Buzz relay was not run)." + lic(R72),
 f"- livekit-agents declares livekit-local-inference as a hard dependency ({LDEP}); that package is Apache-2.0 AND the LiveKit Model License [lic: {LPKG}, {LM}, {AG}].",
 "- It is removable without a fork (E0015, run there, not re-run here): a uv override drops it and a 20-line AURORA stub plus the silero VAD keeps an agent session working, losing the local end-of-turn model." + lic(L("upstream/silero-vad.LICENSE", MIT)) + " silero VAD is MIT.",
 "- The 978 Store manifests carry no licence field, so no Store app is preinstalled or bundled until it has a bill of materials row.",
 "", "Not scanned: Rust, Go, npm, and most Python transitive dependencies, other Store apps, base images, and WebKitGTK under Tauri on Linux.",
 "", "### 4.4 Licence gate (E0011)", "", "Gate rule: the build blocks unknown licences, GPL or AGPL when linked, and source-available licences when AURORA ships them.", "GATE", ""]

# gate over the full bill of materials, stock and with the override
os.makedirs("ev", exist_ok=True)
open("ev/redis.override.yml", "w").write("services:\n  redis:\n    image: redis:7.2-alpine\n")
bom = json.load(open("ev/bom.json"))
for r in bom:
    e = r["evidence"]
    if not e.startswith("/"): r["evidence"] = os.path.join(W, "ev", e) if not e.startswith("upstream/") else os.path.join(W, "ev", e)
def row(n, lc, ev, pat, mode="service"):
    return dict(name=n, licence=lc, mode=mode, distributed=True, modified=False, evidence=LL.resolve(ev.rsplit(":", 1)[0]), pattern=pat)
common = [row("buzz-silo", "AGPL-3.0", U["silo"], AFF), row("silero-vad", "MIT", "upstream/silero-vad.LICENSE:1", "MIT License", "linked")]
import shutil; shutil.copy("ev/licence_gate.py", ".gate_copy.py")
gsrc = open(".gate_copy.py").read(); os.remove(".gate_copy.py")
g = {"__name__": "gate"}; exec(compile(gsrc, "licence_gate", "exec"), g)
old = g["klass"]; g["klass"] = lambda t: "restricted" if t == "LicenseRef-RSALv2" else old(t)
import io, contextlib
out, res = "", {}
for name, extra in [("stock", [row("buzz-redis-7.4", "LicenseRef-RSALv2 OR SSPL-1.0", R74a, "Redis")]), ("override", [row("buzz-redis-7.2", "BSD-3-Clause", R72, "Redistribution and use")])]:
    json.dump(bom + common + extra, open(f"ev/bom_{name}.json", "w"), indent=1)
    b = io.StringIO()
    with contextlib.redirect_stdout(b): g["main"](f"ev/bom_{name}.json")
    out += f"## {name}\n" + b.getvalue(); res[name] = (len(bom + common + extra), b.getvalue().strip().split("\n")[-1])
open("ev/licence_gate.out", "w").write(out)
s4[s4.index("GATE")] = "Result: " + "; ".join(f"{k}: {v[1]} on {v[0]} rows" for k, v in res.items()) + " (ev/licence_gate.out)."
a = text.index("## 4. Licences"); b = text.index("## 5. Plan assumptions")
text = text[:a] + "\n".join(s4) + "\n" + text[b:]

# 4. counts, proof table, title
F = [f["id"] for f in json.load(open("../../spec/features.json"))]
st = collections.Counter(m.group(2) for m in re.finditer(r"^\| (\w+) \| (covered|partial|missing) \|", text, re.M) if m.group(1) in F)
sub(r"^# MASTER.*$", "# MASTER: AURORA G1 INVENTORY (round 4, licence facts cited to file and line)")
sub(r"^Result: \d+ covered, \d+ partial, \d+ missing", f"Result: {st['covered']} covered, {st['partial']} partial, {st['missing']} missing")
sub(r"Downgraded by the proof run: none\.", "Downgraded from the round 3 merge: wall, vscode, deskagent (E0013, E0014).")
sub(r"^\| \d+ \| (wall|vscode|deskagent) \| \d+/\d+ .*\n", "", count=3)
k = 0
def ren(m):
    global k; k += 1; return f"| {k} | {m.group(1)} | {m.group(2)}"
text = re.sub(r"^\| \d+ \| (\w+) \| (\d+/\d+ )", ren, text, flags=re.M)
sub(r"^Run: sh proofs\.sh.*$", text[text.index("Run: sh proofs.sh"):].split("\n")[0] + f" The table lists the {k} rows still covered; the script also runs the chains of the three downgraded rows, which show less than the feature text.")
open("MASTER.md", "w").write(text)
print(dict(st), res)
