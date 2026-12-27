# Screen inventory, staging stack, base E0117

128 screens and panels, 8 mixed, 120 stand-in. No screen is fully backed by a service.

| Screen | Features | Backing | API used | API present, not used | Reason |
|---|---|---|---|---|---|
| shell:world | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:veil | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:fade | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:motto | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:hmotto | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:sigstat | scapes | stand-in |  |  | drawn in the browser; needs no service |
| shell:bar | workspace, desktops | mixed | GET /state |  | bell entries from Ledger events; the rest of the bar is the mockup's |
| shell:hello | ask, scapes | stand-in |  | POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page; drawn in the browser; needs no service |
| shell:simple | ask, activity, decide | stand-in |  | GET /state, GET /workspace, POST /decide, POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page; server jobs are added to the mockup's own WORK list; cards from the server sit on top of the mockup's own cards |
| shell:widgets | widgets | stand-in |  |  | widgets are kept in the page only |
| shell:wins | desktops | mixed | GET /state |  | holds the Work and Decide windows |
| shell:dock | workspace | stand-in |  | GET /desktops, GET /workspace | no route names the company; the name is the mockup's |
| shell:cbar | ask, operability, search | stand-in |  | POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page; one of three typed entry points reaches /say; no search route |
| shell:toasts | events | mixed | GET /state |  | toasts from decision and budget events |
| shell:cmd | search | stand-in |  |  | no search route |
| shell:gate | gate | stand-in |  | POST /decide, POST /say | the gate acts inside these calls; no route lists capabilities or grants |
| shell:xwDefs | workers | stand-in |  | GET /state, GET /workspace | worker is a mock (deploy/STANDINS.md); no screen view or steps route |
| shell:tkGlow | teach | stand-in |  |  | Freefall adapter only; no recording route |
| shell:tkChips | teach | stand-in |  |  | Freefall adapter only; no recording route |
| shell:tkPill | teach | stand-in |  |  | Freefall adapter only; no recording route |
| shell:en-srch | compliance, search | stand-in |  | GET /workspace | no retention, hold, or search route; no search route |
| shell:sd-off | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-ss | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-pick | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-hl | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-cur | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-hint | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| shell:sd-safe | deskagent | stand-in |  |  | Freefall and Skyfall run on the person's computer; adapters only |
| app:ask | ask | stand-in |  | POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page |
| app:store | store | stand-in |  |  | AgentVerse store not on the staging stack |
| app:settings | settings, personal, scapes, events, fidelity, languages | stand-in |  | GET /desktops, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; personal desktop exists on the server; the page does not show it; drawn in the browser; needs no service; the mockup itself is served; no Svelte or Tauri build on the stack; page strings only; needs no service |
| app:work | activity, desktops | mixed | GET /state |  | the server's job card, among 7 cards of the mockup's own |
| app:decide | decide | mixed | GET /state |  | the server's Decide cards, on top of the mockup's cards |
| app:agents | agents | stand-in |  | POST /say | no route lists agents or their engines |
| app:evolve | evolve | stand-in |  |  | no Evolve service on the staging slice |
| app:widgets | widgets | mixed | GET /state |  | widget gallery previews read the mockup's WORK list, which holds the server's job |
| app:stage | workers | stand-in |  | GET /state, GET /workspace | worker is a mock (deploy/STANDINS.md); no screen view or steps route |
| app:wall | wall | stand-in |  | GET /workspace | worker is a mock; no route lists workers |
| app:flows | teach, flows | stand-in |  |  | Freefall adapter only; no recording route; no route lists routines |
| app:aurora | ask, operability, search | stand-in |  | POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page; one of three typed entry points reaches /say; no search route |
| app:opcap | opcap | stand-in |  |  | no route lists what an app can do |
| app:learn | autonomy, opcap | stand-in |  |  | no autonomy route; no route lists what an app can do |
| app:projects | projects | stand-in |  |  | AgentVerse adapter only; Incus projects are a stand-in on staging |
| app:files | files | stand-in |  |  | AgentVerse file adapter only; no route |
| app:sovconn | models | stand-in |  | POST /model/ask | one model setting on the server; the screen does not read or set it |
| app:engines | engines | stand-in |  |  | AgentVerse agentd not on the staging stack |
| app:passwords | passwords | stand-in |  |  | no vault or key route |
| app:updates | updates | stand-in |  |  | no update service |
| app:backups | backups | stand-in |  |  | no backup service |
| app:channels | channels | stand-in |  |  | no notification channel route |
| app:devices | devices | stand-in |  |  | no device route |
| app:people | people | stand-in |  | GET /desktops | no route lists people; sign-in names are in Keycloak only |
| app:groups | groups | stand-in |  | POST /say | slice posts to one real Buzz group; no route lists groups or messages |
| app:huddles | meetings, voice | stand-in |  | POST /meeting/hook, POST /meeting/token | real LiveKit server and agent join exist; no screen requests a token; no speech service on staging |
| app:artifacts | artifacts | stand-in |  |  | no artifact store or editor route |
| app:identity | identity | stand-in |  | GET /desktops | real Keycloak checks every token, but no sign-in page or directory route |
| app:integrations | integrations | stand-in |  |  | no connector route |
| app:orgchart | orgchart | stand-in |  |  | no directory route |
| app:admin | admincenter | stand-in |  | GET /desktops | no admin route; people, roles, and policies are the mockup's data |
| app:compliance | compliance | stand-in |  | GET /workspace | no retention, hold, or search route |
| app:inbox | inbox | stand-in |  |  | no mail, Teams, Zoom, or Webex connector and no route |
| app:meetings | meetings | stand-in |  | POST /meeting/hook, POST /meeting/token | real LiveKit server and agent join exist; no screen requests a token |
| app:calendar | calendar | stand-in |  |  | no calendar connector and no route |
| app:voice | voice | stand-in |  | POST /meeting/token | no speech service on staging |
| app:deskagent | safety, deskagent | stand-in |  | POST /say | Hover check is a module behind the gate; no settings or log route; Freefall and Skyfall run on the person's computer; adapters only |
| app:setup | setup | stand-in |  |  | no setup route; the wizard only changes the page |
| app:vscode | vscode | stand-in |  |  | AgentVerse store app not on the staging stack |
| app:terminal | terminal | stand-in |  |  | AgentVerse agentd not on the staging stack |
| app:mcp | mcp | stand-in |  |  | no route lists MCP servers |
| app:convos | search, agents | stand-in |  | POST /say | no search route; no route lists agents or their engines |
| app:ledger | ledger, budgets | stand-in |  | GET /state, GET /workspace, POST /budget | signed events are served, but this screen draws the mockup's spend table; budget and warnings are served; the screen does not read or set them |
| app:airgap | network, airgap | stand-in |  | GET /workspace, POST /say | no Tailscale or Headscale on the staging stack; airgapped flag is served; the screen does not read it |
| app:admincenter | admincenter, workspace | stand-in |  | GET /desktops, GET /workspace | no admin route; people, roles, and policies are the mockup's data; no route names the company; the name is the mockup's |
| app:sxapp | store | stand-in |  |  | AgentVerse store not on the staging stack |
| app:sxgate | gate | stand-in |  | POST /decide, POST /say | the gate acts inside these calls; no route lists capabilities or grants |
| view:ask | ask | stand-in |  | POST /model/ask, POST /say | Ask window and command bar answer from the script in route(); /model/ask is never called by the page |
| view:inbox | inbox | stand-in |  |  | no mail, Teams, Zoom, or Webex connector and no route |
| view:decide | decide | mixed | GET /state |  | the server's Decide cards, on top of the mockup's cards |
| view:artifacts | artifacts | stand-in |  |  | no artifact store or editor route |
| view:people | people | stand-in |  | GET /desktops | no route lists people; sign-in names are in Keycloak only |
| view:team | agents | stand-in |  | POST /say | no route lists agents or their engines |
| view:groups | groups | stand-in |  | POST /say | slice posts to one real Buzz group; no route lists groups or messages |
| view:meetings | meetings | stand-in |  | POST /meeting/hook, POST /meeting/token | real LiveKit server and agent join exist; no screen requests a token |
| view:calendar | calendar | stand-in |  |  | no calendar connector and no route |
| view:now | activity | mixed | GET /state |  | the server's job card, among 7 cards of the mockup's own |
| view:live | workers | stand-in |  | GET /state, GET /workspace | worker is a mock (deploy/STANDINS.md); no screen view or steps route |
| view:scheduled | flows | stand-in |  |  | no route lists routines |
| view:done | activity | stand-in |  | GET /state, GET /workspace | server jobs are added to the mockup's own WORK list |
| view:improved | evolve | stand-in |  |  | no Evolve service on the staging slice |
| view:projects | projects | stand-in |  |  | AgentVerse adapter only; Incus projects are a stand-in on staging |
| view:files | files | stand-in |  |  | AgentVerse file adapter only; no route |
| admin:overview | admincenter, workspace | stand-in |  | GET /desktops, GET /workspace | no admin route; people, roles, and policies are the mockup's data; no route names the company; the name is the mockup's |
| admin:people | people, admincenter | stand-in |  | GET /desktops | no route lists people; sign-in names are in Keycloak only; no admin route; people, roles, and policies are the mockup's data |
| admin:roles | admincenter, identity | stand-in |  | GET /desktops | no admin route; people, roles, and policies are the mockup's data; real Keycloak checks every token, but no sign-in page or directory route |
| admin:permissions | admincenter, gate | stand-in |  | GET /desktops, POST /decide, POST /say | no admin route; people, roles, and policies are the mockup's data; the gate acts inside these calls; no route lists capabilities or grants |
| admin:desktops | desktops, admincenter | stand-in |  | GET /desktops, GET /workspace | the page keeps the mockup's desktops, not the signed-in person's; no admin route; people, roles, and policies are the mockup's data |
| admin:agents | agents, autonomy | stand-in |  | POST /say | no route lists agents or their engines; no autonomy route |
| admin:devices | devices | stand-in |  |  | no device route |
| admin:policies | admincenter, safety | stand-in |  | GET /desktops, POST /say | no admin route; people, roles, and policies are the mockup's data; Hover check is a module behind the gate; no settings or log route |
| admin:signin | identity | stand-in |  | GET /desktops | real Keycloak checks every token, but no sign-in page or directory route |
| admin:compliance | compliance | stand-in |  | GET /workspace | no retention, hold, or search route |
| admin:licences | admincenter, budgets | stand-in |  | GET /desktops, GET /state, POST /budget | no admin route; people, roles, and policies are the mockup's data; budget and warnings are served; the screen does not read or set them |
| admin:audit | compliance, ledger | stand-in |  | GET /state, GET /workspace | no retention, hold, or search route; signed events are served, but this screen draws the mockup's spend table |
| admin:orgchart | orgchart | stand-in |  |  | no directory route |
| settings:me | settings, languages, scapes | stand-in |  | POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; page strings only; needs no service; drawn in the browser; needs no service |
| settings:aurora | settings, autonomy, voice | stand-in |  | POST /meeting/token, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; no autonomy route; no speech service on staging |
| settings:desktops | settings, desktops | stand-in |  | GET /desktops, GET /workspace, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; the page keeps the mockup's desktops, not the signed-in person's |
| settings:comm | settings, meetings, integrations | stand-in |  | POST /meeting/hook, POST /meeting/token, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; real LiveKit server and agent join exist; no screen requests a token; no connector route |
| settings:apps | settings, store | stand-in |  | POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; AgentVerse store not on the staging stack |
| settings:privacy | settings, safety, models | stand-in |  | POST /model/ask, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; Hover check is a module behind the gate; no settings or log route; one model setting on the server; the screen does not read or set it |
| settings:system | settings, updates, backups | stand-in |  | POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; no update service; no backup service |
| settings:setup | settings, setup | stand-in |  | POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; no setup route; the wizard only changes the page |
| settings:workspace | settings, workspace, personal | stand-in |  | GET /desktops, GET /workspace, POST /say | settings change by phrase through /say; no route lists them, so the screen holds its own values; no route names the company; the name is the mockup's; personal desktop exists on the server; the page does not show it |
| setup:Welcome | setup, languages | stand-in |  |  | no setup route; the wizard only changes the page; page strings only; needs no service |
| setup:Who it is for | setup, personal | stand-in |  | GET /desktops | no setup route; the wizard only changes the page; personal desktop exists on the server; the page does not show it |
| setup:Your workspace | setup, workspace | stand-in |  | GET /desktops, GET /workspace | no setup route; the wizard only changes the page; no route names the company; the name is the mockup's |
| setup:Owner account | setup, identity | stand-in |  | GET /desktops | no setup route; the wizard only changes the page; real Keycloak checks every token, but no sign-in page or directory route |
| setup:The server | setup, network | stand-in |  |  | no setup route; the wizard only changes the page; no Tailscale or Headscale on the staging stack |
| setup:Sign-in and people | setup, identity | stand-in |  | GET /desktops | no setup route; the wizard only changes the page; real Keycloak checks every token, but no sign-in page or directory route |
| setup:Desktops | setup, desktops | stand-in |  | GET /desktops, GET /workspace | no setup route; the wizard only changes the page; the page keeps the mockup's desktops, not the signed-in person's |
| setup:Models | setup, models, engines | stand-in |  | POST /model/ask | no setup route; the wizard only changes the page; one model setting on the server; the screen does not read or set it; AgentVerse agentd not on the staging stack |
| setup:AI team | setup, agents | stand-in |  | POST /say | no setup route; the wizard only changes the page; no route lists agents or their engines |
| setup:Connections | setup, integrations, channels | stand-in |  |  | no setup route; the wizard only changes the page; no connector route; no notification channel route |
| setup:Starter apps | setup, store | stand-in |  |  | no setup route; the wizard only changes the page; AgentVerse store not on the staging stack |
| setup:Safety | setup, safety | stand-in |  | POST /say | no setup route; the wizard only changes the page; Hover check is a module behind the gate; no settings or log route |
| setup:Backups and updates | setup, backups, updates | stand-in |  |  | no setup route; the wizard only changes the page; no backup service; no update service |
| setup:Devices | setup, devices | stand-in |  |  | no setup route; the wizard only changes the page; no device route |
| setup:Review and finish | setup | stand-in |  |  | no setup route; the wizard only changes the page |
