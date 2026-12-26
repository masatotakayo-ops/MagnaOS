"""Write specs/<id>/design.md for every AURORA service and adapter the architecture names.
Usage: python3 tools/designs.py MASTER_DIR [OUT_DIR] (tools/gen.py calls it)     (interfaces are read from the master's code, not typed)"""
import ast, importlib, os, sys

M = os.path.abspath(sys.argv[1]); sys.path.insert(0, M)
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(M, "specs")
from aurora_contracts import adapters as A
from aurora_slice.mail import Mail
from aurora_slice.desk import Desk

# id | name | kind | arch phrase | features | code (files) | interfaces to build | data | failures (cause > behaviour > test) | loc estimate | run cost | depends
S = []
def d(i, name, kind, phrase, feats, code, build, data, fails, loc, run, deps, summary):
    S.append(dict(id=i, name=name, kind=kind, phrase=phrase, feats=feats.split(), code=code.split(), build=build,
                  data=data, fails=fails, loc=loc, run=run, deps=deps, summary=summary))

# ---- AURORA services
d("job","Job engine","service","A job is any piece of work AURORA does","activity flows","aurora_contracts/job.py aurora_slice/core.py",
 ["POST /jobs {text, desktop} -> job id","POST /jobs/{id}/approve, /deny, /cancel, /retry","GET /jobs?desktop=&state="],
 "Job (id, desktop, requester, agents, budget, trust, steps, evidence, result, state). Postgres table job plus one ledger entry per state change; rebuilt from the Ledger after a crash.",
 [("Process dies mid-effect","restore from Ledger state entries; read the component before resending"),("Two jobs on two desktops at once","one lock per job and serialized ledger appends; not proven yet (carried risk from G3)"),("Worker reports done without evidence","only the checker closes a job"),("Approve arrives twice","approval is single use")],
 700,"One process in the aurora container","gate ledger budgets decide","The one unit of work; only the checker marks it done.")
d("ledger","Work Ledger","service","### Work Ledger","ledger activity","aurora_slice/ledger.py aurora_slice/witness.py aurora_slice/verify.py aurora_slice/restore.py aurora_contracts/events.py",
 ["GET /ledger?after=seq","POST /ledger/verify","export: signed JSON lines","mirror to the Buzz relay audit log"],
 "Append-only hash chain of events and ledger.state entries, Ed25519 signed, with a head file; witness notes (count, head) on a second machine. Production key in the server key store, mode 0600 today.",
 [("Older signed head restored","witness refuses a head behind its count"),("ledger.key stolen","witness on another account; one invented entry still passes (open)"),("Disk full on append","the effect is refused: no record, no act"),("Torn last line after a crash","verify reports it; restore stops at the last valid entry")],
 300,"Disk grows with every state change; size per job not measured","job events","Signed record of who did what, with evidence.")
d("decide","Decide","service","### Decide","decide","aurora_contracts/gate.py aurora_slice/core.py",
 ["GET /decide?approver=","POST /decide/{item}/approve, /deny","react: thumbs up on a Buzz approval message","POST /decide/{item}/undo"],
 "Item (id, job, kind: hold, offer, budget, review, meeting; effect digest, evidence, approvers, expiry, undo window). Items are derived from Ledger entries.",
 [("Approver is the requester","refused by may_approve for held effects"),("Payload changes after approval","approval is bound to the digest of the exact bytes"),("Item never answered","stays held; nothing is sent"),("Reaction from a stranger","signature and clearance checked before it resolves")],
 600,"Part of the aurora process","gate job events groups","One queue of everything waiting on a person.")
d("autonomy","Earned autonomy","service","### Earned autonomy","autonomy agents","aurora_contracts/job.py",
 ["GET /agents/{id}/trust","PUT /agents/{id}/trust (owner only)","hook: next_trust after each verify"],
 "Trust level per agent and per routine (propose, review, report) and a counter of verified jobs with no correction.",
 [("Checker passes a wrong result","a later revert drops one level"),("Counter lost in a restart","recomputed from the Ledger"),("Agent asks to raise its own level","refused: only a person with the role")],
 250,"Negligible: a table per agent","ledger job","Trust rises only with a verified record.")
