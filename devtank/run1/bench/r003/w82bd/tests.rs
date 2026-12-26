mod aurora_buzz; use aurora_buzz::*;
include!("buzz_extract.rs");
const SVC:&[u8]=b"svc"; const ANA:&[u8]=b"ana";
fn put(private:bool, admin_adds:bool, actor:Option<MemberRole>, me:bool, req:Option<MemberRole>)->Result<MemberRole,MemberPutDenial>{
    decide_member_put(MemberPut{private,join_role:ChannelJoinRole::Member,admin_adds,actor_role:actor,target_is_actor:me,target_role:None,requested:req}) }
fn main(){
    let mut n=0; macro_rules! t{($name:expr,$c:expr)=>{{ let ok=$c; println!("{} {}", if ok{"PASS"}else{"FAIL"}, $name); if !ok{std::process::exit(1)} n+=1; }}}
    use MemberRole::{Admin,Bot,Member};
    t!("service admin adds a bot to a private stream", put(true,false,Some(Admin),false,Some(Bot))==Ok(Bot));
    t!("default 'anyone': a stranger to the agent may add it", decide_channel_add_policy("anyone",Some(SVC),ANA).is_ok());
    t!("owner_only: a person's add of an agent is refused", decide_channel_add_policy("owner_only",Some(SVC),ANA)==Err(ChannelAuthzError::PolicyOwnerOnlyDenied));
    t!("owner_only: the service key's add passes", decide_channel_add_policy("owner_only",Some(SVC),SVC).is_ok());
    t!("open channel: agent self-join skips add policy", put(false,false,None,true,None)==Ok(Member));
    t!("private channel: agent self-join refused", put(true,false,None,true,None)==Err(MemberPutDenial::NotAMember));
    t!("type group refuses a registered agent", put_error(None,Some(SVC))==Some(GROUP_PEOPLE_ONLY));
    t!("type group ACCEPTS an agent with no recorded owner", put_error(None,None).is_none());
    let ids:Vec<Vec<u8>>=(0u8..13).map(|i|vec![i;4]).collect(); let r:Vec<&[u8]>=ids.iter().map(|v|v.as_slice()).collect();
    let none=HashSet::new(); let three:HashSet<Vec<u8>>=ids[9..12].iter().cloned().collect();
    t!("DM of 9 people incl caller allowed", count_people(&r[..9],&none)<=MAX_DM_PEOPLE);
    t!("mockup picker max (9 others + caller = 10) refused", count_people(&r[..10],&none)>MAX_DM_PEOPLE);
    t!("9 people + 3 agents allowed", count_people(&r[..12],&three)<=MAX_DM_PEOPLE);
    t!("1:1 with an agent needs no add policy", is_direct(&r[..2],r[0]));
    t!("group DM with an agent does need it", !is_direct(&r[..3],r[0]));
    // contract
    let a=Key::Agent{registered_owner:true};
    t!("plan: AURORA Group is stream or forum, never type group", plan(Intent::GroupStream,a).unwrap().channel_type=="stream" && plan(Intent::GroupForum,a).unwrap().channel_type=="forum");
    t!("plan: unclassified key refused", plan(Intent::GroupStream,Key::Unknown).is_err());
    t!("plan: unowned agent refused", plan(Intent::AddAgentToGroup,Key::Agent{registered_owner:false}).is_err());
    t!("plan: agent refused in directory list", plan(Intent::DirectoryList,a).is_err());
    t!("plan: DM of 10 people refused", plan(Intent::DirectMessage{people:10},Key::Person).is_err());
    t!("plan: agent add is signed by the service", plan(Intent::AddAgentToGroup,a).unwrap().signer=="service");
    println!("{n} of {n} checks passed");
}
