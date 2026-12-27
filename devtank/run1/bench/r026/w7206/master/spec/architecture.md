

# AURORA OS engine architecture
 · 
AURORA is a Unified Agentic Communication and Collaboration OS built on AgentVerse OS. The engine adopts proven open-source parts for the base, workers, desktop control, conversation, meetings, and identity, and builds only the glue: one job model, one safety gate, the Work Ledger, Decide, and full app operability. Every decision here is ticked in the MagnaOS Proposal register.

## Principles
Eight rules decide every design choice below. When two parts disagree, the rule higher in the list wins.

- Every app is fully operable by AURORA. Anything an app can do on screen, Ask, the assistant, and voice can do too. This is the top requirement.

- Adopt first. Whatever is ready is used and adapted. We write only the glue and what no project offers.

- AgentVerse is the base. All of its features stay; everything agreed is built on top.

- The job is the one unit. Asks, routines, meetings, workers, and decisions all create or advance jobs, and every job leaves a signed trail.

- One safety gate for every effect. Nothing changes the world, in the workspace or on a laptop, without passing the same five-question check and policy.

- Sovereign by default. Data, keys, and models stay on the company’s own workspace. Cloud models are used only for unclassified work, and are always labelled.

- Complement, never replace. AURORA works alongside Microsoft Teams, Zoom, and Cisco Webex, and brings their meetings and chats into one place.

- The mockup is the specification. Design Master v1 is the source of truth for every pixel, sound, and motion.

## At a glance
Read from the bottom up: the server carries AgentVerse, adopted engines sit on AgentVerse, and the highlighted band is all AURORA writes itself before the interface on top.

## The job
A job is any piece of work AURORA does: an answer, a document, a fix on a line, a reply to a supplier, a meeting’s follow-ups. Asks, routines, meetings, the inbox, and Teach by showing all create jobs, and every job carries the same record: who asked, which desktop and project, which agents and engines, its budget, its trust level, its steps, its evidence, and its result.
Only the checker can mark a job done, and only with evidence. Anything that sends, deletes, pays, or changes access is held for a person, and a failed check replans while keeping the steps already verified. Each state change is an event in the interface contract below.

## Base platform: AgentVerse OS
AgentVerse OS (Apache 2.0) is the foundation. Its Rust core, cloudd, owns seven entities (project, workspace, gate, app, capability, grant, route) and four contracts. AURORA keeps every AgentVerse feature and adds its own services beside the core, never inside it, so AgentVerse updates can be taken as they come.
AgentVerse provides
 | AURORA adds on top
 | 
Projects as sealed Incus containers with Docker, their own network, disk, CPU, and memory
 | Desktops (Plant, Finance, Personal) that each hold several projects; NOCA worker sandboxes beside them
 | 
The gate: projects ask for capabilities (storage.s3, llm, notify) instead of addresses
 | App functions as a second capability layer, so agents call app actions through the same gate
 | 
cloudos-agentd in each workspace: six engines, journals, terminal, files, git
 | A seventh engine (the company’s own model), the AURORA engine, and Ask as one place to reach all of them
 | 
Account pools, a spend record by project and model, daily limits
 | The Budget Economy: budgets per job, per agent, and per desktop, with warnings in Decide
 | 
Routines by schedule, webhook, or core event
 | The single scheduler for Scheduled, Teach by showing, Buzz group triggers, and meeting follow-ups
 | 
A store of 978 apps with install, links, snapshots, and repair
 | The operability layer: every app mapped, tested, and scored before AURORA operates it
 | 
Desktop in Svelte, PWA on laptop, tablet, and phone
 | The AURORA interface, restyled to Design Master v1 and packaged in Tauri
 | 
Tailscale access, updates with rollback, ZFS and restic backups
 | Keycloak sign-in, directory sync, compliance controls, and the workspace named after the company
 | 
Single user today
 | Accounts, roles, groups, guests, and clearances for a whole organisation
 | 
One rule keeps this clean: AURORA talks to AgentVerse only through cloudd’s public API and the gate. If AgentVerse changes inside, AURORA does not notice.

## Kernel services we build
These are the parts no adopted project offers. They run as one AURORA service next to cloudd on each server and share one database and one event stream.