d("budgets","Budget Economy","service","### Budget Economy","budgets","aurora_contracts/job.py aurora_slice/core.py",
 ["GET /budgets?desktop=","PUT /budgets/{desktop|agent|job}","POST /budgets/{job}/raise -> stopped job continues","read AgentVerse GET /api/usage/export.csv"],
 "Limit and spend per job, agent, and desktop in money and model requests; spend entries in the Ledger with a reference so a retry is not charged twice.",
 [("Cost unknown before the run","today a flat mock number; a real price needs the model gate"),("Raise does not restart the job","the follow-up named at G3; test below"),("Spend from another engine missed","reconcile with the AgentVerse usage export"),("Daily limit hit","new turns stop until midnight unless raised")],
 350,"Negligible","job ledger decide models","Budget per job, agent, and desktop, with a warning at 80 percent.")
d("gate","Safety gate","service","### The safety gate","safety gate","aurora_contracts/gate.py aurora_contracts/permissions.py aurora_contracts/front.py aurora_slice/egress.py",
 ["pass_through(principal, op, args, effect, desktop) -> allow, or raise Held or Refused","POST /gate/check for desktop agents","policy rules: PUT /policies"],
 "Policy rules, clearances, single-use approvals keyed by the digest of op and args.",
 [("Gate process down","callers cannot act: adapters call the gate in process"),("Screening model errors","NeMo adapter counts only True as pass"),("Hover misses a risk (9 of 32 caught alone)","Hover may only make the verdict stricter"),("Component exposes an API without authorization","network policy: only the front reaches it")],
 800,"In process; no extra memory measured","identity nemo hover","One check before every effect.")
d("operability","Operability layer","service","### Operability layer","operability opcap store mcp","",
 ["POST /apps/{id}/map -> capability card","GET /apps/{id}/card","POST /apps/{id}/test -> coverage score","MCP server: one tool per card action"],
 "Capability card per app and version (function, route, risk, undoable, test phrase, last result). Postgres JSON column.",
 [("App update breaks a function","rerun the card tests on each version; drop the Fully operable mark"),("App has no API","screen worker fills the gap; score shows which part"),("Exploration clicks something destructive","sealed sandbox with no real data"),("Card claims 100 percent with untested functions","score counts only passed tests")],
 2500,"Needs a sandbox per mapping run; GPU and KVM not available here","noca openshell agentverse gate","Map, test, and score every app before AURORA operates it.")
d("evolve","Evolve","service","### Evolve","evolve","",
 ["POST /evolve/scan","GET /evolve/offers","POST /evolve/offers/{id}/accept (admin)","rollback to the prior version"],
 "Repeated-job fingerprints, offers, locked held-out tests, version history of skills and prompts.",
 [("New version scores better by luck","require held-out, replay, and safety graders together"),("Test set leaks into the prompt","test set readable only by the grader"),("Accepted change regresses in use","one step rollback"),("Offer built on private data","offer inherits the highest classification of its sources")],
 1500,"Runs off hours on the model server; model time not measured","ledger autonomy models decide","Propose routines and better skills under locked scores.")
d("ask","Ask","service","Ask as one place to reach all of them","ask voice languages","aurora_contracts/ask.py aurora_slice/core.py",
 ["POST /ask {text, desktop} -> reply or job","stream of steps over the event feed","voice: LiveKit agent posts the transcript to /ask"],
 "Conversation turns per person and desktop; the closed list of setting intents.",
 [("Text not understood","nothing changes and the reply says so"),("Model returns an unlisted setting","the settings contract refuses it"),("Instruction hidden in a quoted document","treated as data; holds still apply"),("Model server down","the grammar floor still answers settings; other asks are queued")],
 900,"Model memory dominates; a local 9B model ran about 57 tokens per second on the owner's M4 Max","job settings engines","One place to ask for anything.")
