"""Plant one break at a time in a copy of the master; the front tests must fail each time."""
import os, shutil, subprocess, sys, tempfile
F, A = "aurora_contracts/front.py", "aurora_contracts/adapters/agentverse.py"
BREAKS = [
    (F, 'if h["alg"] != "RS256":', 'if False:'),
    (F, 'if not hmac.compare_digest(', 'if False and hmac.compare_digest('),
    (F, 'audience not in aud', 'False'),
    (F, 'c["iss"] != issuer', 'False'),
    (F, 'not now < c["exp"]', 'False'),
    (F, 'len(roles) != 1', 'not roles'),
    (F, 'verify(token) if token else None', 'perm.Principal("x", "Owner")'),
    (F, 'body, headers = req["body"], {}', 'body, headers = (req["body"] or b"")[:-1] or None, {}'),
    (A, 'rel != rel.strip()', 'False'),
    (A, 'rel.startswith(("/", "~"))', 'rel.startswith("/")'),
    (A, 'raw.encode() if isinstance(raw, str) else raw', '{"content": raw}'),
    (A, '("PUT", "/api/projects/{name}/fs/file")', '("POST", "/api/projects/{name}/fs/file")'),
]
caught = 0
for i, (f, old, new) in enumerate(BREAKS):
    d = tempfile.mkdtemp(); shutil.copytree(sys.argv[1], d + "/m")
    p = d + "/m/" + f; s = open(p).read(); assert s.count(old) == 1, old
    open(p, "w").write(s.replace(old, new))
    r = subprocess.run(["sh", "test.sh", "tests/test_front_http.py", "tests/test_adapters.py"], cwd=d + "/m", capture_output=True)
    caught += r.returncode != 0
    print("caught" if r.returncode else "MISSED", i, old)
    shutil.rmtree(d)
print("%d of %d planted breaks caught" % (caught, len(BREAKS)))
