"""Genome 6: delete each guard in a copy, run tests/test_team.py, and want red. python3 plants.py"""
import os, shutil, subprocess, tempfile
W = os.path.dirname(os.path.abspath(__file__))
PLANTS = [
 ("signature always believed", '        return hashlib.sha256(body).hexdigest() == e["id"] and _sig_ok', '        return True or _sig_ok'),
 ("id not checked against bytes", 'hashlib.sha256(body).hexdigest() == e["id"] and ', ''),
 ("no membership refusal (both)", '    if g is None or not any(m["id"] == p.id for m in g["members"]):', '    g = g or {"name": slug, "members": []}\n    if False:'),
 ("agent posts without a yes", '        app.buzz(agent).call(agent, "post", desktop, args, data_class="internal")\n    except gates.Held', '        app.buzz_mock.as_signer(agent.id)({"kind": 9, "tags": [["h", slug]], "content": text})\n        app.buzz(agent).call(agent, "post", desktop, args, data_class="internal")\n    except gates.Held'),
 ("no look before resending", '            if not there:', '            if True:'),
 ("any person may be added", '    if not set(people) - {p.id} <= on_record(app, p, found) or', '    if'),
 ("another desktop's room", '    if not isinstance(room, str) or not room.startswith(desktop + "-"):', '    if not isinstance(room, str):'),
 ("any group visible to anyone", '        if app.buzz_mock.channel(slug) != d:', '        if False:'),
]
for name, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(W + "/master", t + "/m")
        f = t + "/m/aurora_slice/team.py"
        s = open(f).read()
        assert s.count(old) == 1, name
        s = s.replace(old, new)
        if name.endswith("(both)"):      # the gate's private place is the second guard of the same rule
            s = s.replace('"internal", True, frozenset', '"internal", False, frozenset')
        open(f, "w").write(s)
        r = subprocess.run(["python3", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_team.py"],
                           cwd=t + "/m", capture_output=True, text=True, timeout=200)
        print("%-32s %s  (%s)" % (name, "RED" if r.returncode else "STAYS GREEN", r.stdout.strip().splitlines()[-1]))