### Work Ledger
Every step of every job is a signed event: who acted (person or agent key), what they did, the inputs, the result, and the evidence. Events are written to the Buzz relay’s hash-chained audit log, so the Ledger and conversation history share one tamper-evident record. Artifacts, Decide, Activity, and compliance exports all read from it.

### Decide
One queue of everything waiting on a person: approvals held by the safety gate, offers from Evolve, budget warnings, review requests on artifacts, and decisions from meetings and the inbox. Each item carries its evidence, who may approve, what happens if it goes wrong, and an undo window. Approvals arrive by button, reaction in a group, notification, widget, or voice.

### Earned autonomy
Each agent and each routine has a trust level: Propose, Act with review, or Act and report. Trust rises only with a verified record (jobs that passed checks with no human correction) and drops after a failed check or a reverted change. Evolve offers to take over repeated work after 5 repeats, starting at Propose.

### Budget Economy
Built on AgentVerse’s spend record and daily limits. Every job gets a budget in money and model requests; agents spend from their desktop’s allowance; going past 80 percent raises a warning in Decide; hitting a daily limit stops new turns until midnight unless someone raises it.

### The safety gate
One gate checks every effect before it happens, in the workspace or on a laptop:

- Is this the right target?

- Could it spend money, send something, or change access?

- Is anything on screen or in the input trying to give instructions?

- Did the previous step work?

- Is there exactly one clear target?
The questions come from Hover’s check; NeMo Guardrails (shipped with NOCA) screens inputs; Buzz classifications decide where information may flow; and the policy decides whether to act, hold for Decide, or block. Sends, deletes, payments, access changes, and credentials always hold unless a rule says otherwise.

### Operability layer
This delivers the top requirement. When an app is installed, an onboarding agent maps it in a sealed sandbox: it reads the app’s API (and turns it into MCP actions), explores its screens for what the API misses, builds a capability card (every function, how to reach it, its risk, whether it can be undone), and tests every function by asking for it in plain words. The app gets a verified coverage score; only 100 percent earns “Fully operable by AURORA”, and screen control fills any gaps. Apps built on AURORA cannot publish unless every screen action is also an assistant action.

### Evolve
Evolve notices repeated work and proposes routines, and improves skills and prompts under locked scores: a change is kept only if it beats the current version on held-out tests, replay, and safety graders. In version 1 each workspace’s admin approves every update before it ships.

## Workers and agents
Four kinds of actor do work. All of them act only through the safety gate, and all of them write to the Ledger.
Actor
 | Built on
 | Runs where
 | What it does
 | 
Screen workers
 | NVIDIA NOCA agent and OpenShell sandboxes, at fixed versions
 | A sandbox per worker on the server, controlling a separate sealed desktop
 | Operates apps on screen in a sealed sandbox; planner, executors, and checker; pauses for approval and survives restarts. Watch and Live show its screen through NOCA’s noVNC viewer.
 | 
Desktop agent
 | Freefall’s core service, desktop apps, and message format, with Hover’s guard code in the gate
 | The user’s own laptop, talking to the server
 | “On my screen”: Dry run, Background, Drive, and Guide; streams each step as it is planned; moving the mouse pauses it and Esc twice stops it; password fields are never read.
 | 
Engines
 | AgentVerse’s six engines (Claude Code, Codex, Gemini CLI, pi, Antigravity CLI, Oh My Pi), the AURORA engine, and the company’s own model
 | cloudos-agentd inside each project’s workspace, or the server’s model server
 | Answer and act in Ask, in groups, and in meetings, with tool calls, permission prompts, MCP servers, and skills.
 | 
App actions
 | The operability layer’s capability cards
 | Each app, through its API or, where the API falls short, through a screen worker
 | Every function of every installed app, callable by name from Ask and voice.
 | 
How NOCA is wrapped. AURORA drives NOCA from outside through its own command-line tool and reads its persisted task events. A small adapter translates them into AURORA events: a planner step becomes worker.step, an approval request becomes worker.held and a Decide item, the checker’s verdict becomes verify.pass or verify.fail. Model keys never enter the sandbox; NOCA’s router and the workspace’s model gate supply them.
How Freefall is wrapped. Freefall’s brain runs as a service on the server or the laptop, and its desktop apps run on the user’s machine. AURORA sends it a job, and Freefall streams its plan back one step at a time. Before any step that sends, deletes, pays, or enters credentials, the gate shows the five-question card and waits for approval.
Teach by showing records a task on the desktop (the buttons pressed, from Freefall, and what was on screen), turns it into a routine, and replays it in a sealed NOCA sandbox to check it before it can run.

