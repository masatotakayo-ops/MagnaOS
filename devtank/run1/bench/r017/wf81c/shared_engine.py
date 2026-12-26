"""Why one engine per desktop: ask one unchanged engine for its status as a person of another desktop."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "master"))
from aurora_contracts import permissions as perm
from aurora_slice import core
s = core.load_story()
app = core.Slice(s)
lena = perm.Principal("lena", "Member", desktops=frozenset({"plant"}))
pete = perm.Principal("pete", "Member", desktops=frozenset({"finance"}))
app.ask(s["request"], lena)
seen = app.say("show status", pete, "finance")
print(seen)
print("LEAK" if "SolderCo" in seen else "no leak")
