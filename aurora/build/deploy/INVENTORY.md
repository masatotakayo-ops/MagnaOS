# Screen inventory (from E0119 on E0117; rows for Work, Decide, and Ledger updated for this master)

## Paint law (truth.css), which overrides the rows below on what is shown
Live, drawn from a server read: Ask window and Simple mode box (/say, /board), Work, Decide, Ledger (/board), People, Groups, Agents, Meetings, Huddles (/team, /meetings), Settings (/settings), home widgets and the chat bar status line (/board). Every other window, the notification panel, the search panel, the screen-agent picker, the chat bar body, and the Simple mode lists say "Not connected yet" and paint nothing of the mockup. Not covered: the top bar, dock, side list, desktop menu, wizard, and sign-in page still come from the mockup (labels, and on a seeded stack without the wizard its desktop names).


Routes on a stand-in row exist on the stack but the screen does not use them.
Also live in this master: sign-in (/signin), and Ask by the command bar (/say): a question becomes a job (E0122). Other rows are as E0119 measured them and were not measured again.
Added after that: /setup (the wizard on an empty realm) and one Settings window on GET and POST /settings (air-gapped, model, worker answering, own budget warning; checked by g5_live.sh).
Then: the Admin center window (people, roles, desktop budgets). Its other mockup pages are no longer shown in that window.