## Communication and collaboration
People and agents talk, meet, and decide in one place. AURORA’s own conversation layer is Buzz; its meeting engine is LiveKit; Teams, Zoom, and Webex connect through their official interfaces.

### Buzz: the team layer
One Buzz relay (Apache 2.0) runs in each workspace, with one community per workspace. Each desktop is its own set of groups.

- Identity. Every person and every agent has their own signing key; agents are members, not bots, with their own memberships and audit trail.

- People and Groups. Direct messages (one to one or up to 9 people), live chat groups with threads, forum groups, canvases, and media with comments pinned to frames.

- Agents. Agents are added to groups like people; anyone in a group can mention one; every agent can also be chatted with directly, grouped by category.

- Approvals by reaction. A thumbs up on an approval message resolves the matching Decide item.

- Search. One full-text index over messages, files, workflow runs, and approvals.

- Boundaries. Classifications on private groups and clearances on people and agents decide where information may flow. Buzz has designed these but not built them; AURORA builds them to Buzz’s design.

- Automations. Buzz triggers (a message, a reaction, an approval) are fed into AgentVerse routines, so there is one scheduler, not two.
AURORA uses the Buzz relay and its software kit, not Buzz’s own desktop or phone apps.

### Meetings: LiveKit
LiveKit (Apache 2.0) runs on the server as AURORA’s meeting and voice engine. A huddle is simply a meeting started now: Start now in Meetings, or Start a meeting on a person, agent, or group. LiveKit’s agents framework lets AURORA agents join as visible participants who listen, take notes, and answer when asked. Captions, translation, recording with a consent notice for everyone, and notes written by the agent all run on the server. When a meeting ends, decisions go to Decide, action items become jobs, and notes are saved to Artifacts. Private Discuss stays an optional engine for customers who ask, once the vendor answers on single sign-on, certifications, keys, and licensing.

### Teams, Zoom, and Webex
AURORA complements them. Each is connected once by an admin, starting with Teams:
Platform
 | Official interfaces used
 | What AURORA does there
 | 
Microsoft Teams
 | Microsoft Graph (chats, channels, meetings, calendar, presence, files, transcripts), Teams bots, Teams apps
 | Agents join meetings as note takers and chat in channels; presence and calendar sync; AURORA runs as a Teams app
 | 
Zoom
 | Meetings, recordings, transcripts, and Team Chat interfaces; the meeting SDK; Zoom Apps
 | Agents join meetings; summaries and actions flow into AURORA; AURORA runs as a Zoom App
 | 
Cisco Webex
 | Messages, meetings, recordings, and transcripts interfaces; bots; embedded apps
 | The same pattern as Zoom
 | 

### Inbox and Calendar
The Inbox brings Outlook, Gmail, Teams, Zoom chat, Webex, and Buzz messages into one list, sorted by an agent into Needs you, For your information, Waiting on others, and Done. Calendar syncs Outlook and Google in both directions, and Find a time works across people and agents. Telephony comes after version 1.

## Identity and directory
Keycloak (Apache 2.0) runs in each workspace as the one sign-in broker. No password leaves the workspace.

- Sign-in. Email with passkeys, magic links, and two-factor for everyone; Microsoft Entra ID; on-premises Active Directory through LDAP; and Google Workspace single sign-on.

- Provisioning and sync. People, groups, departments, managers, titles, and photos sync from Entra and Google directories, so People, the org chart, and Find a time are always current.

- Mapping. Directory groups map to AURORA desktops, roles (Owner, Admin, Member, Viewer), group memberships, and clearances. For example, an HR security group grants the Personnel clearance.

- Signing keys. On first sign-in each person gets a Buzz signing key; agents get theirs when they are created. Every message, reaction, approval, and job step is signed with these keys.

- Guests and partners. Invited by email to specific groups or meetings, with an end date, and they see only what they are invited to.

