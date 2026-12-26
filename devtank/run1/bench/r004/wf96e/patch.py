# Replaces the settings and admincenter rows of the E0018 master (copied to master/) with the split rows.
import os,re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
base=open('../../r003/w3751/MASTER.md').read().split('\n')
def kline(path,method):
    # line of the path key in the saved OpenAPI file, so each documentation citation has a line number
    t=open('keycloak-openapi.json').read(); i=t.index('"%s":'%path.replace('/','\\/') if '\\/admin' in t else '"%s"'%path)
    return 'ev/keycloak-openapi.json:%d'%(t.count('\n',0,i)+1)
R='/admin/realms/{realm}'
def row(i,status,comp,iface,ev,note): return f'| {i} | {status} | {comp} | {iface} | {ev} | {note} |'
new={
'settings':row('settings','missing','AURORA settings service over Keycloak and AgentVerse',
 'Of 92 mockup settings, 8 are held today (Keycloak 5: name, email, passkey, passkeys for all, sign-in provider; AgentVerse 3: update channel, backup schedule, snapshots kept), 13 partly, 71 by nothing adopted. Table: ev/split.tsv',
 '; '.join(['ev/split.tsv','AgentVerse-OS/cloudd/src/api.rs:281','AgentVerse-OS/cloudd/src/api.rs:260','AgentVerse-OS/cloudd/src/api.rs:289','AgentVerse-OS/agents/src/main.rs:117','AgentVerse-OS/cloudd/src/api.rs:247',kline(R+'/users/{user-id}','put'),kline(R+'/identity-provider/instances','post'),'ev/reuse/settings.json']),
 'Keycloak (documentation, not run): users, credentials, identity providers, realm policy. AgentVerse: two whole-server documents, backups, update channel, app environment settings; no scopes, locks, history, or undo. AURORA writes the store for 71 settings, the scope and lock rules, search, history, undo, and every write-through. 25 mockup source labels name an adopted component that does not hold the setting (10 AgentVerse, 6 LiveKit, 5 Tauri). Reuse-first: flagsmith (BSD-3-Clause), no for the whole feature.'),
'admincenter':row('admincenter','missing','AURORA Admin center over Keycloak, Buzz, and AgentVerse',
 'Keycloak Admin REST for 10 of 13 pages (users, organisations, groups, roles, authorization services, identity providers, sessions, events); Buzz and AgentVerse for 5. Table: ev/admin.tsv',
 '; '.join(['ev/admin.tsv',kline(R+'/users','get'),kline(R+'/groups','post'),kline(R+'/roles','post'),kline(R+'/clients/{client-uuid}/authz/resource-server/policy/evaluate','post'),kline(R+'/identity-provider/instances','post'),kline(R+'/components','post'),kline(R+'/admin-events','get'),'buzz/crates/buzz-relay/src/router.rs:595','AgentVerse-OS/cloudd/src/api.rs:133','AgentVerse-OS/agents/src/main.rs:161','ev/reuse/admincenter.json']),
 'Keycloak parts rest on its published OpenAPI file (documentation, not run). Keycloak can hold the permission matrix through its authorization services; AURORA still pushes desktops, apps, agents, and data classes in and enforces at the proxy. No manager field (org chart) and no seat licence. AURORA writes all 13 screens, delegated admin per desktop, agent owners and budgets, device list, lock policies, compliance, and one audit trail. AgentVerse has no user accounts.'),
}
out=[new.get(l.split('|')[1].strip(),l) if l.startswith('| ') and len(l.split('|'))>2 else l for l in base]
assert sum(a!=b for a,b in zip(base,out))==2
open('master/MASTER.md','w').write('\n'.join(out))
open('CHANGES.txt','w').write('Replace these two rows in the E0018 master; copy ev/split.tsv, ev/admin.tsv, ev/keycloak-openapi.json.\n'+new['settings']+'\n'+new['admincenter']+'\n')
print('rows replaced 2')
