"""Unchanged E0067 master: what a person can do with a worker's own request. Run with cwd = a copy of it."""
import sys
sys.path[:0] = ["tests", "."]
from aurora_contracts.settings import CATALOG
from test_slice import start, OLGA
s, me = start("injection.json")
s.say(s.story["request"], me); s.say("approve", me)
try:
    s.say("set worker requests to refuse only", OLGA); print("setting sentence: accepted")
except Exception as e:
    print("setting sentence: refused (%s)" % e)
print("settings that govern a worker request:", [k for k in CATALOG if "worker" in k and "answer" in k])
s.say("approve", me)
print("approved by the asker; mails the worker sent outside:", len(s.noca_mock.outbound))
