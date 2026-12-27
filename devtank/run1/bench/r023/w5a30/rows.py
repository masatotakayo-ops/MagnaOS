# Source of the inventory: one line per screen. Writes rows.json and INVENTORY.md.
# screen | features | backing | route the screen uses (live) or that exists but is not called | adapter file | reason
import json
S,L,I='stand-in','live','live-input'
ST,SAY='GET /state','POST /say'
NW='mockup data on screen; '
T=f"""
au/ask|ask,engines,models|{S}|POST /model/ask,{SAY}|agentverse|{NW}the typed request goes to POST /say but the reply is dropped, and no model answer is shown
au/inbox|inbox|{S}||buzz|{NW}no mail or chat connector is served; aurora_slice/mail.py is a mock
au/decide|decide,safety|{L}|{ST},{SAY},POST /decide||held items come from /state after an action in this page; the mockup's own cards stay below them; a reload shows none
au/artifacts|artifacts|{S}||agentverse|{NW}no artifact service
au/people|people|{S}||buzz|{NW}the Buzz relay runs on the stack but no route lists people
au/team|agents|{S}||buzz|{NW}no route lists agents
au/groups|groups|{S}||buzz|{NW}Buzz groups are created and posted to, but no route reads them
au/meetings|meetings,events|{S}|POST /meeting/token|livekit|{NW}token route and join webhook exist; the screen calls neither
au/calendar|calendar|{S}|||{NW}no calendar connector
au/now|activity|{L}|{ST},{SAY}||the job card is a copy of a mockup card with the server's id and text; other cards are mockup data
au/live|wall,workers|{S}||noca|{NW}the worker is a stand-in
au/scheduled|flows|{S}||agentverse|{NW}no routine service
au/done|activity|{L}|{ST},{SAY}||shows the server job id after an action; also shows it as Done while the server still holds it queued (drift.txt)
au/improved|evolve|{S}|||{NW}Evolve is not built
au/projects|projects|{S}||agentverse|{NW}AgentVerse projects are not connected
au/files|files|{S}||agentverse|{NW}file adapter not served
admin/overview|admincenter,workspace|{S}|GET /workspace||{NW}workspace totals are served but not shown
admin/people|admincenter,identity|{S}||keycloak|{NW}no directory route; people live in Keycloak
admin/roles|admincenter,identity|{S}||keycloak|{NW}no directory route
admin/permissions|admincenter,identity,safety|{S}|||{NW}permission rules are enforced in code but not listed by any route
admin/desktops|admincenter,desktops|{S}|GET /desktops||{NW}the route lists the caller's desktops; the screen does not call it
admin/agents|admincenter,agents,autonomy|{S}|||{NW}earned autonomy is not served
admin/devices|admincenter,devices|{S}|||{NW}no device registry
admin/policies|admincenter,autonomy,network,safety|{S}|{SAY}|nemo|{NW}settings change by sentence on /say; the screen neither reads nor sends them
admin/signin|identity,admincenter|{S}||keycloak|{NW}sign-in is real Keycloak, the page is not read from it
admin/compliance|compliance,admincenter|{S}|||{NW}no retention or hold service
admin/licences|admincenter,compliance|{S}|||{NW}no licence route
admin/audit|admincenter,ledger|{S}|{ST}||{NW}the signed Ledger is in /state and /workspace but this audit list is not filled from it
admin/orgchart|orgchart|{S}||keycloak|{NW}no directory route
""" + "".join(f"setup/{i}|setup{',languages,scapes' if i==0 else ''}{',personal' if i==1 else ''}|{S}|||{NW}the wizard writes nothing to the server\n" for i in range(15)) + f"""
settings/me|settings,personal|{S}|||{NW}no settings read route
settings/aurora|settings,autonomy,voice|{S}|{SAY}||{NW}some settings change by sentence; the page does not show server values
settings/desktops|settings,desktops|{S}|GET /desktops||{NW}route exists, not called
settings/comm|settings,channels|{S}|||{NW}no notification service
settings/apps|settings,store,opcap|{S}||agentverse|{NW}no app registry served
settings/privacy|settings,airgap,compliance|{S}|{SAY}||{NW}air-gap changes by sentence; the toggle is not wired
settings/system|settings,updates,backups|{S}|||{NW}no system service
settings/setup|settings,setup|{S}|||{NW}wizard state is not stored
settings/workspace|settings,workspace|{S}|GET /workspace||{NW}route exists, not called
store/discover|store|{S}||agentverse|{NW}no store adapter route
store/business|store|{S}||agentverse|{NW}no store adapter route
store/cert|store|{S}||agentverse|{NW}no store adapter route
store/all|store|{S}||agentverse|{NW}no store adapter route
store/cat|store|{S}||agentverse|{NW}no store adapter route
store/installed|store|{S}||agentverse|{NW}no store adapter route
store/updates|store,updates|{S}||agentverse|{NW}no store adapter route
app/widgets|widgets|{L}|{ST},{SAY}||the Work widget repeats the bridge's job card; other widgets are mockup data
app/stage|workers,wall,fidelity|{S}||noca|{NW}sealed worker screen needs NOCA; not run here
app/opcap|opcap,operability|{S}|||{NW}no capability registry served
app/learn|teach,opcap|{S}||openshell|{NW}learning sandbox not built
app/sovconn|models,engines|{S}|POST /model/ask|agentverse|{NW}the model address is one environment setting
app/engines|engines,models|{S}||agentverse|{NW}engines not connected
app/passwords|passwords|{S}|||{NW}no vault
app/updates|updates|{S}|||{NW}no update service
app/backups|backups|{S}|||{NW}no backup service
app/channels|channels|{S}|||{NW}no notification service
app/devices|devices|{S}||tauri|{NW}no device registry
app/huddles|meetings,voice|{S}|POST /meeting/token|livekit_agents|{NW}opens the meetings view
app/integrations|integrations|{S}|||{NW}no Teams, Zoom, or Webex connector; not run here
app/voice|voice,languages|{S}||livekit_agents|{NW}no speech service on the stack
app/deskagent|deskagent|{S}||freefall|{NW}runs on the user's computer; Skyfall not run here
app/vscode|vscode|{S}||agentverse|{NW}no project containers
app/terminal|terminal|{S}||agentverse|{NW}no project containers
app/mcp|mcp|{S}||agentverse|{NW}no MCP route
app/convos|search,ask|{S}|||{NW}no conversation store
app/ledger|ledger,budgets|{S}|{ST},POST /budget||{NW}spend and limit are in /state and POST /budget works; the screen calls neither
app/airgap|airgap,network|{S}|{SAY}||{NW}air-gap is enforced by the service; the screen does not read or set it
app/sxapp|store,gate|{S}||agentverse|{NW}no app registry served
app/sxgate|gate,safety|{S}||hover|{NW}the gate runs in the service; its capability list is not served
panel/login-gate|identity,scapes|{S}||keycloak|{NW}the Enter button is not a sign-in; the token comes from outside the page
panel/top-bar|search,desktops|{S}|GET /desktops||{NW}desktop name, badge, and clock are the mockup's own
panel/home-hello|scapes,fidelity|{S}|||the browser's clock only
panel/simple-mode|ask,decide,personal|{L}|{ST},{SAY}||the finished or running server job appears in the lists after an action; counts and other cards are mockup data
panel/desktop-widgets|widgets|{S}|||{NW}
panel/dock|workspace|{S}|||{NW}navigation
panel/chat-bar|ask,voice|{S}|||{NW}counts and messages are the mockup's own
panel/command-bar|ask,search,operability|{I}|{SAY}||text that matches no mockup command is sent to POST /say
panel/toasts|events|{S}|||{NW}bridge toasts for refusals and holds are not captured by this walk
panel/notifications|events,channels|{S}|||{NW}
panel/time-of-day|scapes|{S}|||browser only, no data
"""
rows={}
for line in [x for x in T.split('\n') if x.strip()]:
    sc,f,b,r,a,why=[x.strip() for x in line.split('|')]
    assert sc not in rows,sc
    rows[sc]={'features':f.split(','),'backing':b,'routes':[x for x in r.split(',') if x],'adapter':a and f'aurora_contracts/adapters/{a}.py','reason':why.rstrip('; ')}
no_screen={}
json.dump({'rows':rows,'no_screen':no_screen},open('rows.json','w'),indent=1)
md=['# Screen inventory (master E0117)','','Routes on a stand-in row exist on the stack but the screen does not use them.','','| Screen | Features | Backing | Route | Adapter file | Note |','|---|---|---|---|---|---|']
md+=[f"| {k} | {', '.join(v['features'])} | {v['backing']} | {', '.join(v['routes'])} | {v['adapter']} | {v['reason']} |" for k,v in rows.items()]
open('INVENTORY.md','w').write('\n'.join(md)+'\n'); print(len(rows),'rows')
