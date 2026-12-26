"""The same typing with and without the rule that an approval names its action: a user who types
"yes" twice. Without the rule "yes" releases whatever is held."""
from aurora_contracts import permissions as perm
from aurora_slice import assistant, core
lena = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
for rule in ("yes releases what is held", "approval names its action"):
    s = core.Slice()
    assistant.say(s, "Send the Line 3 findings to Plant leads", lena)
    for _ in range(2):
        if rule.startswith("yes") and s.decide:
            s.approve(next(iter(s.decide)), lena)
        else:
            try: assistant.say(s, "yes", lena)
            except perm.Refused: pass
    print("%-28s messages sent after 'yes', 'yes': %d" % (rule, len(s.buzz_mock.log)))
