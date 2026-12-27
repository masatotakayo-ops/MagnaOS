#!/usr/bin/env python3
"""Writes inventory.json and INVENTORY.md: every measured screen, its features, and what backs it.
The words (features, reasons) are written here by hand; whether a screen is backed is checked by judge.py
against measured.json, never taken from this file."""
import hashlib, json, os
W = os.path.dirname(os.path.abspath(__file__)); SPEC = os.path.join(W, "../../spec")
FEATS = json.load(open(SPEC + "/features.json"))
M = json.load(open(W + "/measured.json"))
ST = "GET /state"
# feature -> (routes that exist on the slice but this screen does not use, what is missing)
F = {
 "ask": ("POST /say,POST /model/ask", "Ask window and command bar answer from the script in route(); /model/ask is never called by the page"),
 "inbox": ("", "no mail, Teams, Zoom, or Webex connector and no route"),
 "decide": ("POST /decide," + ST, "cards from the server sit on top of the mockup's own cards"),
 "artifacts": ("", "no artifact store or editor route"),
 "people": ("GET /desktops", "no route lists people; sign-in names are in Keycloak only"),
 "agents": ("POST /say", "no route lists agents or their engines"),
 "groups": ("POST /say", "slice posts to one real Buzz group; no route lists groups or messages"),
 "meetings": ("POST /meeting/token,POST /meeting/hook", "real LiveKit server and agent join exist; no screen requests a token"),
 "calendar": ("", "no calendar connector and no route"),
 "activity": (ST + ",GET /workspace", "server jobs are added to the mockup's own WORK list"),
 "projects": ("", "AgentVerse adapter only; Incus projects are a stand-in on staging"),
 "files": ("", "AgentVerse file adapter only; no route"),
 "terminal": ("", "AgentVerse agentd not on the staging stack"),
 "vscode": ("", "AgentVerse store app not on the staging stack"),
 "engines": ("", "AgentVerse agentd not on the staging stack"),
 "mcp": ("", "no route lists MCP servers"),
 "store": ("", "AgentVerse store not on the staging stack"),
 "gate": ("POST /say,POST /decide", "the gate acts inside these calls; no route lists capabilities or grants"),
 "opcap": ("", "no route lists what an app can do"),
 "workers": (ST + ",GET /workspace", "worker is a mock (deploy/STANDINS.md); no screen view or steps route"),
 "wall": ("GET /workspace", "worker is a mock; no route lists workers"),
 "teach": ("", "Freefall adapter only; no recording route"),
 "flows": ("", "no route lists routines"),
 "evolve": ("", "no Evolve service on the staging slice"),
 "ledger": (ST + ",GET /workspace", "signed events are served, but this screen draws the mockup's spend table"),
 "budgets": (ST + ",POST /budget", "budget and warnings are served; the screen does not read or set them"),
 "autonomy": ("", "no autonomy route"),
 "safety": ("POST /say", "Hover check is a module behind the gate; no settings or log route"),
 "deskagent": ("", "Freefall and Skyfall run on the person's computer; adapters only"),
 "voice": ("POST /meeting/token", "no speech service on staging"),
 "settings": ("POST /say", "settings change by phrase through /say; no route lists them, so the screen holds its own values"),
 "setup": ("", "no setup route; the wizard only changes the page"),
 "admincenter": ("GET /desktops", "no admin route; people, roles, and policies are the mockup's data"),
 "identity": ("GET /desktops", "real Keycloak checks every token, but no sign-in page or directory route"),
 "compliance": ("GET /workspace", "no retention, hold, or search route"),
 "orgchart": ("", "no directory route"),
 "integrations": ("", "no connector route"),
 "passwords": ("", "no vault or key route"),
 "updates": ("", "no update service"),
 "backups": ("", "no backup service"),
 "channels": ("", "no notification channel route"),
 "devices": ("", "no device route"),
 "network": ("", "no Tailscale or Headscale on the staging stack"),
 "airgap": ("GET /workspace,POST /say", "airgapped flag is served; the screen does not read it"),
 "workspace": ("GET /workspace,GET /desktops", "no route names the company; the name is the mockup's"),
 "desktops": ("GET /desktops,GET /workspace", "the page keeps the mockup's desktops, not the signed-in person's"),
 "personal": ("GET /desktops", "personal desktop exists on the server; the page does not show it"),
 "widgets": ("", "widgets are kept in the page only"),
 "scapes": ("", "drawn in the browser; needs no service"),
 "events": ("", "drawn in the browser; needs no service"),
 "fidelity": ("", "the mockup itself is served; no Svelte or Tauri build on the stack"),
 "languages": ("", "page strings only; needs no service"),
 "operability": ("POST /say", "one of three typed entry points reaches /say"),
 "search": ("", "no search route"),
 "models": ("POST /model/ask", "one model setting on the server; the screen does not read or set it"),
}
assert sorted(F) == sorted(f["id"] for f in FEATS)
# mockup names in features.json that are screen ids under another name
ALIAS = {"work": "app:work", "network": "app:airgap", "airgap": "app:airgap", "gate": "app:sxgate"}
X = {  # screens that are not named by a feature's mockup key: features each one shows
 "shell:world": "scapes", "shell:veil": "scapes", "shell:fade": "scapes", "shell:motto": "scapes", "shell:hmotto": "scapes", "shell:sigstat": "scapes",
 "shell:bar": "workspace,desktops", "shell:hello": "ask,scapes", "shell:simple": "ask,activity,decide", "shell:widgets": "widgets", "shell:wins": "desktops",
 "shell:dock": "workspace", "shell:cbar": "ask,operability,search", "shell:toasts": "events", "shell:cmd": "search", "shell:gate": "gate", "shell:xwDefs": "workers",
 "shell:tkGlow": "teach", "shell:tkChips": "teach", "shell:tkPill": "teach", "shell:en-srch": "compliance,search",
 **{"shell:sd-" + k: "deskagent" for k in "off ss pick hl cur hint safe".split()},
 "app:ask": "ask", "app:aurora": "ask,operability,search", "app:opcap": "opcap", "app:learn": "autonomy,opcap", "app:huddles": "meetings,voice",
 "app:admin": "admincenter", "app:convos": "search,agents", "app:sxapp": "store", "app:sovconn": "models", "app:airgap": "network,airgap", "app:sxgate": "gate",
 "view:ask": "ask", "view:inbox": "inbox", "view:decide": "decide", "view:artifacts": "artifacts", "view:people": "people", "view:team": "agents",
 "view:groups": "groups", "view:meetings": "meetings", "view:calendar": "calendar", "view:now": "activity", "view:live": "workers", "view:scheduled": "flows",
 "view:done": "activity", "view:improved": "evolve", "view:projects": "projects", "view:files": "files",
 "admin:overview": "admincenter,workspace", "admin:people": "people,admincenter", "admin:roles": "admincenter,identity", "admin:permissions": "admincenter,gate",
 "admin:desktops": "desktops,admincenter", "admin:agents": "agents,autonomy", "admin:devices": "devices", "admin:policies": "admincenter,safety",
 "admin:signin": "identity", "admin:compliance": "compliance", "admin:licences": "admincenter,budgets", "admin:audit": "compliance,ledger", "admin:orgchart": "orgchart",
 "settings:me": "settings,languages,scapes", "settings:aurora": "settings,autonomy,voice", "settings:desktops": "settings,desktops", "settings:comm": "settings,meetings,integrations",
 "settings:apps": "settings,store", "settings:privacy": "settings,safety,models", "settings:system": "settings,updates,backups", "settings:setup": "settings,setup",
 "settings:workspace": "settings,workspace,personal",
 "setup:Welcome": "setup,languages", "setup:Who it is for": "setup,personal", "setup:Your workspace": "setup,workspace", "setup:Owner account": "setup,identity",
 "setup:The server": "setup,network", "setup:Sign-in and people": "setup,identity", "setup:Desktops": "setup,desktops", "setup:Models": "setup,models,engines",
 "setup:AI team": "setup,agents", "setup:Connections": "setup,integrations,channels", "setup:Starter apps": "setup,store", "setup:Safety": "setup,safety",
 "setup:Backups and updates": "setup,backups,updates", "setup:Devices": "setup,devices", "setup:Review and finish": "setup",
}
def features_of(s):
    named = [f["id"] for f in FEATS if ALIAS.get(f["mockup"], "app:" + f["mockup"]) == s]
    out = named + [x for x in X.get(s, "").split(",") if x and x not in named]
    if not out: raise SystemExit("no feature for screen " + s)
    return out
