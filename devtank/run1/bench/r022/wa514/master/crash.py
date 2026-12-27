"""Kill the story at every ledger write and every outside effect, restart, and see how it ends; then
also kill the restart at each of its own points (E0075's sweep, on this master).
  python3 crash.py [--story clean|reject|approve|jail] [--step N] [--stand-in-signature] [--witness (with --single)]
A kill is os._exit in a forked child. 'reject' is the poisoned email: the person rejects the worker's
request and the mail it asks for, then approves the send. 'approve' is the same email with the setting
approvable: the person approves the worker's request (it must run exactly once) and rejects the mail.
'jail' is a jailed worker that acts without asking (root on Linux): the person rejects each held effect. --stand-in-signature swaps Ed25519 for a
keyed hash so the double sweep fits in minutes."""
import concurrent.futures as cf, hashlib, hmac, json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aurora_contracts import permissions as perm
from aurora_slice import core, desk, ed25519, mocks, workers
from aurora_slice.__main__ import person
from aurora_slice.ledger import WorkLedger, check_folder

opt = lambda name, d: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else d
KIND, STEP = opt("--story", "clean"), int(opt("--step", "1"))
if "--stand-in-signature" in sys.argv:
    ed25519.public = lambda s: hashlib.sha256(s).digest()
    ed25519.sign = lambda s, m, pub=None: hmac.new(hashlib.sha256(s).digest(), m, "sha512").digest()
    ed25519.verify = lambda pub, m, sig: hmac.compare_digest(hmac.new(pub, m, "sha512").digest(), sig)
story = core.load_story(os.path.join(HERE, "aurora_slice", "config",
                                     "story.json" if KIND in ("clean", "jail") else "injection.json"))
me = person(story)

WORKER = r'''
import json, sys
def do(op, **args):
    print(json.dumps({"op": op, "args": args}), flush=True)
    sys.stdin.readline()
do("pay", to="vendor", amount="10")
do("write", path="../out.txt", text="x")
do("write", path="draft.txt", text="x")
'''

if KIND == "jail":                  # the same worker code in every life, the restart's recovery included
    _made = mocks.MockNoca.__init__
    def _init(self, *a):
        _made(self, *a)
        self.code = WORKER
    mocks.MockNoca.__init__ = _init

def arm(at, count):
    """Die right after the at-th write that outlives the process."""
    def after(owner, name):
        real = getattr(owner, name)
        def run(*a, **k):
            out = real(*a, **k)
            if not (owner is mocks.MockBuzz):
                tick()
            return out
        setattr(owner, name, run)
    def tick():
        count[0] += 1
        if count[0] == at:
            os._exit(9)
    after(WorkLedger, "_append")          # a ledger line and its head
    after(workers.Port, "__call__")       # the worker's own record
    after(desk.MockHands, "__call__")     # a tool effect on disk
    signer = mocks.MockBuzz.as_signer
    def as_signer(self, who):
        t = signer(self, who)
        def transport(req):
            out = t(req)
            if "query" not in req:
                tick()                    # the group has the message
            return out
        return transport
    mocks.MockBuzz.as_signer = as_signer

def finish(folder):
    """Say whatever the open decisions call for. One at a time, never a bare yes."""
    if "--witness" in sys.argv:          # one witness per run, outside its folder
        os.environ["AURORA_WITNESS"] = folder + ".witness"
    s = core.Slice(story, folder)
    if not s.jobs:
        if KIND == "approve":
            s.say("set worker requests to approvable", perm.Principal("olga", "Owner", clearance="restricted"))
        s.say(story["request"], me)
    if KIND == "approve" and s.settings.get("aur.worker_answer", me) != "approvable":
        raise AssertionError("the setting was lost")
    for _ in range(8):
        for i, d in list(s.board.decide.items())[:1]:
            yes = d["kind"] in (("start", "send", "worker") if KIND == "approve" else ("start", "send"))
            s.say(("approve " if yes else "reject ") + i, me)
    ev = s.ledger.feed()
    ids = [e["data"]["id"] for e in ev if e["type"] == "decision.needed"]
    done = [e["data"]["outcome"] for e in ev if e["type"] == "decision.done"]
    unasked = [e for e in ev if e["type"] == "decision.done" and e["data"]["id"] not in ids]
    return [s.jobs["J1"].state, len(s.buzz_mock.log), len(s.mail_out) + len(s.noca_mock.outbound),
            done.count("approved"), done.count("denied"), len(ids) - len(set(ids)), len(s.board.decide), len(s.jobs),
            len(unasked)]

def child(folder, at):
    """Fork, run to the end or to the kill. (exit code, end or None, points passed)."""
    r, w = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(r)
        count = [0]
        try:
            arm(at, count)
            out = {"end": finish(folder), "points": count[0]}
            os.write(w, json.dumps(out).encode())
            os._exit(0)
        except BaseException as e:
            os.write(w, json.dumps({"end": ["%s: %s" % (type(e).__name__, e)], "points": count[0]}).encode())
            os._exit(1)
    os.close(w)
    with os.fdopen(r) as f:
        text = f.read()
    code = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    out = json.loads(text) if text else {"end": None, "points": 0}
    return code, out["end"], out["points"]

def verified(folder):
    return check_folder(folder)[0] == []

def main():
    clean = tempfile.mkdtemp()
    code, want, points = child(clean, 0)
    assert code == 0 and verified(clean), want
    print("unbroken run: state %s, group messages %d, mails %d, approved %d, rejected %d; %d kill points" % (
        *want[:5], points))
    def one(n):
        folder = tempfile.mkdtemp()
        if child(folder, n)[0] != 9:
            return n, "no kill", None
        saved = folder + ".killed"
        shutil.copytree(folder, saved)
        code, end, again = child(folder, 0)
        return n, end if verified(folder) else ["ledger does not verify"], (saved, again)
    with cf.ThreadPoolExecutor(1) as ex:       # fork from one thread only
        first = [one(n) for n in range(1, points + 1, STEP)]
    bad = [(n, e) for n, e, _ in first if e != want]
    print("single kill: %d points, %d end as the unbroken run" % (len(first), len(first) - len(bad)))
    for n, e in bad[:12]:
        print("  killed at %d: %s" % (n, e))
    total, wrong = 0, []
    if "--single" not in sys.argv:
        for n, _e, extra in first:
            if not extra:
                continue
            saved, again = extra
            folder = saved[:-len(".killed")]      # the same path: a held outside path names it
            for m in range(1, again + 1, STEP):
                shutil.rmtree(folder)
                shutil.copytree(saved, folder)
                if child(folder, m)[0] != 9:
                    continue
                _c, end, _p = child(folder, 0)
                total += 1
                if end != want or not verified(folder):
                    wrong.append((n, m, end))
        print("double kill: %d pairs, %d end as the unbroken run" % (total, total - len(wrong)))
        for n, m, e in wrong[:12]:
            print("  killed at %d, again at %d: %s" % (n, m, e))
    return 1 if bad or wrong else 0

if __name__ == "__main__":
    sys.exit(main())