d("engines","AURORA engine and model gate","service","A seventh engine","engines models","aurora_slice/worker_answer.py",
 ["POST /v1/chat/completions (model gate, OpenAI shape)","MODEL_URL setting: stand-in here, Ollama on the Mac, server model later","per desktop: cloud allowed for unclassified only"],
 "Model list, per-desktop routing, keys held by the server and added by the gate.",
 [("Cloud model asked for classified text","refused before the request leaves"),("Model server slow or down","job waits; the person sees it"),("Air-gapped on","only local hosts reachable (egress fence)"),("Key shows in a prompt or log","keys are added at the gate and never returned")],
 500,"Server model needs a GPU; not measured here","gate budgets airgap","The company's own model behind one gate.")
d("desktops","Workspace and desktops","service","Desktops (Plant, Finance, Personal)","workspace desktops projects personal","aurora_contracts/permissions.py",
 ["GET /workspace","PUT /workspace/name","POST /desktops from a template","GET /desktops/{id}/projects (AgentVerse projects)"],
 "Workspace name and domain (one setting); desktop records with apps, agents, groups, and windows; project to desktop mapping.",
 [("Project belongs to no desktop","hidden from everyone but the owner"),("Rename while links exist","addresses follow one setting; old links expire"),("Member of one desktop reads another","permission check denies by default"),("AgentVerse unreachable","desktop list shows, project actions fail with the reason")],
 600,"Part of the aurora process; an AgentVerse container per project","agentverse settings identity","One workspace named after the company, divided into desktops.")
d("teach","Teach by showing","service","Teach by showing records","teach flows","",
 ["record.start, record.step, record.stop from the desktop agent","POST /routines {from recording}","POST /routines/{id}/replay-check in a sealed sandbox","schedule: AgentVerse routines API"],
 "Recording (buttons pressed and what was on screen, never password fields), routine steps, replay result.",
 [("Screen differs at replay","routine stays unapproved and names the step"),("Recording holds a secret","password fields are not read; redact before storing"),("Replay has a real effect","sandbox with no live accounts"),("Scheduled run while offline","skipped and reported")],
 1200,"A NOCA sandbox per replay (not run here)","freefall noca autonomy","Record a task once, check it, then run it as a routine.")
d("inbox","Inbox and Calendar","service","### Inbox and Calendar","inbox calendar channels","",
 ["GET /inbox?bucket=","POST /inbox/{id}/reply (held)","GET /calendar/find-time","sync jobs per connector"],
 "Message index with source, bucket, and a pointer to the original; calendar events mirrored both directions with a sync token.",
 [("Provider rate limit","back off and keep the cursor"),("Same event edited on both sides","newer edit wins and the loser is kept in history"),("Token revoked","connector marked broken; admin told"),("Email text gives instructions","third gate question; sends stay held")],
 1800,"Small service; storage grows with mail","outlook gmail teams zoom webex decide","One list of messages and one calendar.")
d("artifacts","Artifacts and classification","service","Classification follows data","artifacts files","aurora_contracts/permissions.py aurora_contracts/adapters/agentverse.py",
 ["GET /artifacts?q=","POST /artifacts/{id}/versions","POST /artifacts/{id}/share","GET /artifacts/{id}/lineage"],
 "Artifact record with project, git commit, storage key, class (highest of its sources), sharing.",
 [("Dangling symlink writes outside the project","safe_path refuses it"),("Summary of confidential text written to an open group","classify_output keeps the highest class"),("External share without policy","refused; off by default"),("Large file upload stops half way","commit the record only after storage confirms")],
 900,"Disk per project","agentverse gate ledger","Every piece of work, versioned, with its origin and class.")
d("search","Search","service","One index for messages","search","",
 ["GET /search?q= (results filtered by the asker's clearance)","index feed from Ledger, Buzz, and artifacts"],
 "Postgres full text index with class and desktop on every row; Buzz search for messages.",
 [("Result leaks above clearance","filter in the query, not after"),("Index lags","show the age of the index"),("Deleted item still found","tombstones applied before serving"),("Legal hold item purged","retention job skips held items")],
 500,"Index size not measured","artifacts groups compliance","One search that returns only what the asker may see.")
d("compliance","Compliance","service","Retention per type","compliance","",
 ["PUT /retention/{type}","POST /holds","POST /ediscovery/export","GET /audit/export"],
 "Retention rules, legal holds, export manifests with hashes.",
 [("Purge deletes held data","hold check inside the delete transaction"),("Export tampered in transit","signed manifest"),("Recording without consent","meeting cannot record until everyone is told"),("Audit log gap","Ledger verify fails and the export says so")],
 800,"Disk for exports","ledger search artifacts","Retention, holds, search, and export.")