- Agents’ credentials. Model and app keys live in Passwords and Access in the workspace. Agents never see them; the gate adds them to requests.

## Data, artifacts, and compliance
Everything stays in the company’s workspace, and every piece of data knows where it came from.

- Where data lives. Each artifact lives in its project: every version in the project’s git, large files in the project’s storage (through the storage.s3 capability), and every change signed in the Ledger.

- Classification follows data. An artifact takes the highest classification of anything it was made from, so a summary of a confidential group stays confidential, and an agent cannot write it into an open group.

- Sharing. Inside the workspace by people and groups. Outside the workspace is off by default and allowed only by an owner policy; external links are logged and expire.

- Search. One index for messages, meetings, files, artifacts, people, and jobs, which returns only what the asker is cleared to see.

- Compliance. Retention per type, legal holds on people or groups, eDiscovery search and export, recording consent, data residency in the workspace, and audit log export.

- Editors. Documents, sheets, decks, diagrams, and dashboards use adopted open-source editors, chosen in the integration sprint, avoiding licences that would force AURORA’s own code open.

## Interface
The AURORA interface is AgentVerse’s Svelte desktop, restyled to match the mockup exactly and packaged in Tauri for laptops, with the browser and the phone app also supported. It holds no business logic: everything it shows comes from the engine’s event stream and APIs.

### Fidelity

- Source of truth. The AURORA OS Scapes mockup, Design Master v1.

- Tolerance. An exact match for every interface element; within 0.5 percent for animated scenery at a frozen clock.

- How it is checked. Every screen in the mockup is captured at fixed sizes in dark and light, and the built interface must match each capture before release.

- Brand. Inter 500 and 600 for text, DM Mono for data; no em dashes, no slashes in visible text, the Oxford comma; the AURORA colour is the teal #34E3C2 to violet #7C6CF2 gradient; HUMAIN Signature greets new users; Pro mode for everyone.

### The event contract
The engine emits events; the interface plays them. This table is the contract between them: the same event always produces the same sound and the same visual, in every theme.
Event
 | Sound
 | Visual
 | 
worker.started
 | begin
 | AURORA ripple on the top bar edge, plus a world reaction
 | 
worker.step
 | step (at most one per 110 ms)
 | small tick on the bar edge, step of total
 | 
worker.held
 | held
 | amber ripple and amber glow on the worker’s window
 | 
worker.released
 | release
 | AURORA ripple
 | 
worker.takeover
 | takeover
 | full-screen AURORA vignette pulse
 | 
worker.handback
 | handback
 | lighter vignette and ripple
 | 
verify.pass
 | verify
 | ripple and a gradient sweep over the window, plus a world reaction
 | 
verify.fail
 | fail
 | soft red ripple and red window edge
 | 
worker.done
 | done
 | ripple and a world reaction
 | 
record.start and record.stop
 | recStart and recStop
 | breathing AURORA line on the bar while recording
 | 
record.step
 | chip
 | a dot travels along the recording line
 | 
record.blocked
 | warn
 | amber ripple
 | 
workflow.created
 | install
 | ripple
 | 
workflow.scheduled
 | flip
 | the top bar clock flips
 | 
workflow.run
 | release
 | ripple and a world reaction
 | 
workspace.switch
 | whoosh
 | a colour wash from the switcher, windows ease in
 | 
decision.needed
 | decision (plays even in quiet hours)
 | the bell swings, the badge springs, an AURORA ring
 | 
decision.done
 | the approve or deny cue
 | ripple
 | 
work.started
 | install
 | ripple and a world reaction
 | 
budget.warn
 | warn
 | amber ripple and a banner
 | 
policy.block
 | fail
 | red ripple and a banner
 | 
meeting.join and meeting.end
 | begin and done
 | the meeting bar appears or folds away
 | 
message.post
 | tap
 | the group’s unread count rises
 | 
Quiet hours mute every sound except decision.needed. Reduced motion replaces every motion with a fade.

## Deployment
A workspace is one company’s AURORA, on its own hardware, named after the company.
Area
 | Version 1
 | 
Hardware
 | A Linux machine with KVM and an NVIDIA GPU. Macs and Windows laptops are user desktops, where the Tauri app and the desktop agent run.
 | 
