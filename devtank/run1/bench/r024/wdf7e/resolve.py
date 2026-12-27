# Resolve the E0120 / E0123 overlap: fonts and copy from E0123 (brand.py), sign-in, cookie, artwork, CSP from E0120 (web.py).
import re
def sub(path, old, new, n=1):
    s = open(path).read()
    assert s.count(old) == n, (path, old, s.count(old))
    open(path, "w").write(s.replace(old, new))
def pick(path, fn):
    s = open(path).read()
    s, k = re.subn(r"(?ms)^<<<<<<< merged\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", lambda m: fn(m[1], m[2]), s)
    open(path, "w").write(s); return k
M = "master/"
# web.py: drop its own fonts
w = open(M+"aurora_slice/web.py").read()
a, b = w.index("# Latin and latin-ext only."), w.index("# ---- artwork")
w = w[:a] + 'LINK = b\'<link rel="stylesheet" href="/fonts/fonts.css">\'\n\n' + w[b:]
w = w.replace('HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")\n', '')
w = w.replace("import json, os, re, urllib.error", "import json, urllib.error")
w = w.replace('"""What a browser needs from the stack and nothing else: fonts served locally, a sign-in page that\nholds no data',
              '"""What a browser needs from the stack and nothing else (fonts and copy are brand.py): a sign-in page that\nholds no data')
open(M+"aurora_slice/web.py", "w").write(w)
# brand.py: one CSP (web's, stricter) and the fonts.css the sign-in page links
s = open(M+"aurora_slice/brand.py").read()
s = re.sub(r'(?ms)^CSP = \(.*?\)\n', '', s, count=1)
s = s.replace("import os, re\n", "import os, re\nfrom .web import CSP     # one policy for every response\n")
s = s.replace('def style():\n    faces', 'def faces():\n    faces')
s = s.replace('    return ("<style id=\\"aurora-brand\\">" + "".join(faces) +\n',
              '    return "".join(faces)\n\ndef style():\n    return ("<style id=\\"aurora-brand\\">" + faces() +\n')
s = s.replace('    name = path[len("/fonts/"):] if path.startswith("/fonts/") else ""\n',
              '    if path == "/fonts/fonts.css":\n        return faces().encode(), "text/css"\n    name = path[len("/fonts/"):] if path.startswith("/fonts/") else ""\n')
open(M+"aurora_slice/brand.py", "w").write(s)
# smoke.sh: both new words
pick(M+"deploy/smoke.sh", lambda x, y: x.replace("; do", "").rstrip("\n").replace("ask_check.py", "ask_check.py web_check.py") + "; do\n")
# server.py
def server(x, y):
    if "return " in x + y: return y                              # page(): brand, not web.localise
    if "got = " in x + y: return '            got = brand.font(u.path)        # fonts and artwork hold no data: no sign-in\n            if got and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost"):\n                return self._send(200, *got)\n            got = web.artwork(u.path)\n            if got:\n                return self._send(200, *got)\n'
    if "import" in x + y: return "from . import brand, web\n"
    return x                                                     # CSP on every response
p = M+"deploy/staging/slice_service.py"
pick(p, lambda x, y: "from aurora_slice import answer, brand, core, desktops, meeting, mocks, model, server, verify, web, workspace\n")
sub(p, "got = web.font(u.path) or web.artwork(u.path)    # fonts and artwork hold no data: no sign-in\n            if got:\n                return",
       'got = brand.font(u.path) or web.artwork(u.path)    # fonts and artwork hold no data: no sign-in\n            if got and self.headers.get("Host", "").split(":")[0] in HOSTS:\n                return')
for f in ("aurora_slice/server.py",):
    pick(M+f, server)