d("settings","Settings service","service","### One Settings app","settings languages scapes widgets","aurora_contracts/settings.py aurora_contracts/data/settings.json",
 ["GET /settings?q=","PUT /settings/{key}","POST /settings/{key}/lock","POST /settings/undo/{n}"],
 "Key, scope, type, default, who may change, lock; values held by an adopted part are read from it and never copied.",
 [("Owning part rejects the write","nothing recorded as changed; error shown"),("Part changed behind our back","value is read through, so the screen shows the truth"),("Admin lock then a user write","refused; locked value wins"),("Undo after a later change","undoable refuses it")],
 600,"Part of the aurora process","ledger keycloak agentverse","Every setting in one place, changed by clicking or asking.")
d("admincenter","Admin center","service","### Admin center","admincenter people orgchart","",
 ["GET /admin/people, POST /admin/people (through Keycloak)","PUT /admin/roles matrix","PUT /admin/policies","GET /admin/audit"],
 "No own user store: people and groups stay in Keycloak; role matrix and desktop policies in Postgres.",
 [("Last owner removed","refused"),("Keycloak down","read from the last sync, no writes"),("Delegated admin acts outside their desktop","denied by scope"),("Offboarded person keeps a live token","sign out call plus short token life")],
 1500,"Web pages served by the aurora process","keycloak settings ledger","One console for people, roles, agents, and policy.")
d("wizard","First-run wizard","service","### First-run wizard","setup","",
 ["GET /setup/state","PUT /setup/step/{n}","POST /setup/finish -> writes through settings, emits setup.done"],
 "Draft answers per step; nothing is applied until finish.",
 [("Browser closed mid-setup","resume at the saved step"),("Server check fails","step stays open and names the fix"),("Finish half applied","each write is recorded; finish can be rerun safely"),("Someone else opens the wizard first","one-time setup token printed on the server console")],
 900,"One time","settings keycloak desktops","Set up a workspace in 15 steps, or 14 for one person.")
d("identity","Identity front door and directory","service","## Identity and directory","identity people","aurora_contracts/identity.py aurora_contracts/front.py",
 ["authenticate(token, pinned keys, issuer, audience) -> Principal","POST /identity/agents (agent key)","directory sync job: Keycloak groups to desktops, roles, clearances"],
 "Pinned JWKS thumbprints, person to Buzz key map, group mapping rules.",
 [("Signing key rotates","new thumbprint pinned by an admin; old tokens expire"),("Token with a wrong audience","refused"),("Keycloak down","no new sign-ins; existing tokens until expiry"),("Guest past end date","mapping removes access")],
 500,"Keycloak container image 751 MB (measured with docker images)","keycloak buzz","One sign-in; a signing key for every person and agent.")
d("passwords","Passwords and Access","service","Passwords and Access","passwords","",
 ["POST /secrets (write only)","the gate adds a secret to an outgoing request","POST /secrets/{id}/revoke"],
 "Secrets encrypted with a server key; use log without values.",
 [("Secret echoed by a component error","redact outbound error text"),("Server key lost","secrets must be entered again; stated in backup docs"),("Agent asks to read a secret","no read call exists"),("Revoked secret still cached","cache none")],
 400,"Negligible","gate ledger","Agents use keys they never see.")
d("devicebridge","Desktop agent service (Device Bridge)","service","How Freefall is wrapped","deskagent devices","aurora_contracts/adapters/freefall.py aurora_contracts/adapters/skyfall.py",
 ["POST /devices/enroll","device opens an outbound stream; receives one step","POST /devices/{id}/step result","Esc twice and mouse move pause on the device"],
 "Device record (person, key, platform), step log.",
 [("Device sleeps mid-step","step expires; never replayed blindly"),("Stolen device","revoke its key"),("Screen shows instructions","gate sees one step at a time and holds sends"),("Old macOS (Skyfall needs 27)","fall back to Freefall or say so")],
 1200,"Small server part; the model runs on the device for Skyfall","freefall skyfall gate","Reach the user's own laptop, one approved step at a time.")
