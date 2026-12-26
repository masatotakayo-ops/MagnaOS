p='aurora_contracts/permissions.py'; t=open(p).read()
old='''    if approver.role not in ("Owner", "Admin", "Member"):
        return False
'''
assert old in t; open(p,'w').write(t.replace(old,''))
p='breaks.py'; t=open(p).read()
lines=[l for l in t.split("\n") if 'if approver.role not in' not in l]
t="\n".join(lines).replace("'>= p.expires:', '> p.expires:'","'>= p.expires)', '> p.expires)'")
open(p,'w').write(t)
p='tests/test_adapters.py'; t=open(p).read()
old='("caller relabels the place", BOT, "post", POST, {"target_class": "restricted", "data_class": PER}),'
assert old in t; open(p,'w').write(t.replace(old,'("caller relabels the place", who("Owner"), "post", POST, {"target_class": "open"}),'))
open('tests/test_permissions.py','a').write('''
def test_a_guest_is_never_cleared_for_anything_classified():
    g = who("Guest", clearance="restricted", grants=frozenset({PER}))
    for c in ("internal", "confidential", PER):
        assert not ok(perm.check, g, "read", "plant", data_class=c), c
    assert ok(perm.check, g, "read", "plant")

def test_reading_a_place_needs_its_label():
    assert not ok(perm.check, who("Member"), "read", "plant", target_class=PER)
    assert ok(perm.check, who("Member", grants=frozenset({PER})), "read", "plant", target_class=PER)

def test_entering_a_place():
    open_place, private = perm.Place("plant"), perm.Place("plant", private=True)
    invited = perm.Place("plant", members=frozenset({"u"}))
    assert ok(perm.enter, who("Member"), "plant", open_place)
    assert not ok(perm.enter, who("Member"), "plant", None)
    assert not ok(perm.enter, who("Member"), "plant", perm.Place("finance"))
    assert not ok(perm.enter, who("Owner"), "plant", private)
    assert not ok(perm.enter, who("Guest"), "plant", open_place)
    assert ok(perm.enter, who("Guest"), "plant", invited)
''')