LIVE = {  # screens that show server data today, with the call that brings it
 "app:work": "the server's job card, among 7 cards of the mockup's own", "view:now": "the server's job card, among 7 cards of the mockup's own",
 "app:decide": "the server's Decide cards, on top of the mockup's cards", "view:decide": "the server's Decide cards, on top of the mockup's cards",
 "app:widgets": "widget gallery previews read the mockup's WORK list, which holds the server's job", "shell:wins": "holds the Work and Decide windows",
 "shell:bar": "bell entries from Ledger events; the rest of the bar is the mockup's", "shell:toasts": "toasts from decision and budget events",
}
rows = []
for s in M["screens"]:
    feats = features_of(s)
    unwired = sorted({r for f in feats for r in F[f][0].split(",") if r})
    if s in LIVE:
        rows.append({"screen": s, "features": feats, "backing": "mixed", "api": [ST], "reason": LIVE[s], "unused": []})
    else:
        why = "; ".join(dict.fromkeys(F[f][1] for f in feats))
        rows.append({"screen": s, "features": feats, "backing": "stand-in", "api": [], "unused": unwired, "reason": why})
inv = {"mockup_sha256": hashlib.sha256(open(SPEC + "/mockup.html", "rb").read()).hexdigest(), "screen_count": len(rows), "rows": rows}
json.dump(inv, open(W + "/inventory.json", "w"), indent=1)
with open(W + "/INVENTORY.md", "w") as f:
    f.write("# Screen inventory, staging stack, base E0117\n\n%d screens and panels, %d mixed, %d stand-in. No screen is fully backed by a service.\n\n" % (
        len(rows), sum(r["backing"] == "mixed" for r in rows), sum(r["backing"] == "stand-in" for r in rows)))
    f.write("| Screen | Features | Backing | API used | API present, not used | Reason |\n|---|---|---|---|---|---|\n")
    for r in rows:
        f.write("| %s | %s | %s | %s | %s | %s |\n" % (r["screen"], ", ".join(r["features"]), r["backing"], ", ".join(r["api"]), ", ".join(r["unused"]), r["reason"]))