d("events","Event feed and interface","service","### The event contract","events fidelity scapes","aurora_contracts/events.py aurora_slice/server.py",
 ["GET /events stream (server-sent events) from the Ledger feed","GET / the Design Master screens plus bridge.js"],
 "No own data: the closed event catalog in aurora_contracts/data/events.json.",
 [("Unknown event type","BadEvent; not sent"),("Client reconnects","resume from the last seq"),("Event for a desktop the viewer cannot see","filtered by the principal"),("Restyle drifts from the mockup","screen captures compared before release")],
 3000,"Static files plus one stream per client","ledger identity tauri","The interface plays exactly what the engine emits.")
d("airgap","Air-gapped mode","service","### Air-gapped mode","airgap network","aurora_slice/egress.py",
 ["PUT /settings/sys.airgap","POST /bundles (signed offline bundle) with fingerprint check"],
 "Mode flag, bundle manifests and hashes.",
 [("Process tries an outside host","refused and recorded by the audit hook"),("Child process not covered by the hook","network policy on the host must block it"),("Bad bundle","refused on fingerprint mismatch"),("Teams connector running","paused when the mode turns on")],
 400,"Negligible","settings ledger","Run with no internet connection.")
d("operations","Updates, backups, and network","service","| ZFS snapshots and a restic repository","updates backups network","",
 ["POST /updates/check and apply (AgentVerse update path)","POST /backups/run, /restore (restic)","Tailscale or Headscale setup in the wizard"],
 "Package versions and signatures, snapshot list, restic repository on the server.",
 [("New version does not come up","automatic rollback"),("Backup never restored","scheduled restore test"),("Restic password lost","shown once at setup; stated as unrecoverable"),("Headscale unproven","listed as candidate; verify before the air-gapped release")],
 500,"Disk for snapshots; not measured","agentverse wizard","Use AgentVerse's updates and backups for the AURORA services too.")

# ---- adapters
def a(i, name, cls, phrase, feats, code, data, fails, loc, run, standin, summary, build=()):
    S.append(dict(id="adapter-"+i, name=name+" adapter", kind="adapter", cls=cls, phrase=phrase, feats=feats.split(), code=code.split(), build=list(build),
                  data=data, fails=fails, loc=loc, run=run, deps="gate ledger", summary=summary, standin=standin))
K="aurora_contracts/adapters/"
a("agentverse","AgentVerse",A.AgentVerse,"AURORA talks to AgentVerse only through cloudd","projects files terminal vscode engines store",K+"agentverse.py",
 "None of its own; reads projects, grants, and files.",[("cloudd has no authorization","deny-by-default front in front of it; network reaches it only through AURORA"),("Symlink escapes the project","safe_path"),("Published release lacks routes","build from the pinned commit"),("Terminal and VS Code streams","not in the closed list yet: to add, with the same gate")],
 400,"Needs Linux with KVM and Incus: not run here","stand-in: mock_cloudd in tests","Projects, engines, routines, and store through cloudd's public API.")
a("noca","NOCA",A.Noca,"How NOCA is wrapped","workers wall",K+"noca.py","Task id to job id map.",[("Pause happens before tool calls, not effects","worker drafts; AURORA sends the approved bytes"),("Command line exits non-zero","job fails with the message"),("Event file half written","read complete lines only"),("GPL archives at install","fetched at install, not bundled; legal review")],
 250,"Sealed desktops need KVM and a GPU: not run here","stand-in: MockNoca (aurora_slice/mocks.py) and the ticket worker","Drive screen workers by NOCA's own command line.")
a("openshell","OpenShell",A.OpenShell,"NVIDIA NOCA agent and OpenShell sandboxes","workers gate",K+"openshell.py","Sandbox name to job id.",[("Egress not denied by default","set an explicit deny policy; not yet proven"),("Sandbox left running","stop on job end and on restart"),("Gateway down","worker jobs wait"),("Exec output huge","cap and truncate")],
 150,"Container per sandbox: not run here","stand-in: none; calls are not made in the slice","Sandboxes over the published gRPC service.")
