#!/usr/bin/env python3
"""Writes change/spec/decisions.json and copies every cited file into change/spec/reuse_ev.
python3 -I make.py SNAPSHOTS  (the reading below is this cell's; needles are checked against the files)"""
import json, pathlib, shutil, subprocess, sys
W = pathlib.Path(__file__).resolve().parents[1]
RUN = W.parents[2]
SNAP = pathlib.Path(sys.argv[1])
CACHE = RUN / "bench/reuse/repos"
EV = W / "change/spec/reuse_ev"
shutil.rmtree(EV, ignore_errors=True)

def licence(root):
    f = sorted(p for p in root.iterdir() if p.is_file() and p.name.lower().startswith(("license", "licence", "copying")))[0]
    head = f.read_text()[:1500]
    name = "Apache-2.0" if "Apache License" in head else "MIT" if ("MIT License" in head or "Permission is hereby granted" in head) else None
    assert name, f
    return name, f.name

def read(root, repo, rel, needle):
    lines = (root / rel).read_text().split("\n")
    n = next(k for k, l in enumerate(lines, 1) if needle in l)
    dst = EV / repo.replace("/", "__") / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / rel, dst)
    return {"file": rel, "line": n, "text": needle}

def cand(repo, verdict, rel, needle, delivers, reason, cached=False):
    root = (CACHE if cached else SNAP) / repo.replace("/", "__")
    lic, lf = licence(root)
    commit = (root / "COMMIT").read_text().strip() if not cached else subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    read(root, repo, lf, "Apache License" if lic == "Apache-2.0" else "Permission is hereby granted")
    return {"repo": repo, "commit": commit, "licence": lic, "licence_file": lf,
            "evidence": read(root, repo, rel, needle), "delivers": delivers, "verdict": verdict, "reason": reason}

R, A = "Rejected", "Adopt"
first = {}
also = {}
def row(i, f, *a):
    first[i] = f
    also[i] = list(a)

row("artifacts", cand("ether/etherpad", A, "src/node/db/API.ts", "exports.restoreRevision", "text pads with revisions and restore over an HTTP API", "Use as the text document editor behind an AURORA adapter. AURORA still writes the artifact model, sheets, decks, and media.", True),
    cand("suitenumerique/docs", R, "README.md", "These packages are licensed under GPL", "collaborative documents and slides", "A second text editor, and some of its features need GPL packages."),
    cand("nyblnet/bento", R, "CLAUDE.md", "are starting", "single-file slides; a spreadsheet and notes app are starting", "Files with no server side version store, and only slides are past the starting stage."))
NOTE = "A second policy engine would break the one safety gate."
row("autonomy", cand("openguardrails/openguardrails", R, "README.md", "Allow, deny or require one-time approval", "allow, deny, or ask rules for tool calls", NOTE, True),
    cand("NVIDIA/Nomos", R, "README.md", "the chairman assesses risk", "a model council that approves a command and signs it", NOTE + " No earned trust levels seen."),
    cand("aashish254/agentvault", R, "README.md", "A runtime permission firewall", "YAML rules and popup or phone approvals around an agent process", NOTE))
row("calendar", cand("natelindev/tsdav", A, "src/calendar.ts", "export const freeBusyQuery", "CalDAV calendar sync and free or busy queries as a library", "Use as the CalDAV client of the AURORA calendar service. Find a time, Outlook, and Google stay AURORA code.", True),
    cand("DouglasdeMoura/chroncal", R, "internal/caldav/freebusy.go", "func QueryFreeBusy", "a terminal calendar with CalDAV sync and free or busy", "A one person terminal program with its own database, not a service library."),
    cand("bergercookie/syncall", R, "README.md", "Generic <a href", "sync between Taskwarrior and calendar or task services", "Built around Taskwarrior, so it cannot hold the company calendar."))
row("fidelity", cand("americanexpress/jest-image-snapshot", R, "README.md", "expect(image).toMatchImageSnapshot();", "screenshot comparison inside Jest tests", "Needs Jest. reg-cli compares two folders of screenshots with any runner.", True),
    cand("reg-viz/reg-cli", A, "README.md", "visual regression testing CLI", "a command that compares screenshot folders and writes HTML, JSON, and JUnit reports", "Use as a test tool only, to compare client screenshots with the mockup. It ships nothing to users."),
    cand("Visual-Regression-Tracker/Visual-Regression-Tracker", R, "README.md", "changed ones wait for review", "a server with baselines and human review of differences", "A whole server to run for a check one command covers."))
