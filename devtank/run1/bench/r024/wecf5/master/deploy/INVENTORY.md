# Screen inventory (E0119 on E0117, rows for the served screens updated in round 24)

Rows not listed as live are mockup data: a stand-in, with the reason. Routes on a stand-in row exist but the screen does not use them.

| Screen | Features | Backing | Route | Adapter file | Note |
|---|---|---|---|---|---|
| au/ask | ask, engines, models | live | POST /say, GET /state |  | the typed words and the answer or refusal from the service; a question becomes a job; the composer menus are still the mockup's |
| au/inbox | inbox | stand-in |  | aurora_contracts/adapters/buzz.py | mockup data on screen; no mail or chat connector is served; aurora_slice/mail.py is a mock |
| au/decide | decide, safety | live | GET /state, POST /decide |  | only the server's held items and signed decision.done entries |
| au/artifacts | artifacts | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no artifact service |
| au/people | people | stand-in |  | aurora_contracts/adapters/buzz.py | mockup data on screen; the Buzz relay runs on the stack but no route lists people |
| au/team | agents | stand-in |  | aurora_contracts/adapters/buzz.py | mockup data on screen; no route lists agents |
| au/groups | groups | stand-in |  | aurora_contracts/adapters/buzz.py | mockup data on screen; Buzz groups are created and posted to, but no route reads them |
| au/meetings | meetings, events | stand-in | POST /meeting/token | aurora_contracts/adapters/livekit.py | mockup data on screen; token route and join webhook exist; the screen calls neither |
| au/calendar | calendar | stand-in |  |  | mockup data on screen; no calendar connector |
| au/now | activity | live | GET /state |  | only server jobs, with their Ledger entries; no sample cards |
| au/live | wall, workers | stand-in |  | aurora_contracts/adapters/noca.py | mockup data on screen; the worker is a stand-in |
| au/scheduled | flows | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no routine service |
| au/done | activity | live | GET /state |  | done only when the server says done |
| au/improved | evolve | stand-in |  |  | mockup data on screen; Evolve is not built |
| au/projects | projects | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; AgentVerse projects are not connected |
| au/files | files | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; file adapter not served |
| admin/overview | admincenter, workspace | stand-in | GET /workspace |  | mockup data on screen; workspace totals are served but not shown |
| admin/people | admincenter, identity | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; no directory route; people live in Keycloak |
| admin/roles | admincenter, identity | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; no directory route |
| admin/permissions | admincenter, identity, safety | stand-in |  |  | mockup data on screen; permission rules are enforced in code but not listed by any route |
| admin/desktops | admincenter, desktops | stand-in | GET /desktops |  | mockup data on screen; the route lists the caller's desktops; the screen does not call it |
| admin/agents | admincenter, agents, autonomy | stand-in |  |  | mockup data on screen; earned autonomy is not served |
| admin/devices | admincenter, devices | stand-in |  |  | mockup data on screen; no device registry |
| admin/policies | admincenter, autonomy, network, safety | stand-in | POST /say | aurora_contracts/adapters/nemo.py | mockup data on screen; settings change by sentence on /say; the screen neither reads nor sends them |
| admin/signin | identity, admincenter | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; sign-in is real Keycloak, the page is not read from it |
| admin/compliance | compliance, admincenter | stand-in |  |  | mockup data on screen; no retention or hold service |
| admin/licences | admincenter, compliance | stand-in |  |  | mockup data on screen; no licence route |
| admin/audit | admincenter, ledger | stand-in | GET /state |  | mockup data on screen; the signed Ledger is in /state and /workspace but this audit list is not filled from it |
| admin/orgchart | orgchart | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; no directory route |
| setup/0 | setup, languages, scapes | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/1 | setup, personal | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/2 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/3 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/4 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/5 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/6 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/7 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/8 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/9 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/10 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/11 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/12 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/13 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| setup/14 | setup | stand-in |  |  | mockup data on screen; the wizard writes nothing to the server |
| settings/me | settings, personal | stand-in |  |  | mockup data on screen; no settings read route |
| settings/aurora | settings, autonomy, voice | stand-in | POST /say |  | mockup data on screen; some settings change by sentence; the page does not show server values |
| settings/desktops | settings, desktops | stand-in | GET /desktops |  | mockup data on screen; route exists, not called |
| settings/comm | settings, channels | stand-in |  |  | mockup data on screen; no notification service |
| settings/apps | settings, store, opcap | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no app registry served |
| settings/privacy | settings, airgap, compliance | stand-in | POST /say |  | mockup data on screen; air-gap changes by sentence; the toggle is not wired |
| settings/system | settings, updates, backups | stand-in |  |  | mockup data on screen; no system service |
| settings/setup | settings, setup | stand-in |  |  | mockup data on screen; wizard state is not stored |
| settings/workspace | settings, workspace | stand-in | GET /workspace |  | mockup data on screen; route exists, not called |
| store/discover | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/business | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/cert | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/all | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/cat | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/installed | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/updates | store, updates | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| app/widgets | widgets | live | GET /state |  | Work and Decisions widgets count server items; other widgets are mockup data |
| app/stage | workers, wall, fidelity | stand-in |  | aurora_contracts/adapters/noca.py | mockup data on screen; sealed worker screen needs NOCA; not run here |
| app/opcap | opcap, operability | stand-in |  |  | mockup data on screen; no capability registry served |
| app/learn | teach, opcap | stand-in |  | aurora_contracts/adapters/openshell.py | mockup data on screen; learning sandbox not built |
| app/sovconn | models, engines | stand-in | POST /model/ask | aurora_contracts/adapters/agentverse.py | mockup data on screen; the model address is one environment setting |
| app/engines | engines, models | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; engines not connected |
| app/passwords | passwords | stand-in |  |  | mockup data on screen; no vault |
| app/updates | updates | stand-in |  |  | mockup data on screen; no update service |
| app/backups | backups | stand-in |  |  | mockup data on screen; no backup service |
| app/channels | channels | stand-in |  |  | mockup data on screen; no notification service |
| app/devices | devices | stand-in |  | aurora_contracts/adapters/tauri.py | mockup data on screen; no device registry |
| app/huddles | meetings, voice | stand-in | POST /meeting/token | aurora_contracts/adapters/livekit_agents.py | mockup data on screen; opens the meetings view |
| app/integrations | integrations | stand-in |  |  | mockup data on screen; no Teams, Zoom, or Webex connector; not run here |
| app/voice | voice, languages | stand-in |  | aurora_contracts/adapters/livekit_agents.py | mockup data on screen; no speech service on the stack |
| app/deskagent | deskagent | stand-in |  | aurora_contracts/adapters/freefall.py | mockup data on screen; runs on the user's computer; Skyfall not run here |
| app/vscode | vscode | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no project containers |
| app/terminal | terminal | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no project containers |
| app/mcp | mcp | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no MCP route |
| app/convos | search, ask | stand-in |  |  | mockup data on screen; no conversation store |
| app/ledger | ledger, budgets | live | GET /state, POST /budget |  | desktop spend, budget, spend per job, signed Work Ledger; per-model spend and engine limits are not served |
| app/airgap | airgap, network | stand-in | POST /say |  | mockup data on screen; air-gap is enforced by the service; the screen does not read or set it |
| app/sxapp | store, gate | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no app registry served |
| app/sxgate | gate, safety | stand-in |  | aurora_contracts/adapters/hover.py | mockup data on screen; the gate runs in the service; its capability list is not served |
| panel/login-gate | identity, scapes | live | POST /signin |  | a Keycloak sign-in page precedes the mockup; the mockup's Enter button stays cosmetic |
| panel/top-bar | search, desktops | stand-in | GET /desktops |  | mockup data on screen; desktop name, badge, and clock are the mockup's own |
| panel/home-hello | scapes, fidelity | stand-in |  |  | the browser's clock only |
| panel/simple-mode | ask, decide, personal | live | GET /state, POST /say, POST /decide |  | needs and done lists are server items; greeting and chips are mockup text |
| panel/desktop-widgets | widgets | stand-in |  |  | mockup data on screen |
| panel/dock | workspace | stand-in |  |  | mockup data on screen; navigation |
| panel/chat-bar | ask, voice | stand-in |  |  | mockup data on screen; counts and messages are the mockup's own |
| panel/command-bar | ask, search, operability | live-input | POST /say |  | text that matches no mockup command is sent to the service; the reply is kept in Ask |
| panel/toasts | events | stand-in |  |  | mockup data on screen; bridge toasts for refusals and holds are not captured by this walk |
| panel/notifications | events, channels | stand-in |  |  | mockup data on screen |
| panel/time-of-day | scapes | stand-in |  |  | browser only, no data |