a("freefall","Freefall",A.Freefall,"How Freefall is wrapped","deskagent",K+"freefall.py","None.",[("Goal-level tools would hide steps","run_task and set_mode are deliberately absent"),("MCP server not running","job says the device is unreachable"),("User moves the mouse","Freefall pauses; job held"),("Password field in view","never read")],
 100,"Runs on the user's machine","stand-in: none in the slice","One visible desktop step per gate decision.")
a("skyfall","Skyfall",A.Skyfall,"### Skyfall, the offline desktop agent","deskagent airgap",K+"skyfall.py","None.",[("macOS older than 27","does not start; say so and use Freefall"),("Model file fingerprint wrong","Skyfall refuses it"),("Permission dialog waits","job held until a real click"),("Nightly runtime changes","pin the version")],
 80,"Mac only: did not run on the owner's macOS 26.3","stand-in: none; source only","The offline Mac desktop agent through its 9 MCP tools.")
a("hover","Hover guard",A.Hover,"The questions come from Hover","safety",K+"hover.py","None.",[("Keyword rules miss 23 of 32 risky actions","never releases a hold"),("Judge errors","treated as hold"),("Long input","bounded before judging"),("Upstream rules change","pinned version; rerun the 32 cases")],
 40,"In process","stand-in: none; code is lifted","Hover's check, only able to make the gate stricter.")
a("nemo","NeMo Guardrails",None,"NeMo Guardrails (shipped with NOCA) screens inputs","safety",K+"nemo.py","Rail configuration.",[("Rail raises","blocks"),("Anything but True","blocks"),("Model for the rail missing","blocks and tells the admin"),("Slow screening","timeout counts as block")],
 40,"Needs a model for most rails: not run here","stand-in: a rail callable in tests","Screen input text before it reaches an agent.",["screen(text, rail) -> only True passes"])
a("buzz","Buzz",A.Buzz,"### Buzz: the team layer","groups people search channels activity",K+"buzz.py","Place records (channel, label) in the workspace.",[("Group type refuses agents","agents join channels as bot members"),("Direct message cap of 9 including caller","plan_group splits"),("Relay down","sends stay held and are retried with the same bytes; the read-back prevents doubles"),("Classification not built in Buzz","AURORA enforces the label")],
 350,"Image aurora/buzz:82f5941 plus Postgres and Redis 7.2; memory not measured","stand-in: MockBuzz (aurora_slice/mocks.py)","People, groups, messages, and audit through signed events.")
a("livekit","LiveKit",A.LiveKit,"### Meetings: LiveKit","meetings voice",K+"livekit.py "+K+"livekit_agents.py","Room to desktop and class.",[("Hidden participant requested","refused"),("Server down","meetings fail with the reason"),("Recording without consent","egress starts only after the notice"),("Local inference package present","check_packages refuses it")],
 200,"Image livekit/livekit-server:v1.14.1, 153 MB (measured)","stand-in: none in the slice","Meetings and visible agent participants.")
a("keycloak","Keycloak",A.Keycloak,"Keycloak (Apache 2.0) runs in each workspace","identity admincenter",K+"keycloak.py","None; Keycloak is the store.",[("Admin token expired","fetch again once"),("User already exists","return the existing id"),("Sync partial","cursor kept; rerun"),("API differs by version","pinned at 26.8.4")],
 150,"Image quay.io/keycloak/keycloak:26.8.4, 751 MB (measured)","stand-in: MockRealm (aurora_slice/mocks.py)","People and groups through the Admin REST API.")
a("tauri","Tauri",A.Tauri,"packaged in Tauri","widgets devices",K+"tauri.py","None.",[("Webview asks for shell or files","capability not granted"),("Remote content injected","content security policy (Mac finding)"),("Offline fonts missing","bundle them (Mac finding)"),("Old app, new server","version check on connect")],
 300,"Desktop binary; built on the owner's Mac","stand-in: the browser","The desktop shell with a small command list.")
a("mail","Mail",Mail,"the Mail and Orders task","inbox","aurora_slice/mail.py","None.",[("Server refuses","job fails; nothing marked sent"),("Timeout after send","read the sent folder before any resend"),("Body differs from approved","digest mismatch blocks"),("Bad recipient","refused by validate, to be written")],
 200,"Small","stand-in: mock transport","Send the approved bytes as mail.")
