import re
def sub(f, old, new, n=1):
    s = open(f).read(); assert s.count(old) == n, (f, old[:60], s.count(old)); open(f, "w").write(s.replace(old, new))
def pick(f, fn):
    s = open(f).read(); parts = re.split(r"(?m)^<<<<<<< ours\n(.*?)^=======\n(.*?)^>>>>>>> theirs\n", s, flags=re.S)
    out = parts[0]
    for i in range(1, len(parts), 3):
        out += fn((i - 1) // 3, parts[i], parts[i + 1]) + parts[i + 2]
    open(f, "w").write(out)

m = "deploy/staging/model.py"
pick(m, lambda i, a, b: (
 '                return self._send(200, upstream("/api/tags") if UP else json.dumps({"models": [{"name": n} for n in STAND_INS]}).encode())\n' if i == 0 else
 '''            if UP:
                out = upstream("/api/generate", body)
            else:      # the stand-in says which name it was asked for
                a = json.loads(body or b"{}")
                asked = a.get("model") or NAME
                ASKED.append(a.get("model"))
                out = json.dumps({"model": asked, "done": True, "response":
                                  "STAND-IN: no model ran. Prompt %s received. Asked for %s." %
                                  (hashlib.sha256(str(a.get("prompt")).encode()).hexdigest()[:12], asked)}).encode()
'''))
sub(m, 'STAND_INS = [NAME, "stand-in-b"]        # two names, so a change of model can be seen; neither is a model',
       'STAND_INS = [NAME, NAME + "-large", "stand-in-b"]     # names to tell a change of model by; none is a model')

f = "deploy/staging/slice_service.py"
s = open(f).read()
a = s.index("<<<<<<< ours"); b = s.index("DATA = os.environ")
s = s[:a] + ("from aurora_slice import (answer, board, brand, core, desktops, first_run, meeting, mocks, model, server,\n"
             "                          settings_api, verify, web, workspace)\n"
             "import keycloak, keycloak_setup\n\n") + s[b:]
open(f, "w").write(s)
pick(f, lambda i, a, b: (
 a.replace('                return self._send(200, html, "text/html")\n            if u.path not in ("/state", "/board"):\n',
           '                return self._send(200, settings_api.page(html), "text/html")\n'
           '            if u.path == "/settings":\n'
           '                return self._json(200, settings_api.view(top.settings, who[0]))\n'
           '            if u.path not in ("/state", "/board"):\n') if i == 0 else
 '                    asked = model.Model()           # the workspace setting, which setup wrote first\n'
 '                    reply = {"said": asked.generate(p, desktop, str(a["text"])), "model": asked.name}\n'))

f = "aurora_slice/first_run.py"
sub(f, '            self._note(done=True,',
       '            # one place for the model choice: the setting the Settings screen shows and changes\n'
       '            self.top.settings.set("sys.model", owner, plan["model"], src="settings")\n'
       '            self._note(done=True,')
sub("aurora_slice/first_run.js", "(function(){\n const F=", "(function(){\n window.AURORA_SETUP=true;   /* bridge.js: nobody is signed in, so it reads nothing */\n const F=")
sub("aurora_slice/bridge.js", " if(!NAIVE) setTimeout(()=>{\n", " if(!NAIVE) setTimeout(()=>{\n  if(window.AURORA_SETUP) return;        // the first-run page has no sign-in yet\n")