| Screen | Features | Backing | Route | Adapter file | Note |
|---|---|---|---|---|---|
| au/ask | ask, engines, models | stand-in | POST /model/ask, POST /say | aurora_contracts/adapters/agentverse.py | mockup data on screen; the typed request goes to POST /say but the reply is dropped, and no model answer is shown |
| au/inbox | inbox | partly live | GET /inbox | aurora_slice/places.py | Decide holds and the Buzz group are live; mail and chat connectors are drop-file stand-ins; sorting is a fixed rule; no reply |
| au/decide | decide, safety | live | GET /board, POST /decide |  | holds and decided items come from /board on load and every 2 s; no mockup cards (screens_check.js) |
| au/artifacts | artifacts | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no artifact service |
| au/people | people | live | GET /team | aurora_contracts/adapters/buzz.py | members of the Buzz groups this person can see; no mockup people (team_check.js) |
| au/team | agents | live | GET /team | aurora_contracts/adapters/buzz.py | agents and their Buzz groups (team_check.js) |
| au/groups | groups | live | GET /team, POST /team/group, /team/member, /team/post | aurora_contracts/adapters/buzz.py | private streams only; threads, reactions, direct messages, and forums are not served (team_check.js) |
| au/meetings | meetings, events | live | GET /meetings, POST /meeting/start, /meeting/invite, /meeting/token | aurora_contracts/adapters/livekit.py | rooms and joins are live; no human sound or video; the agent media client is a stand-in (team_check.js) |
| au/calendar | calendar | partly live | GET and POST /calendar, POST /calendar/find | aurora_slice/places.py | bookings and meeting joins are live; work calendars are drop-file stand-ins; no outward sync, no invitations |
| au/now | activity | live | GET /board, POST /say |  | the Work board: every job of this desktop from /board; no mockup cards (screens_check.js) |
| au/live | wall, workers | stand-in |  | aurora_contracts/adapters/noca.py | mockup data on screen; the worker is a stand-in |
| au/scheduled | flows | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no routine service |
| au/done | activity | live | GET /board |  | the Done column of the Work board; a queued job is shown waiting, not Done (screens_check.js) |
| au/improved | evolve | stand-in |  |  | mockup data on screen; Evolve is not built |
| au/projects | projects | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; AgentVerse projects are not connected |
| au/files | files | stand-in | GET and POST /files | aurora_slice/places.py | real AgentVerse adapter; project homes are folders on this server, one per desktop, no AgentVerse running |
| admin/overview | admincenter, workspace | stand-in | GET /workspace |  | mockup data on screen; workspace totals are served but not shown |
| admin/people | admincenter, identity | live | GET /admin |  | people read from Keycloak (admin_check.sh); adding, suspending, and guests are not built |
| admin/roles | admincenter, identity | live | GET /admin, POST /admin/role, POST /admin/decide |  | role change held, approved, set in Keycloak; old tokens refused at once (admin_check.sh) |
| admin/permissions | admincenter, identity, safety | stand-in |  |  | mockup data on screen; permission rules are enforced in code but not listed by any route |
| admin/desktops | admincenter, desktops, budgets | live | GET /admin, POST /budget, POST /decide |  | spend and budget per desktop, change held in Decide (admin_check.sh); creating a desktop is not built |
| admin/agents | admincenter, agents, autonomy | stand-in |  |  | mockup data on screen; earned autonomy is not served |
| admin/devices | admincenter, devices | stand-in |  |  | mockup data on screen; no device registry |
| admin/policies | admincenter, autonomy, network, safety | stand-in | POST /say | aurora_contracts/adapters/nemo.py | mockup data on screen; settings change by sentence on /say; the screen neither reads nor sends them |
| admin/signin | identity, admincenter | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; sign-in is real Keycloak, the page is not read from it |
| admin/compliance | compliance, admincenter | stand-in |  |  | mockup data on screen; no retention or hold service |
| admin/licences | admincenter, compliance | stand-in |  |  | mockup data on screen; no licence route |
| admin/audit | admincenter, ledger | stand-in | GET /state |  | mockup data on screen; the signed Ledger is in /state and /workspace but this audit list is not filled from it |
| admin/orgchart | orgchart | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; no directory route |
| setup/0 | setup, languages, scapes | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/1 | setup, personal | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/2 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/3 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/4 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/5 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/6 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/7 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/8 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/9 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/10 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/11 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/12 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/13 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| setup/14 | setup | stand-in | POST /setup |  | served at /setup on an empty realm: name, desktops, people, model, and air-gap are saved; the other choices are not |
| settings/me | settings, personal | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/aurora | settings, autonomy, voice | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/desktops | settings, desktops | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/comm | settings, channels | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/apps | settings, store, opcap | stand-in | GET /settings, POST /settings | aurora_contracts/adapters/agentverse.py | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/privacy | settings, airgap, compliance | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/system | settings, updates, backups | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/setup | settings, setup | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| settings/workspace | settings, workspace | stand-in | GET /settings, POST /settings |  | one live window replaces the mockup sections: 4 settings are read and changed; this section's controls are not shown |
| store/discover | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/business | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/cert | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/all | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/cat | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/installed | store | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| store/updates | store, updates | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no store adapter route |
| app/widgets | widgets | live | GET /board |  | the Work and Decisions widgets read /board; other widgets are mockup data |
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
| app/ledger | ledger, budgets | live | GET /board |  | spend by job, desktop budget, and the last 60 signed entries with the head; POST /budget exists, no control on the screen yet |
| app/airgap | airgap, network | stand-in | POST /say |  | mockup data on screen; air-gap is enforced by the service; the screen does not read or set it |
| app/sxapp | store, gate | stand-in |  | aurora_contracts/adapters/agentverse.py | mockup data on screen; no app registry served |
| app/sxgate | gate, safety | stand-in |  | aurora_contracts/adapters/hover.py | mockup data on screen; the gate runs in the service; its capability list is not served |
| panel/login-gate | identity, scapes | stand-in |  | aurora_contracts/adapters/keycloak.py | mockup data on screen; the Enter button is not a sign-in; the token comes from outside the page |
| panel/top-bar | search, desktops | stand-in | GET /desktops |  | mockup data on screen; desktop name, badge, and clock are the mockup's own |
| panel/home-hello | scapes, fidelity | stand-in |  |  | the browser's clock only |
| panel/simple-mode | ask, decide, personal | live | GET /board, POST /decide |  | job and decision lists are filled from /board; other cards are mockup data; not checked in a browser |
| panel/desktop-widgets | widgets | stand-in |  |  | mockup data on screen |
| panel/dock | workspace | stand-in |  |  | mockup data on screen; navigation |
| panel/chat-bar | ask, voice | stand-in |  |  | mockup data on screen; counts and messages are the mockup's own |
| panel/command-bar | ask, search, operability | live-input | POST /say |  | text that matches no mockup command is sent to POST /say |
| panel/toasts | events | stand-in |  |  | mockup data on screen; bridge toasts for refusals and holds are not captured by this walk |
| panel/notifications | events, channels | stand-in |  |  | mockup data on screen |
| panel/time-of-day | scapes | stand-in |  |  | browser only, no data |
