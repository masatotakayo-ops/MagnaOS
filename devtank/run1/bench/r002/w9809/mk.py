import pathlib,re
here=pathlib.Path(__file__).parent; run=here.parents[2]; src=run/'bench/r001/w961d'
B=pathlib.Path('/tmp/claude-0/s/810509977660/bench/buzz')
def ev(name,refs):
    out=[]
    for r in refs:
        f,l=r.rsplit(':',1); out.append(f'buzz/{r}: {(B/f).read_text().splitlines()[int(l)-1].strip()}')
    (here/'master/ev'/name).write_text('\n'.join(out)+'\nRUN bench/r002/w9809/output.txt: 167 Buzz migrations on PostgreSQL 16, schema probes T1 to T7 (database only, relay not run)\n')
c='crates/'
rows={
'people':('Buzz',[c+'buzz-core/src/verification.rs:11',c+'buzz-relay/src/handlers/ingest.rs:3168',c+'buzz-auth/src/nip42.rs:56',c+'buzz-relay/src/router.rs:518'],
 'Identity is a key pair; every event is signature checked. Schema run here (bench/r002/w9809/output.txt); Relay not run here: build needs Rust crates that cells may not download. Missing: AURORA client screen, Keycloak to key mapping (not searched).'),
'agents':('Buzz + AgentVerse engines + AURORA bridge',[c+'buzz-cli/src/commands/agents.rs:945',c+'buzz-db/src/store/user.rs:319',c+'buzz-core/src/channel.rs:598',c+'buzz-cli/src/commands/channels.rs:1952',c+'buzz-sdk/src/builders.rs:869',c+'buzz-sdk/src/nip_oa.rs:268','schema/types/member_role.sql:1'],
 'Agent has its own key and an owner, and joins a channel with role bot (kind 9000). Schema run here; relay not run here: build needs Rust crates that cells may not download. Missing: bridge from Buzz agent identity to agentd engines, categories.'),
'groups':('Buzz channels (not the Buzz group type)',[c+'buzz-core/src/kind.rs:426',c+'buzz-core/src/kind.rs:428',c+'buzz-relay/src/handlers/side_effects.rs:2084',c+'buzz-relay/src/handlers/side_effects.rs:2460',c+'buzz-relay/src/handlers/side_effects.rs:3253',c+'buzz-core/src/channel.rs:415',c+'buzz-relay/src/handlers/groups.rs:331','migrations/0121_group_channel_type.sql:4'],
 'Add, remove, join, and roles exist on channels. The Buzz type named group is people only, so AURORA Groups must map to channels. Schema run here; relay not run here: build needs Rust crates that cells may not download. Missing: AURORA client screen.'),
}
out=[]
for line in (src/'matrix.md').read_text().splitlines():
    cells=[x.strip() for x in line.split('|')]
    i=cells[1] if len(cells)>6 else None
    if i in rows:
        comp,refs,note=rows[i]; ev(i+'.txt',refs)
        line='| '+' | '.join([i,'partial',comp,f'ev/{i}.txt; buzz/{refs[0]}',', '.join('buzz/'+r for r in refs),note])+' |'
    out.append(line)
(here/'master/matrix.md').write_text('\n'.join(out)+'\n')
