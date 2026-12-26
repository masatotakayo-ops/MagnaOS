use std::collections::HashSet;
use std::str::FromStr;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ChannelJoinRole {
    /// New people become members. The default, and today's behavior.
    Member,
    /// New people become guests: they can read and leave, not write.
    Guest,
    // There is deliberately no `Writer`: a write-only member is granted by an
    // owner or admin, never by joining. `FromStr` rejects "writer".
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MemberPutDenial {
    /// A non-member tried to add someone to a private channel.
    NotAMember,
    /// A non-elevated actor asked for owner or admin.
    ElevatedRoleGrant,
    /// A non-elevated actor tried to grant the write-only `writer` role.
    WriterGrant,
    /// Only an owner may grant ownership or change an owner's role.
    OwnershipChange,
    /// A guest or writer, or a non-member where joining does not give
    /// `member`, tried to add someone else. Adding people is a full-channel
    /// write ([`MemberRole::can_write_channel`]).
    GuestCannotAdd,
    /// A non-member adding themselves asked for a role above `join_role`.
    SelfJoinAboveJoinRole,
    /// The actor may not change the target's active role.
    RoleChange,
    /// The channel has `admin_adds` on and the actor is not an owner or
    /// admin: they may not admit anyone, themselves included, or change a
    /// role.
    AdminOnlyAdds,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum MemberRole {
    /// Full control — can manage members and delete the channel.
    Owner,
    /// Can manage members and channel settings.
    Admin,
    /// Standard participant.
    Member,
    /// Read-only external participant.
    Guest,
    /// Automated agent or integration (not in the role hierarchy).
    Bot,
    /// Write-only participant, for integrations that post into a private
    /// channel. It can post chat messages, reply, react, and edit or delete its
    /// own events, and it can leave. It cannot read the channel: no events,
    /// member list, metadata, search, canvas, git or huddles, and no channel
    /// content is pushed to it. Membership notices about its own membership
    /// (kinds 44100 and 44101) are still delivered. Only an owner or admin
    /// grants it. Not in the role hierarchy.
    Writer,
}

impl FromStr for ChannelJoinRole {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s {
            "member" => Ok(Self::Member),
            "guest" => Ok(Self::Guest),
            other => Err(format!("unknown channel join role: {other:?}")),
        }
    }
}

impl FromStr for MemberRole {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s {
            "owner" => Ok(Self::Owner),
            "admin" => Ok(Self::Admin),
            "member" => Ok(Self::Member),
            "guest" => Ok(Self::Guest),
            "bot" => Ok(Self::Bot),
            "writer" => Ok(Self::Writer),
            other => Err(format!("unknown member role: {other:?}")),
        }
    }
}

impl ChannelJoinRole {
    /// Canonical string representation (matches the DB column and Nostr tags).
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::Member => "member",
            Self::Guest => "guest",
        }
    }

    /// Parse a stored value for an authorization decision. An unknown value
    /// is treated as [`ChannelJoinRole::Guest`], so it can never widen access.
    pub fn parse_fail_closed(value: &str) -> Self {
        value.parse().unwrap_or(Self::Guest)
    }

    /// The [`MemberRole`] this setting gives a new person.
    pub fn member_role(&self) -> MemberRole {
        match self {
            Self::Member => MemberRole::Member,
            Self::Guest => MemberRole::Guest,
        }
    }

    /// Whether a non-member who adds themselves may ask for `requested`.
    /// A joiner may ask for `join_role` or a lower role, never a higher one.
    /// `Bot` has member permissions, so it counts as `Member` here.
    pub fn allows_self_join_as(&self, requested: MemberRole) -> bool {
        match requested {
            MemberRole::Guest => true,
            MemberRole::Member | MemberRole::Bot => *self == Self::Member,
            // Only an owner or admin grants `writer`; no self-join gives it.
            MemberRole::Owner | MemberRole::Admin | MemberRole::Writer => false,
        }
    }
}