Tenancy
 | One organisation per workspace, designed so several can share a server later.
 | 
Where
 | On-premises servers first; a managed sovereign cloud with HUMAIN once version 1 is stable.
 | 
Network
 | Tailscale, set up by the first-run wizard: nothing is open to the public internet, and devices get real certificates.
 | 
Models
 | Local models on the server by default (served through the model gate, including NVIDIA NIM where licensed). Cloud models only for unclassified work, set per desktop and labelled. Classified work never leaves the workspace.
 | 
Updates
 | Signed packages with automatic rollback if a new version does not come up; Store apps update per app, with a snapshot taken first.
 | 
Backups
 | ZFS snapshots and a restic repository; single-app rollback. Remote copies and whole-system restore come later.
 | 
Rollout
 | Internal first for one quarter on our own work, then the launch trio, starting with manufacturing.
 | 
The company name. The workspace takes the company’s name, whatever it is. It is one setting, entered at first run and changed later in the Admin console or by asking AURORA; every screen, message, and address (for example company.example) follows it at once.

### Air-gapped mode
For sovereign and classified sites, an admin can run the whole workspace with no internet connection. Most of AURORA already works this way, because models, sign-in, Buzz, LiveKit, and the kernel services all run on the server.
Area
 | Air-gapped
 | Connected
 | 
Models
 | Only the models on the server
 | Cloud models for unclassified work, labelled
 | 
Teams, Zoom, and Webex
 | Paused until reconnected
 | Connected through official interfaces
 | 
Store apps, models, and updates
 | Signed offline bundles brought in on approved media; every file checked against its fingerprint
 | Downloaded, signed, and checked
 | 
Private network
 | Coordination self-hosted on the server (Headscale is the candidate, to be verified)
 | Tailscale
 | 
Desktop agent on Macs
 | Skyfall, with its model and voice on the Mac
 | Freefall, with its brain on the server
 | 
Still working with no internet: Ask, agents, Decide, People, Groups, meetings, files, and sign-in. Turning the mode on or off is an admin action, recorded in the Ledger, and it can be done from Settings or by asking.

### Skyfall, the offline desktop agent
Skyfall (MIT or Apache 2.0, alpha) is a desktop agent for Macs that runs with no network: it plans and reads the screen with Gemma 4 E2B on the Neural Engine, hears speech with Parakeet and Silero or Apple’s recogniser, refuses any hosted model, and checks every model file against pinned fingerprints, so it installs from offline media. AURORA drives it through its MCP tools (look, click, type, scroll, press, open, stop) over a private local socket: AURORA plans, and Skyfall performs exactly one step at a time. Its own guards line up with the safety gate: before its first step in an app it asks Allow once, Always allow, or Just show me; sending, deleting, buying, and permission buttons always wait for a real click; and terminals, System Settings, and password apps are off limits. It needs Apple silicon and macOS 27 or later, and runs on nightly builds of its model runtime, so it is adopted at a pinned version and tested in the integration sprint; Freefall stays for Windows, Linux, and connected Macs.

## Setup, Settings, and administration
Terms. The workspace is one company’s or one person’s whole AURORA, named after them. Desktops (for example Plant, Finance, and Personal) divide it, each with its own apps, agents, groups, and windows. The server is the hardware it runs on.

### First-run wizard
One wizard, two paths: for a company (15 steps) or just for me (14, without directory sign-in). It starts in the browser on first boot, as AgentVerse’s does, and continues in the app. Steps: welcome and Scape, who it is for, the workspace name and domain, the owner account, the server checks with Tailscale or air-gapped, sign-in and people, desktops from industry templates, local models with fingerprint checks, the AI team, connections, starter apps, safety, backups and updates, devices, and review. Every step can be skipped, resumed later, or done by asking AURORA. Finishing writes every answer through the settings service and emits setup.done.

### One Settings app
One settings service holds every setting from AgentVerse, AURORA, the adopted parts, connectors, and every installed app. Each setting records where it applies (this device, me, a desktop, or the whole workspace), where it comes from, who may change it, its default, and whether an admin has locked it. The service writes each change through to the part that owns it, using that part’s own interface, and records it in the Ledger, so the History view can undo any change. Apps declare their settings in their manifest and need no settings window of their own. Any setting can be found by one search, and changed by asking.

