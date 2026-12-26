# One line per setting that an adopted component HOLDS (H) or holds only PARTLY (P).
# Every setting not listed here is AURORA's to store and enforce. Checks: kc = path and method
# (and schema field) in Keycloak's OpenAPI; src = regex in a bench clone file; store = app manifests.
UR='kc:put /admin/realms/{realm}/users/{user-id}'
RR='kc:put /admin/realms/{realm}'
API='AgentVerse-OS/cloudd/src/api.rs'
DS=('src',API,r'route\("/settings/desktop", get\(desktop_settings_get\)\.put')
MAP={
 'me.name':('H','Keycloak',[UR+'#UserRepresentation.firstName'],''),
 'me.email':('H','Keycloak',[UR+'#UserRepresentation.email'],''),
 'me.passkey':('H','Keycloak',['kc:get /admin/realms/{realm}/users/{user-id}/credentials','kc:put /admin/realms/{realm}/users/{user-id}/execute-actions-email'],'enrol by required action; the user finishes it in the browser'),
 'signin.passkey':('H','Keycloak',[RR+'#RealmRepresentation.webAuthnPolicyPasswordlessPasskeysEnabled'],'realm wide'),
 'sys.sso':('H','Keycloak',['kc:post /admin/realms/{realm}/identity-provider/instances','kc:post /admin/realms/{realm}/components'],'Entra ID and Google as identity providers; Active Directory as a user storage component'),
 'sys.upchan':('H','AgentVerse',[('src',API,r'route\("/updates/channel"')],''),
 'sys.bk':('H','AgentVerse',[('src',API,r'route\("/backups", get\(backups_get\)\.put'),('src','AgentVerse-OS/cloudd/src/backup.rs',r'pub struct BackupConfig')],'enabled, hourly, daily, weekly'),
 'sys.bkkeep':('H','AgentVerse',[('src','AgentVerse-OS/cloudd/src/backup.rs',r'pub restic_keep_daily: u32')],''),
 'desk.plant.clear':('P','Keycloak',['kc:put /admin/realms/{realm}/groups/{group-id}#GroupRepresentation.attributes'],'stores an attribute only; AURORA enforces clearance'),
 'desk.finance.clear':('P','Keycloak',['kc:put /admin/realms/{realm}/groups/{group-id}#GroupRepresentation.attributes'],'same'),
 'desk.personal.clear':('P','Keycloak',['kc:put /admin/realms/{realm}/groups/{group-id}#GroupRepresentation.attributes'],'same'),
 'ws.lang':('P','Keycloak',[RR+'#RealmRepresentation.defaultLocale'],'sign-in pages only, not the AURORA interface'),
 'me.theme':('P','AgentVerse',[DS,('src','AgentVerse-OS/desktop/src/lib/theme.ts',r'/api/settings/desktop')],'one document for the whole server, not per person'),
 'me.npush':('P','AgentVerse',[('src','AgentVerse-OS/agents/src/push.rs',r'pub struct Prefs')],'five event switches, one set for everyone'),
 'aur.model':('P','AgentVerse',[('src','AgentVerse-OS/agents/src/api.rs',r's\["defaults"\] = json!')],'one default for everyone, not per person'),
 'aur.budget':('P','AgentVerse',[('src','AgentVerse-OS/agents/src/api.rs',r'"per_day"')],'daily limit per scope, not per work order'),
 'sys.dagent':('P','Freefall',[('src','freefall/src/freefall/config.py',r'drive_allowed: bool')],'config on that computer, no server setter'),
 'sys.dmode':('P','Freefall',[('src','freefall/src/freefall/config.py',r'dry_run: bool'),('src','freefall/src/freefall/config.py',r'confirmations: bool'),('src','skyfall/swift/Sources/SkyfallSession/AgentTask.swift',r'case look, act')],'config on that computer, no server setter'),
 'sys.skymodel':('P','Skyfall',[('src','skyfall/config/models.lock',r'models Skyfall downloads')],'pinned on the Mac; no server setter'),
 'share.guests':('P','Buzz',[('src','buzz/crates/buzz-core/src/channel.rs',r'^\s+Guest,')],'a guest member role per channel, not a sharing policy'),
 'sys.engine':('P','AgentVerse',[('src','AgentVerse-OS/agents/src/api.rs',r's\["chat"\] = json!\(\{ "route"')],'simple chat route and model only'),
}
# Claims of absence: (label, directory, regex) that must find nothing outside tests.
ABSENT=[
 ('five-question gate (aur.gate is labelled AgentVerse)',['AgentVerse-OS/cloudd/src','AgentVerse-OS/agents/src'],r'five.?question|safety_gate'),
 ('calendar (comm.cal is labelled AgentVerse)',['AgentVerse-OS/cloudd/src','AgentVerse-OS/agents/src'],r'caldav|calendar'),
 ('per-desktop cloud switch (desk.*.cloud is labelled AgentVerse)',['AgentVerse-OS/cloudd/src','AgentVerse-OS/agents/src'],r'allow_cloud|cloud_models|local_only'),
 ('recording consent or captions setting (labelled LiveKit)',['livekit/pkg'],r'consent|caption'),
]
# App settings the mockup lists, against what the store manifest really declares.
STORE={'app.graf.ref':'grafana','app.nc.sync':'nextcloud','app.vs.ext':'code-server'}
# Admin center pages: what Keycloak gives, what AgentVerse (or Buzz) gives, what AURORA writes.
K='kc:';R='/admin/realms/{realm}'
ADMIN={
 'overview':([],[('src',API,r'route\("/monitor"')],'page, approvals queue, device and budget cards'),
 'people':([K+'get '+R+'/users',K+'post '+R+'/users',K+'put '+R+'/users/{user-id}',K+'post '+R+'/organizations/{org-id}/members/invite-user',K+'post '+R+'/users/{user-id}/logout',K+'put '+R+'/users/{user-id}#UserRepresentation.enabled'],[('src','buzz/crates/buzz-relay/src/router.rs',r'/operator/communities/members')],'invite status, suspend that also stops the person\'s agents and sessions, leave flow'),
 'roles':([K+'post '+R+'/groups',K+'post '+R+'/roles',K+'post '+R+'/groups/{group-id}/role-mappings/realm',K+'put '+R+'/users/{user-id}/groups/{groupId}'],[],'the five roles, delegated admin per desktop'),
 'permissions':([K+'get '+R+'/users/{user-id}/role-mappings',K+'post '+R+'/clients/{client-uuid}/authz/resource-server/resource',K+'post '+R+'/clients/{client-uuid}/authz/resource-server/policy',K+'post '+R+'/clients/{client-uuid}/authz/resource-server/policy/evaluate'],[],'the matrix screen, the list of desktops, apps, agents and data classes pushed in as resources, and enforcement at the AURORA proxy'),
 'desktops':([],[('src',API,r'route\("/projects", get')],'desktops themselves, their model rule, their admins'),
 'agents':([],[('src','AgentVerse-OS/agents/src/main.rs',r'/agents/api/settings')],'agent owners, trust levels, per-agent budgets'),
 'devices':([K+'get '+R+'/users/{user-id}/sessions',K+'delete '+R+'/sessions/{session}'],[('src','AgentVerse-OS/agents/src/main.rs',r'/agents/api/push/subscribe')],'device list, remote lock, app update'),
 'policies':([K+'put '+R+'#RealmRepresentation.passwordPolicy'],[],'policies that lock a setting for everyone'),
 'signin':([K+'post '+R+'/identity-provider/instances',K+'post '+R+'/components',K+'put '+R+'/authentication/required-actions/{alias}'],[],'guided forms and a directory status view'),
 'compliance':([K+'get '+R+'/users/{user-id}/consents'],[],'retention, legal holds, eDiscovery, recording consent'),
 'licences':([K+'get '+R+'/users/count'],[],'seat count against a licence, usage view'),
 'audit':([K+'get '+R+'/admin-events',K+'get '+R+'/events',K+'put '+R+'/events/config'],[],'one signed audit trail over all components, export'),
 'orgchart':([K+'get '+R+'/users',K+'get '+R+'/groups/{group-id}/children'],[],'the chart; Keycloak has no manager field, so AURORA defines a user attribute'),
}