impl MemberRole {
    /// Canonical string representation (matches DB enum and Nostr tags).
    pub fn as_str(&self) -> &'static str {
        match self {
            Self::Owner => "owner",
            Self::Admin => "admin",
            Self::Member => "member",
            Self::Guest => "guest",
            Self::Bot => "bot",
            Self::Writer => "writer",
        }
    }

    /// Elevated roles that only existing owners/admins may grant.
    pub fn is_elevated(&self) -> bool {
        matches!(self, Self::Owner | Self::Admin)
    }

    /// Whether a membership with this role carries read authority: events,
    /// member list, metadata, search, canvas, git, huddles, push and
    /// notifications. Every role except [`MemberRole::Writer`] does. A writer
    /// still reads whatever a non-member reads in an open channel; that comes
    /// from the channel being open, not from the membership.
    pub fn can_read(&self) -> bool {
        !matches!(self, Self::Writer)
    }

    /// Whether this role may post chat messages and replies, react, and edit
    /// or delete its own events. Every role except [`MemberRole::Guest`] may,
    /// and a bot counts as a member. This is the narrow write authority a
    /// [`MemberRole::Writer`] has; topic, adding people, git push, canvas and
    /// the rest of a channel's writes need [`MemberRole::can_write_channel`].
    pub fn can_post(&self) -> bool {
        !matches!(self, Self::Guest)
    }

    /// Whether this role may do every channel write: what [`Self::can_post`]
    /// allows plus change topic, add people, push to git, edit canvas, save
    /// workflows and join huddles. The same in every channel: a guest or
    /// writer may not, and a bot counts as a member.
    pub fn can_write_channel(&self) -> bool {
        !matches!(self, Self::Guest | Self::Writer)
    }

    /// Whether an actor whose active role is `actor` may change another
    /// active member's role from `current` to `requested`.
    ///
    /// Owners may make any change (the last-owner rule is checked separately).
    /// Admins may change roles other than owner, but cannot grant ownership.
    /// Any other active member who may write in the channel
    /// ([`Self::can_write_channel`]) may make a guest a member: the same
    /// authority they have to add a new member. This holds for agents too; a
    /// later restricted-agent level may limit it. Nobody else may change a
    /// role; a guest or writer cannot promote anyone, including themselves.
    ///
    /// Granting `writer`, and changing a writer's role, is for an owner or
    /// admin only (never a member, who may still promote a guest).
    pub fn may_change_role(
        actor: Option<MemberRole>,
        current: MemberRole,
        requested: MemberRole,
    ) -> bool {
        let Some(actor) = actor else {
            return false;
        };
        actor == Self::Owner
            || (actor == Self::Admin && current != Self::Owner && requested != Self::Owner)
            || (actor.can_write_channel()
                && current == Self::Guest
                && matches!(requested, Self::Member | Self::Bot))
    }

    /// Numeric permission level for authorization comparisons.
    ///
    /// Higher = more privileged. Bot and Writer return 0 (must use explicit
    /// grants). Never use it to decide read access: use [`Self::can_read`].
    /// Use `role.permission_level() >= required.permission_level()` for checks.
    pub fn permission_level(self) -> u8 {
        match self {
            Self::Owner => 4,
            Self::Admin => 3,
            Self::Member => 2,
            Self::Guest => 1,
            Self::Bot | Self::Writer => 0,
        }
    }

    /// Returns true if this role meets or exceeds the required role's permission level.
    ///
    /// Bot never meets any requirement (returns false for all non-Bot requirements).
    /// Writer meets only a requirement of Writer: it never passes `Guest`, so a
    /// "guest or better" check cannot grant it read access.
    pub fn has_at_least(self, required: MemberRole) -> bool {
        if self == Self::Writer || required == Self::Writer {
            return self == required;
        }
        self.permission_level() >= required.permission_level()
    }
}

#[derive(Clone, Copy)]
pub struct MemberPut<'a> {
    /// Whether the channel is private.
    pub private: bool,
    /// The channel's `join_role`.
    pub join_role: ChannelJoinRole,
    /// The channel's `admin_adds` setting: only owners and admins may add
    /// people or change roles, and nobody may join on their own.
    pub admin_adds: bool,
    /// The actor's active role, or `None` when the actor is not a member.
    pub actor_role: Option<MemberRole>,
    /// Whether the actor is adding themselves.
    pub target_is_actor: bool,
    /// The target's active stored role, or `None` when the target is not an
    /// active member. A soft-removed row is not an active role.
    pub target_role: Option<&'a str>,
    /// The role the event asks for, or `None` when it has no `role` tag.
    pub requested: Option<MemberRole>,
}

