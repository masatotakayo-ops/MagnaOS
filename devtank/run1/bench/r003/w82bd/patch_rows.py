import re
s=open("make_master.py").read()
C='BZ+"buzz-core/src/channel.rs"'; D='BZ+"buzz-db/src/store/dm.rs"'; G='BZ+"buzz-relay/src/handlers/groups.rs"'; A='BZ+"buzz-relay/src/handlers/channel_authz.rs"'; K='BZ+"buzz-core/src/kind.rs"'
P='"bench/r003/w82bd/out/result.txt"'
new=f'''row("people","partial","Buzz + AURORA Bridge","Relay /events and /query; kinds profile 0, presence, DM open 41010 (at most 9 people, caller included; agents not counted)",
    [WS(), QUERY(), ref({K}, r"const KIND_DM_OPEN"), ref({D}, r"pub const MAX_DM_PEOPLE"), ref({D}, r"let direct = participants.len\\(\\) == 2"), ref(BZ+"buzz-core/src/verification.rs", r"^pub fn verify_event"), {P}],
    "Missing: AURORA client screen, key custody tied to the company sign-in, and the mockup picker cap (9 others) must become 8. "+NB+".")
row("agents","partial","Buzz + AgentVerse agents + AURORA Bridge","kind 10100 sets channel_add_policy owner_only; kind 9000 role bot signed by the AURORA service key; 1:1 DM 41010; GET and POST /agents/api/agents",
    [ref({K}, r"const KIND_AGENT_PROFILE: u32"), ref({A}, r"^pub fn decide_channel_add_policy"), ref({D}, r"let direct = participants.len\\(\\) == 2"), ref({K}, r"KIND_NIP29_PUT_USER: u32"), ag("/agents/api/agents"), {P}],
    "Missing: AURORA Bridge (holds each agent key, records the service key as owner before any add, sets owner_only, checks role and clearance, then adds) and categories. "+NB+".")
row("groups","partial","Buzz + AURORA Bridge","kind 9007 with channel_type stream or forum (never group); put 9000, remove 9001, members 39002, admins 39001; canvas 40100; forum post 45001",
    [ref({K}, r"KIND_NIP29_CREATE_GROUP: u32"), ref({C}, r"^pub enum ChannelType"), ref({G}, r"const GROUP_PEOPLE_ONLY"), ref({K}, r"KIND_NIP29_PUT_USER: u32"), ref({K}, r"const KIND_CANVAS: u32"), ref({K}, r"const KIND_FORUM_POST: u32"), ref("buzz/NOSTR.md", r"Group roles \\(kind:39003\\)"), {P}],
    "Buzz type group is a people-only directory list (use it for sign-in groups such as Plant-Leads), not an AURORA Group. Kind 39003 is not emitted. Missing: AURORA client screen. "+NB+".")
'''
i=s.index('row("people"'); j=s.index('row("meetings"')
s=s[:i]+new+s[j:]
open("make_master.py","w").write(s)