### Admin center
For a company, one console runs inside AURORA and as a web console for IT: people and their lifecycle, groups and roles, a permissions matrix of roles against desktops, apps, agents, and data classes, desktops, agents as members with owners and budgets, devices, policies that lock settings for everyone, sign-in and directory, licences and usage (seats only, no payments in version 1), compliance, audit, and the org chart. Roles in version 1 are Owner, Admin, Member, Viewer, and Guest, with delegated admins per desktop or department and clearances for data; custom roles come later. It is built on Keycloak, Buzz memberships, AgentVerse grants, and the settings service.
For one person, the same backend runs with that person as Owner: the admin pages fold into Settings under Your workspace, nothing is locked, and the workspace can become a company one later without starting over.

## Adopted components and licences
Each part is adopted at a fixed version and adapted from outside, so it can be upgraded or replaced without touching the rest.
Component
 | Role in AURORA
 | Licence
 | 
AgentVerse OS
 | Base platform: projects, gate, engines, routines, store, desktop, updates, backups
 | Apache 2.0
 | 
NVIDIA NOCA and OpenShell
 | Screen workers in sealed sandboxes; the Watch viewer
 | Apache 2.0 (some parts NOCA installs carry GPL or LGPL; legal review before shipping)
 | 
Freefall
 | Desktop agent on the user’s own computer
 | MIT
 | 
Hover
 | Five-question check and guard code, lifted into the safety gate
 | MIT
 | 
NeMo Guardrails
 | Input screening in the safety gate
 | Apache 2.0
 | 
Block Buzz
 | Identity, groups, messages, canvases, search, audit log
 | Apache 2.0
 | 
LiveKit
 | Meetings, voice, and agents that speak in calls
 | Apache 2.0
 | 
Keycloak
 | Sign-in broker and directory sync
 | Apache 2.0
 | 
Tauri
 | Desktop app shell
 | MIT or Apache 2.0
 | 
Store apps (978)
 | Apps users install
 | Each app’s own licence
 | 
Private Discuss
 | Optional meeting engine, pending vendor answers
 | Proprietary
 | 
What AURORA writes itself: the kernel services (Ledger, Decide, earned autonomy, budgets, the safety gate, the operability layer, Evolve), the adapters to each adopted part, and the interface restyle.

## Roadmap
Each phase starts only when the gate before it passes. The integration sprint runs the mockup’s manufacturing story on one Linux server with local models: ask in AURORA, a NOCA worker does the Mail and Orders task, it holds for approval in Decide, and it shows as verified, with speed and success measured. Dates are set once the server hardware is in place.

## Risks
Risk
 | How it is handled
 | 
Young projects: AgentVerse is alpha, NOCA is a research toolkit, Freefall is a preview on Windows
 | Fixed versions, adapters at every boundary, and the integration sprint before the build
 | 
Local models succeed less often than cloud models on screen tasks
 | The sprint measures success on local models; earned autonomy keeps weaker runs at Propose
 | 
Instructions hidden on screens or in documents (prompt injection)
 | The safety gate’s third question, NeMo Guardrails, classifications that limit where agents write, and holds on every send
 | 
GPL or LGPL parts installed by NOCA
 | Legal review before shipping; replace any part that cannot be shipped
 | 
Buzz classifications are designed, not built
 | AURORA builds them to Buzz’s design and contributes them back if accepted
 | 
Teams, Zoom, and Webex change their interfaces or approval rules
 | Official interfaces only, one adapter per platform, Teams first
 | 
Pixel and sound fidelity drifts during the build
 | Screen-by-screen capture tests against Design Master v1 on every release
 | 
The name AURORA OS may be taken
 | Trademark clearance now
 | 
Windows desktop agent support is a preview
 | Mac first for the desktop agent; Windows when Freefall’s Windows client is ready
 | 

## Sources

- AgentVerse OS

- NVIDIA NOCA

- NVIDIA OpenShell

- Freefall

- Hover

- Block Buzz

- Private Discuss

- MagnaOS Proposal and decision register

- AURORA OS Scapes mockup, Design Master v1

- AURORA mockup coverage

- Skyfall