pub fn decide_member_put(put: MemberPut<'_>) -> Result<MemberRole, MemberPutDenial> {
    let actor_elevated = put.actor_role.is_some_and(|role| role.is_elevated());
    if put.private && put.actor_role.is_none() {
        return Err(MemberPutDenial::NotAMember);
    }
    if put.requested == Some(MemberRole::Writer) && !actor_elevated {
        // Granting the write-only role, to someone new or as a role change, is
        // for owners and admins. A self-join never gets it either.
        return Err(MemberPutDenial::WriterGrant);
    }
    // A writer never adds anyone else, and is refused before every check that
    // reads the target's row, `admin_adds` included. A writer reads no roster,
    // so its denial must not depend on whether the target has a row, or the
    // refusal text tells it who is in the channel. (A guest reads the roster,
    // so its refusals keep their usual order.)
    if !put.target_is_actor && put.actor_role == Some(MemberRole::Writer) {
        return Err(MemberPutDenial::GuestCannotAdd);
    }
    if put.admin_adds && !actor_elevated {
        // A member's put that leaves an active member's role as it is stays
        // idempotent; anything else is an admission or a role change. A
        // non-member writes nothing here, as `non_member_may_post` says.
        let unchanged = put.actor_role.is_some()
            && put.target_role.is_some_and(|current| {
                put.requested
                    .is_none_or(|requested| requested.as_str() == current)
            });
        if !unchanged {
            return Err(MemberPutDenial::AdminOnlyAdds);
        }
    }

    if put.target_is_actor && put.actor_role.is_none() {
        // A joiner (open channels only; private ones are refused above).
        if put
            .requested
            .is_some_and(|role| !put.join_role.allows_self_join_as(role))
        {
            return Err(MemberPutDenial::SelfJoinAboveJoinRole);
        }
    } else if put.target_role.is_none()
        && put.requested.is_some_and(|role| role.is_elevated())
        && !actor_elevated
    {
        // Granting an elevated role to a new member. An active member's role
        // change is decided by `may_change_role` below.
        return Err(MemberPutDenial::ElevatedRoleGrant);
    }
    if !put.target_is_actor {
        let may_add = match put.actor_role {
            Some(role) => role.can_write_channel(),
            None => !put.admin_adds && put.join_role == ChannelJoinRole::Member,
        };
        if !may_add {
            return Err(MemberPutDenial::GuestCannotAdd);
        }
    }

    if put.actor_role != Some(MemberRole::Owner)
        && put.requested.is_some_and(|requested| {
            put.target_role != Some(requested.as_str())
                && (put.target_role == Some("owner") || requested == MemberRole::Owner)
        })
    {
        return Err(MemberPutDenial::OwnershipChange);
    }

    let Some(current) = put.target_role else {
        return Ok(put.requested.unwrap_or(put.join_role.member_role()));
    };
    let Some(requested) = put.requested else {
        // No role tag: an active member keeps their role.
        return current.parse().map_err(|_| MemberPutDenial::RoleChange);
    };
    if current == requested.as_str() {
        return Ok(requested);
    }
    // A stored role this build does not know is changed only by an elevated
    // actor.
    match current.parse::<MemberRole>() {
        Ok(current) if MemberRole::may_change_role(put.actor_role, current, requested) => {
            Ok(requested)
        }
        Ok(_) => Err(MemberPutDenial::RoleChange),
        Err(_) if actor_elevated => Ok(requested),
        Err(_) => Err(MemberPutDenial::RoleChange),
    }
}

#[derive(Debug, PartialEq)]
pub enum ChannelAuthzError { PolicyOwnerOnlyNoOwner, PolicyOwnerOnlyDenied, PolicyNobody }

pub fn decide_channel_add_policy(
    policy: &str,
    owner: Option<&[u8]>,
    actor: &[u8],
) -> Result<(), ChannelAuthzError> {
    match policy {
        "owner_only" => {
            let owner = owner.ok_or(ChannelAuthzError::PolicyOwnerOnlyNoOwner)?;
            if actor != owner {
                return Err(ChannelAuthzError::PolicyOwnerOnlyDenied);
            }
            Ok(())
        }
        "nobody" => Err(ChannelAuthzError::PolicyNobody),
        _ => Ok(()),
    }
}

pub(crate) const GROUP_PEOPLE_ONLY: &str = "a group's members must be people, not agents";

pub(crate) const GROUP_NO_WRITERS: &str = "a group has no writer role";

pub(crate) fn put_error(
    requested: Option<MemberRole>,
    agent_owner: Option<&[u8]>,
) -> Option<&'static str> {
    if requested == Some(MemberRole::Writer) {
        return Some(GROUP_NO_WRITERS);
    }
    (requested == Some(MemberRole::Bot) || agent_owner.is_some()).then_some(GROUP_PEOPLE_ONLY)
}

pub const MAX_DM_PEOPLE: usize = 9;

fn count_people(members: &[&[u8]], agents: &HashSet<Vec<u8>>) -> usize {
    members.iter().filter(|pk| !agents.contains(**pk)).count()
}

fn is_direct(participants:&[&[u8]], created_by:&[u8])->bool {
    let direct = participants.len() == 2 && participants.contains(&created_by);
    direct
}
