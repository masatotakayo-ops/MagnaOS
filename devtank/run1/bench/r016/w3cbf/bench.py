import sys, time, tempfile
sys.path.insert(0, "master")
from aurora_contracts import gate, identity
from aurora_contracts.ask import intent
from aurora_slice.ledger import WorkLedger, check_folder
from aurora_slice.mocks import MockRealm
def t(name, f, n):
    a = time.perf_counter()
    for i in range(n): f(i)
    print("%s %.4f ms (n=%d)" % (name, (time.perf_counter() - a) * 1000 / n, n))
d = tempfile.mkdtemp(); w = WorkLedger(d)
t("ledger_emit", lambda i: w.emit("job.created", "p1", "plant", job="j%d" % i, data={"id": "j%d" % i}), 100)
t("ledger_check_100_entries", lambda i: check_folder(d), 3)
g = gate.Gate()
t("gate_verdict", lambda i: g.verdict("send", "Allow"), 10000)
t("ask_intent", lambda i: intent("turn on quiet hours at 10 pm"), 10000)
realm = MockRealm()
keys = identity.load_jwks(realm.jwks, {identity.thumbprint(k) for k in realm.jwks["keys"]})
tok = realm.token("p1", now=time.time())
t("token_verify", lambda i: identity.authenticate(tok, keys, realm.issuer, realm.audience, time.time()), 500)
