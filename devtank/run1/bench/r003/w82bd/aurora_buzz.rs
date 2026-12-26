// AURORA -> Buzz contract. Default deny: intents and key classes are closed enums (an unhandled
// variant fails the build); a key with no class is refused.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Key { Person, Agent { registered_owner: bool }, Service, Unknown }

#[derive(Clone, Copy, Debug)]
pub enum Intent { GroupStream, GroupForum, DirectoryList, DirectAgentChat, DirectMessage { people: usize }, AddAgentToGroup, RegisterAgent }

#[derive(Debug, PartialEq)]
pub struct Plan { pub kind: u32, pub channel_type: &'static str, pub signer: &'static str, pub extra: &'static str }

pub fn plan(intent: Intent, member: Key) -> Result<Plan, &'static str> {
    let p = |kind, channel_type, signer, extra| Ok(Plan { kind, channel_type, signer, extra });
    match member {
        Key::Unknown => return Err("unclassified key"),
        // An agent with no recorded owner is a person to Buzz (agents_among), so refuse it.
        Key::Agent { registered_owner: false } => return Err("agent without recorded owner"),
        _ => {}
    }
    let agent = matches!(member, Key::Agent { .. });
    match intent {
        Intent::GroupStream => p(9007, "stream", "person", "p=aurora-service role=admin; classified => visibility=private"),
        Intent::GroupForum => p(9007, "forum", "person", "p=aurora-service role=admin; classified => visibility=private"),
        // Buzz type 'group' is only the sign-in directory list (@Plant-Leads), never an AURORA Group.
        Intent::DirectoryList => if agent { Err("people only") } else { p(9007, "group", "service", "admin_adds on") },
        Intent::DirectAgentChat => if agent { p(41010, "dm", "person", "exactly one p (the agent)") } else { Err("not an agent") },
        Intent::DirectMessage { people } => if people <= 9 { p(41010, "dm", "person", "people incl caller <= 9") } else { Err("over 9 people") },
        Intent::AddAgentToGroup => if agent { p(9000, "stream|forum", "service", "role=bot after AURORA role and clearance check") } else { Err("not an agent") },
        Intent::RegisterAgent => if agent { p(10100, "-", "agent", "owner=aurora-service; channel_add_policy=owner_only") } else { Err("not an agent") },
    }
}