row("inbox", cand("leeguooooo/mail-use", A, "README.md", "or another IMAP/SMTP mailbox", "IMAP and SMTP mail by CLI and MCP", "Use as the IMAP mail connector, with every send behind the gate. The merged inbox, Teams, Zoom, Webex, and Buzz stay AURORA code.", True),
    cand("fazlerocks/jevmail", R, "README.md", "gmail.readonly", "read only Gmail sorting", "Gmail only and cannot send."),
    cand("Rajat25022005/Intelligent-Mail-Assistant", R, "README.md", "triages Gmail inboxes", "a Gmail triage service with drafts", "Gmail only, and its sorting would duplicate the AURORA inbox agent."))
row("integrations", cand("Vexa-ai/vexa", A, "README.md", "A bot joins your Google Meet, Microsoft Teams, and Zoom calls", "meeting bots and live transcripts for Teams and Zoom", "Use for Teams and Zoom meeting bots only, pinned. Chat, mail, and Webex stay AURORA code. Its dependency licences are not yet scanned.", True),
    cand("microsoft/teams-sdk", R, "README.md", "The SDK code for each language are in individual repos", "documentation and a command line tool; the SDK code is elsewhere", "This repository holds no connector code to adopt."),
    cand("screenappai/meeting-bot", R, "src/app/zoom.ts", "router.post('/join'", "bots that join and record Teams, Zoom, and Meet", "Vexa covers the same calls and also transcribes."))
row("opcap", cand("callstack/agent-device", R, "README.md", "Open source device layer for AI coding agents", "control of apps on devices and simulators", "It drives devices and has no capability cards or coverage score.", True),
    cand("alfredfrancis/ai-chatbot-framework", R, "README.md", "App connections (MCP)", "a whole assistant with a sandbox per user and MCP apps", "A second assistant product, with no coverage score for app functions."),
    cand("jamesstringer90/appsandbox", R, "README.md", "virtual machines for Windows 11", "virtual machines on Windows and Mac hosts", "AURORA runs on a Linux server."))
# rows whose first candidate the matrix already rejected: the two best unread ones
also.update({
 "admincenter": [cand("ZerosAndOnesLLC/rIDM", R, "README.md", "multi-tenant Identity Management server", "an identity server with its own admin console", "It would replace Keycloak, and it is before version 1.0."),
                 cand("zexahq/better-auth-starter", R, "README.md", "Role-based Access Control", "a web starter with Admin and User roles", "It adds a second user store beside Keycloak.")],
 "desktops": [cand("LikhithSP/MacOS-Web-Simulator", R, "README.md", "Desktop Environment", "a browser imitation of a Mac desktop", "A demo with simulated files, not a shell over projects."),
              cand("shamisen-dev/gemini-mcp-hub", R, "README.md", "WinSta0", "a Windows tool server with a hidden desktop", "Windows only.")],
 "events": [cand("wyattjoh/claude-code-notification", R, "README.md", "desktop notifications as a Claude Code hook", "a desktop notification command", "Not usable inside the client."),
            cand("Laplace-bit/dsh-bell-notify", R, "README.md", "Web Audio", "tones for another agent tool, made with Web Audio", "A plugin for one other product.")],
 "operability": [cand("fdaneluzzi/voice-assist-improver", R, "README.md", "Home Assistant. It calls", "a voice fallback for Home Assistant", "Bound to Home Assistant."),
                 cand("sandraschi/resonite-mcp", R, "README.md", "social VR platform", "language control of one VR platform", "Bound to that platform.")],
 "scapes": [cand("championkazekagemold/wallpaper-engine-free", R, "README.md", "downloadable releases", "a download page for a Windows wallpaper program", "No theme engine in the source read."),
            cand("isshiki-works/wallpaper-engine-baker", R, "README.md", "Requires Windows 10/11", "a Windows tool that turns scenes into video", "Windows only, and it needs another paid product.")],
 "settings": [cand("thomaspoignant/go-feature-flag", R, "README.md", "self-hosted cloud native feature flag solution", "feature flags", "Flags are not scoped settings with locks, history, and undo."),
              cand("Ryware/nona-config", R, "README.md", "roll back by activating an earlier release", "settings and flags per environment with release rollback", "A second settings store, and its README shows environments, not per person scopes or locks.")],
 "workspace": [cand("SimplerDevelopment/SimplerDevelopment", R, "README.md", "platform for agencies and operators", "a business platform for agencies", "A different product, not a company workspace service."),
               cand("Simbaorz/zhizhi", R, "README.md", "arbitrary-depth organization tree", "a knowledge agent service with tenants", "It serves knowledge answers, not a renamable company workspace.")],
})
out = {i: {"first": first.get(i), "also": also.get(i, [])} for i in sorted(set(first) | set(also))}
(W / "change/spec/decisions.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print("rows", len(out), "first", len(first), "also", sum(len(v) for v in also.values()))
