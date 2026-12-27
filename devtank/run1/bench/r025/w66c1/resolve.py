# Rebuild step 2: resolve the conflicts and make the hand edits. python3 -B resolve.py (after merge.sh)
import re, sys
def read(p): return open("master/" + p).read()
def write(p, s): open("master/" + p, "w").write(s)
def sub(p, old, new, count=1):
    s = read(p)
    if s.count(old) != count: sys.exit("%s: expected %d of %r, found %d" % (p, count, old[:60], s.count(old)))
    write(p, s.replace(old, new))
def conflicts(p, choose):
    s = read(p)
    s, n = re.subn(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> \w+\n", lambda m: choose(m[1], m[2]), s, flags=re.S)
    write(p, s); return n
S, M = "deploy/staging/slice_service.py", "deploy/staging/model.py"
step = sys.argv[1]
if step == "e0126":
    conflicts(S, lambda a, b: "from aurora_slice import answer, board, brand, core, desktops, first_run, meeting, mocks, model, server, verify, web, workspace\nimport keycloak, keycloak_setup\n")
if step == "e0129":
    def pick(a, b):
        if "import keycloak" in a:
            return a.replace("server, verify", "server, settings_api, verify")
        if "first_run.home" in a:     # keep the sign-in, board and setup lines, add the settings page hook and route
            a = a.replace("                if self.headers.get(\"Authorization\") is None:",
                          "                html = settings_api.page(html)\n                if self.headers.get(\"Authorization\") is None:")
            return a.replace("            if u.path not in (\"/state\", \"/board\"):",
                             "            if u.path == \"/settings\":\n                return self._json(200, settings_api.view(top.settings, who[0]))\n            if u.path not in (\"/state\", \"/board\"):")
        if "setup.record.get" in a:   # one setting decides the model (E0129), not the wizard's private record (E0126)
            return b
        sys.exit("unknown conflict: " + a + b)
    assert conflicts(S, pick) == 3
    both = """            if not UP:
                ASKED.append(json.loads(body).get("model"))
            if UP:
                out = upstream("/api/generate", body)
            else:      # the stand-in says which name it was asked for, and which prompt it got
                q = json.loads(body or b"{}")
                asked = q.get("model") or NAME
                out = json.dumps({"model": asked, "done": True, "response": "STAND-IN: no model ran. Asked for %s. Prompt %s received." %
                                  (asked, hashlib.sha256(str(q.get("prompt")).encode()).hexdigest()[:12])}).encode()
"""
    assert conflicts(M, lambda a, b: b if "api/tags" in a else both) == 2
    sub(M, 'STAND_INS = [NAME, "stand-in-b"]        # two names', 'STAND_INS = [NAME, NAME + "-large", "stand-in-b"]        # several names')
    sub("aurora_slice/first_run.py", """            self._note(done=True, workspace""", """            # the wizard's choice is the same setting Settings changes, read at each question
            self.top.settings.set("sys.model", owner, plan["model"], src="settings")
            self._note(done=True, workspace""")
