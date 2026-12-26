"""LIMIT: a person who retypes a bare 'approve' after a restart approves the NEXT question."""
import os, tempfile
from aurora_slice.__main__ import person
from aurora_slice.restore import DurableSlice
import crash
folder = tempfile.mkdtemp()
pid = os.fork()
if pid == 0:
    crash.arm("effect", 1)                       # dies as the worker gets the task, before any reply
    s = DurableSlice(crash.core.load_story(), folder)
    s.say(s.story["request"], person(s.story))
    s.say("approve", person(s.story))
    os._exit(0)
os.waitpid(pid, 0)
s = DurableSlice(crash.core.load_story(), folder)
print("after restart:", s.status())
s.say("approve", person(s.story))                # meant for the start, which was already recorded
print("retyped approve:", s.status())
