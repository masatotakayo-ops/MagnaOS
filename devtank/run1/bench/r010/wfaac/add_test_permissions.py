
def test_approver_needs_clearance_for_sources_and_agent_taint():
    bot = who("Member", "agent", clearance="confidential")
    for asker, kw in ((who("Member", clearance="confidential"), {"data_class": "confidential"}), (bot, {})):
        g = Gate()
        with pytest.raises(Held) as h:
            g.pass_through(asker, "mail.send", {}, "send", "plant", **kw)
        with pytest.raises(perm.Refused):
            g.approve(h.value.item["id"], perm.Principal("boss", "Owner"))
        g.approve(h.value.item["id"], perm.Principal("boss", "Owner", clearance="confidential"))

def test_approval_does_not_carry_to_a_higher_label():
    g, asker = Gate(), who("Member", clearance="confidential")
    with pytest.raises(Held) as h:
        g.pass_through(asker, "mail.send", {}, "send", "plant")
    token = g.approve(h.value.item["id"], perm.Principal("boss", "Owner"))
    with pytest.raises(perm.Refused):
        g.pass_through(asker, "mail.send", {}, "send", "plant", approval=token, data_class="confidential")
