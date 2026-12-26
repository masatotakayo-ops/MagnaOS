#!/usr/bin/env python3
# Copy named items verbatim from the Buzz clone into buzz_extract.rs (brace matched), record path:line.
import re, sys
B="/tmp/claude-0/s/810509977660/bench/buzz/crates/"
def item(path, head):
    L=open(B+path,encoding="utf-8").read().split("\n")
    i=next(n for n,l in enumerate(L) if re.match(head,l))
    out=[];depth=0;seen=False
    for l in L[i:]:
        out.append(l); c=re.sub(r'//.*','',l); depth+=c.count("{")-c.count("}"); seen|="{" in c
        if (seen and depth==0) or (not seen and c.rstrip().endswith(";")): break
    print(f"{path}:{i+1}\t{out[0].strip()}")
    return "\n".join(out)
C="buzz-core/src/channel.rs"; A="buzz-relay/src/handlers/channel_authz.rs"; G="buzz-relay/src/handlers/groups.rs"; D="buzz-db/src/store/dm.rs"
D_=lambda s:"#[derive(Debug, Clone, Copy, PartialEq, Eq)]\n"+s
src=["use std::collections::HashSet;\nuse std::str::FromStr;"]
for h in ["ChannelJoinRole","MemberPutDenial","MemberRole"]: src.append(D_(item(C,rf"pub enum {h}\b")))
src+=[item(C,r"impl FromStr for ChannelJoinRole"),item(C,r"impl FromStr for MemberRole"),item(C,r"impl ChannelJoinRole"),item(C,r"impl MemberRole"),"#[derive(Clone, Copy)]\n"+item(C,r"pub struct MemberPut<"),item(C,r"pub fn decide_member_put")]
src.append("#[derive(Debug, PartialEq)]\npub enum ChannelAuthzError { PolicyOwnerOnlyNoOwner, PolicyOwnerOnlyDenied, PolicyNobody }")
src.append(item(A,r"pub fn decide_channel_add_policy"))
for h in [r"pub\(crate\) const GROUP_PEOPLE_ONLY",r"(pub\(crate\) )?const GROUP_NO_WRITERS",r"pub\(crate\) fn put_error"]: src.append(item(G,h))
src+=[item(D,r"pub const MAX_DM_PEOPLE"),item(D,r"fn count_people")]
# the 1:1 exemption line, verbatim
L=open(B+D,encoding="utf-8").read().split("\n")
n,line=next((n,l) for n,l in enumerate(L) if "let direct = participants.len() == 2" in l)
print(f"{D}:{n+1}\t{line.strip()}")
src.append("fn is_direct(participants:&[&[u8]], created_by:&[u8])->bool {\n"+line+"\n    direct\n}")
open(sys.argv[1],"w").write("\n\n".join(src)+"\n")
