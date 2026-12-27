def sub(f, old, new, n=1):
    s = open(f).read()
    assert s.count(old) == n, (f, old, s.count(old))
    open(f, "w").write(s.replace(old, new))
f = "aurora_slice/model.py"
sub(f, "import json, os, urllib.request\nfrom aurora_contracts import permissions as perm", "import json, os\nfrom aurora_contracts import permissions as perm\nfrom . import egress")
sub(f, """        with urllib.request.urlopen(urllib.request.Request(self.url + "/api/generate", body,
                                    {"Content-Type": "application/json"}), timeout=120) as r:""",
       """        with egress.urlopen(self.url + "/api/generate", body, timeout=120) as r:""")
f = "aurora_slice/settings_api.py"
sub(f, "import json, os, urllib.request", "import json, os")
sub(f, "from aurora_contracts import permissions as perm, settings", "from aurora_contracts import permissions as perm, settings\nfrom . import egress")
sub(f, 'urllib.request.urlopen(url + "/api/tags", timeout=20)', 'egress.urlopen(url + "/api/tags", timeout=20)')
sub(f, "    except OSError:\n        names, reachable = [], False", "    except (OSError, perm.Refused):\n        names, reachable = [], False")
f = "deploy/staging/slice_service.py"
sub(f, "board, brand, core, desktops, first_run", "board, brand, core, desktops, egress, first_run")
sub(f, "    top = workspace.Workspace(DATA)\n", """    top = workspace.Workspace(DATA)
    # every connection this process makes, in every thread: read the one holder now, record in the top chain
    egress.guard(lambda: settings_api.stored(top.settings, settings_api.AIR),
                 lambda host: top.ledger.emit("admin.action", "aurora", "workspace",
                                              data={"cat": "airgap", "act": "refused outside call", "obj": host}))
""")
sub(f, """    def offered():
        url = os.environ.get("AURORA_MODEL_URL", "")
        with urllib.request.urlopen(url + "/api/tags", timeout=10) as r:
            return [m["name"] for m in json.load(r)["models"]]

""", "")
sub(f, 'os.environ.get("AURORA_SETUP_CODE", ""), offered)', 'os.environ.get("AURORA_SETUP_CODE", ""), settings_api.models)')
sub(f, '{"models": offered()}', '{"models": settings_api.models()}')
f = "deploy/staging/model.py"
sub(f, "import hashlib, json, os, sys, urllib.request\nfrom http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\n",
"""import hashlib, json, os, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from aurora_contracts import permissions as perm
from aurora_slice import egress

# Forwarding leaves this process, so the slice's guard cannot see it. The same rule runs here, on the
# mode the caller states with each request. No statement, or anything but "off", counts as air-gapped.
_ask = threading.local()
egress.guard(lambda: getattr(_ask, "mode", None) != "off", lambda host: setattr(_ask, "outside", host))
""")
sub(f, """    if not UP:
        return True
    names = [m["name"] for m in json.loads(upstream("/api/tags"))["models"]]""",
"""    if not UP:
        return True
    try:
        names = [m["name"] for m in json.loads(upstream("/api/tags"))["models"]]
    except perm.Refused:
        return True          # outside the stack: not probed, asked only when a caller says air-gap is off""")
sub(f, """    def do_GET(self):
        try:""", """    def do_GET(self):
        _ask.mode = self.headers.get(egress.HEADER)
        try:""")
sub(f, """        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        if self.path == "/asked\"""", """        except perm.Refused:
            return self._send(451, json.dumps({"outside": _ask.outside}).encode())
        except Exception as e:
            return self._send(503, json.dumps({"error": str(e)}).encode())
        if self.path == "/asked\"""")
sub(f, """        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
""", """        _ask.mode = self.headers.get(egress.HEADER)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
""")
sub(f, """                                  (hashlib.sha256(str(a.get("prompt")).encode()).hexdigest()[:12], asked)}).encode()
        except Exception as e:""", """                                  (hashlib.sha256(str(a.get("prompt")).encode()).hexdigest()[:12], asked)}).encode()
        except perm.Refused:
            return self._send(451, json.dumps({"outside": _ask.outside}).encode())
        except Exception as e:""")
f = "deploy/compose.yaml"
sub(f, '    PYTHONDONTWRITEBYTECODE: "1"\n\nx-health', '''    PYTHONDONTWRITEBYTECODE: "1"
    # The stack's own services: all that air-gapped mode lets AURORA reach besides this machine.
    AURORA_INSIDE: ${AURORA_INSIDE:-model,contracts,slice,buzz,keycloak,livekit,postgres,redis}

x-health''')
sub(f, "      AURORA_MODEL_URL: http://model:11434\n", "      AURORA_MODEL_URL: ${AURORA_MODEL_URL:-http://model:11434}\n")
f = "deploy/up.sh"
sub(f, "AURORA_MODEL_UPSTREAM=http://host.docker.internal:11434\\nAURORA_MODEL=%s\\n'", "AURORA_MODEL_UPSTREAM=http://host.docker.internal:11434\\nAURORA_INSIDE=model,contracts,slice,buzz,keycloak,livekit,postgres,redis,host.docker.internal\\nAURORA_MODEL=%s\\n'")
