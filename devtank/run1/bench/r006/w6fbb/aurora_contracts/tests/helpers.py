import hashlib
from aurora_contracts.permissions import Actor, Gate, QUESTIONS
from aurora_contracts.events import Stream

OWNER = Actor("olga", "person", {"*": "owner"}, "restricted")
ADMIN = Actor("adam", "person", {"*": "admin"}, "confidential")
MEMBER = Actor("mia", "person", {"plant": "member"})
VIEWER = Actor("vic", "person", {"plant": "viewer"})
GUEST = Actor("gus", "person", {"plant": "guest"})
AGENT = Actor("agent:a", "agent", {"plant": "admin"}, "restricted", owner=MEMBER)
SAFE = {q: True for q in QUESTIONS}

def sign(actor, h): return hashlib.sha256((actor + "key" + h).encode()).hexdigest()
def stream(): return Stream(sign, lambda a, h, s: s == sign(a, h))

class Recorder:
    def __init__(self): self.calls = []
    def __call__(self, wire, args):
        self.calls.append((wire, args))
        return "ok"