a("desk","Desk tools",Desk,"All of them act only through the safety gate","files safety","aurora_slice/desk.py aurora_slice/hands.py","Files inside the job's project folder.",[("Path leaves the project","refused or held as outside_write"),("Jail unavailable","code does not run"),("Payment requested by a worker","held or refused"),("Huge output","capped")],
 150,"In process","stand-in: MockHands","The effects a worker's hands can ask for.")
a("teams","Microsoft Teams",None,"| Microsoft Teams","integrations channels inbox","","OAuth tokens in Passwords and Access; sync cursors.",[("Consent not granted","connector off with the missing scope named"),("Graph throttles","honor Retry-After"),("Classified text posted out","refused by the class check"),("Air-gapped","paused")],
 900,"Cloud only: not run here","stand-in: to write, recorded responses","Teams through Microsoft Graph and Teams bots.",["list_messages (read)","post (send, held)","list_meetings (read)","get_transcript (read)","presence (read)"])
a("zoom","Zoom",None,"Meetings, recordings, transcripts, and Team Chat","integrations meetings","","OAuth tokens; cursors.",[("Token expired","refresh once, then mark broken"),("Meeting SDK needs approval","record it as blocked"),("Webhook forged","verify the signature"),("Air-gapped","paused")],
 700,"Cloud only: not run here","stand-in: to write","Zoom through its official interfaces.",["list_meetings (read)","get_recording (read)","get_transcript (read)","chat_post (send, held)","join_as_notetaker (write)"])
a("webex","Cisco Webex",None,"| Cisco Webex","integrations meetings","","OAuth tokens; cursors.",[("Scope missing","name it"),("Rate limit","back off"),("Webhook forged","verify the signature"),("Air-gapped","paused")],
 700,"Cloud only: not run here","stand-in: to write","Webex through its official interfaces.",["list_messages (read)","post (send, held)","list_meetings (read)","get_transcript (read)"])
a("outlook","Outlook and Entra",None,"Outlook, Gmail, Teams","inbox calendar identity","","OAuth tokens; delta links.",[("Delta link expired","full resync"),("Send refused by policy","show reason"),("Token revoked","mark broken"),("Air-gapped","paused")],
 600,"Cloud only: not run here","stand-in: to write","Outlook mail and calendar through Microsoft Graph.",["list_mail (read)","send_mail (send, held)","list_events (read)","write_event (outside_write, held)"])
a("gmail","Gmail and Google Calendar",None,"Google in both directions","inbox calendar identity","","OAuth tokens; history id.",[("History id too old","full resync"),("Quota","back off"),("Token revoked","mark broken"),("Air-gapped","paused")],
 600,"Cloud only: not run here","stand-in: to write","Gmail and Google Calendar through Google APIs.",["list_mail (read)","send_mail (send, held)","list_events (read)","write_event (outside_write, held)"])

def symbols(path):
    out=[]
    src=open(os.path.join(M,path)).read()
    if not path.endswith(".py"): return out
    for n in ast.parse(src).body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and not n.name.startswith("_"):
            if isinstance(n,ast.FunctionDef):
                out.append((n.name,"(%s)"%", ".join(x.arg for x in n.args.args),n.lineno))
            else:
                ms=[m.name for m in n.body if isinstance(m,ast.FunctionDef) and not m.name.startswith("_")]
                out.append((n.name," methods: "+", ".join(ms) if ms else "",n.lineno))
    return out

TESTS={f: open(os.path.join(M,"tests",f)).read() for f in os.listdir(os.path.join(M,"tests")) if f.startswith("test_") and f.endswith(".py")}
def tests_for(s):
    mods=[os.path.basename(c)[:-3] for c in s["code"] if c.endswith(".py")]
    hit=[]
    for f,src in sorted(TESTS.items()):
        names=set()
        for n in ast.walk(ast.parse(src)):
            if isinstance(n,ast.ImportFrom): names|={(n.module or "").split(".")[-1]}|{x.name for x in n.names}
            if isinstance(n,ast.Import): names|={x.name.split(".")[-1] for x in n.names}
        cls=s.get("cls")
        if set(mods)&names or (cls and cls.__name__ in names): hit.append(f)
    return hit

for s in S:
    iface=[]
    cls=s.get("cls")
    if cls:
        iface+=["### Built (closed operation list, read from the class)","","| Operation | Effect | Asked as | Required | Optional |","|---|---|---|---|---|"]
        iface+=["| %s | %s | %s | %s | %s |"%(o.name,o.effect,o.ask,", ".join(o.params) or "none",", ".join(o.optional) or "none") for o in cls.ops]; iface.append("")
    code=[(c,symbols(c)) for c in s["code"]]
    if code:
        iface+=["### Built (functions and classes in the master)",""]
        for c,sy in code:
            iface+=["- `%s:%d` `%s`%s"%(c,line,n,sig) for n,sig,line in sy] or ["- `%s` (data file)"%c]
        iface.append("")
    if s["build"]:
        iface+=["### To build (proposed, not written yet)",""]+["- "+x for x in s["build"]]+[""]
    t=tests_for(s)
    have="; ".join("`tests/%s`"%x for x in t) if t else "none yet"
    new="\n".join("| %d | Inject: %s | %s | to write or confirm |"%(n,c,b) for n,(c,b) in enumerate(s["fails"],1))
    status="built in part: contract code exists" if s["code"] else "not built"
    deps=s["deps"].split()
    text=f"""# Implementation Plan: {s['name']}

**Kind**: {s['kind']} | **Date**: 2026-12-26 | **Status**: {status} | **Features**: {', '.join(s['feats'])}

**Architecture**: "{s['phrase'].lstrip('#| ')}"

## Summary

{s['summary']}

## Technical Context

**Language/Version**: Python 3, standard library, for AURORA code; adopted parts keep their own

**Primary Dependencies**: {', '.join(deps)}

**Storage**: see Data

**Testing**: pytest; smoke test against the staging stack

**Target Platform**: Linux server; Docker staging on the owner's Mac and in the cloud through G5

**Project Type**: {s['kind']} outside the adopted parts

**Constraints**: no fork of an adopted core; data stays on the server; every effect passes the gate

**Scale/Scope**: one workspace

## Constitution Check

- Operable by asking: {'each built operation lists how a person asks for it' if s.get('cls') else 'each proposed interface needs an Ask phrase before release (to write)'}.
- Adopt first: {'only the listed operations of the adopted part are called' if s['kind']=='adapter' else 'no adopted part provides this whole service'}.
- One safety gate: effects pass the gate before the component sees them.
- Test first: the rows marked to write or confirm are written before the code.

## Interfaces

{os.linesep.join(iface)}
## Data

{s['data']}

## Failure Modes

| # | Failure | Behaviour |
|---|---|---|
{os.linesep.join('| %d | %s | %s |'%(n,c,b) for n,(c,b) in enumerate(s['fails'],1))}

## Cost

- Build: about {s['loc']} lines of new production code (estimate by judgment, not measured)
- Run: {s['run']}
- Money: no licence fee for AURORA's own code; adopted parts per bench licence review

## Test Plan

Existing tests that import this code: {have}

| Failure | Check | Passes when | Status |
|---|---|---|---|
{new}

{('## Stand-in'+chr(10)+chr(10)+s['standin'].replace('stand-in: ','')+chr(10)) if s.get('standin') else ''}
## Project Structure

{os.linesep.join('- `%s`'%c for c in s['code']) if s['code'] else '- `aurora/services/%s/` (to create)'%s['id']}

## Complexity Tracking

No constitution violation to justify.
"""
    os.makedirs(os.path.join(OUT,s["id"]),exist_ok=True)
    open(os.path.join(OUT,s["id"],"design.md"),"w").write(text)
open(os.path.join(OUT,"DESIGNS.txt"),"w").write("\n".join("%s|%s|%s"%(s["id"],s["kind"],s["phrase"]) for s in S)+"\n")
print(len(S),"designs:",sum(s["kind"]=="service" for s in S),"services",sum(s["kind"]=="adapter" for s in S),"adapters")
