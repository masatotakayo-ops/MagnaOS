"""Run by live.sh plants, inside the stack copy: break one rule of slice_service.py at a time,
restart the slice, run web_check.py. Every plant must give a FAIL line. argv: project."""
import subprocess, sys, time
P, F = sys.argv[1], "deploy/staging/slice_service.py"
DC = ["docker", "compose", "-p", P, "-f", "deploy/compose.yaml", "--env-file", "deploy/.env"]
PW = [l.split("=", 1)[1] for l in open("deploy/.env").read().split() if l.startswith("STAGING_PASSWORD=")][0]
PLANTS = [("none (control)", "", ""),
    ("browser gets 401, no sign-in page", 'u.path == "/" and web.is_browser', 'u.path == "/x" and web.is_browser'),
    ("sign-in page for any host", '''not in HOSTS:
                    self._json''', '''not in HOSTS + ("evil.example",):
                    self._json'''),
    ("sign-in takes any host", '''not in HOSTS:
                return self._json(403, {"error": "not this host"})
            if self.headers.get("Content-Type")''', '''not in HOSTS + ("evil.example",):
                return self._json(403, {"error": "not this host"})
            if self.headers.get("Content-Type")'''),
    ("sign-in takes a plain form", '''return self._json(403, {"error": "JSON only"})
            try:
                a = json.loads(self.rfile.read(min''', '''pass
            try:
                a = json.loads(self.rfile.read(min'''),
    ("refusal without the rule", "the user name or password is wrong", "no"),
    ("no renewal script", 'if self.headers.get("Authorization") is None:       #', 'if False:       #'),
    ("no CSP header", '            self.send_header("Content-Security-Policy", web.CSP)\n', ""),
    ("sign-out keeps the cookie", 'return self._send(200, b"{}", set_cookies=web.cookies(None))', 'return self._send(200, b"{}")')]
src = open(F).read()
green = 0
for name, a, b in PLANTS:
    assert not a or src.count(a) == 1, (name, src.count(a))
    open(F, "w").write(src.replace(a, b) if a else src)
    subprocess.run(DC + ["restart", "slice"], capture_output=True, timeout=90)
    for _ in range(60):
        r = subprocess.run(DC + ["exec", "-T", "slice", "python", "deploy/staging/slice_service.py", "health"], capture_output=True, timeout=60)
        if r.returncode == 0:
            break
        time.sleep(1)
    out = subprocess.run(DC + ["exec", "-T", "-e", "PW=" + PW, "slice", "python", "deploy/staging/web_check.py"],
                         capture_output=True, text=True, timeout=120).stdout
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    bad = bool(fails) == (not a) or "PROBE-END" not in out
    green += bad
    print("%-4s %-36s %d FAIL %s" % ("BAD" if bad else "ok", name, len(fails), fails[0][:120] if fails else ""), flush=True)
print("%d plants and a control, %d wrong" % (len(PLANTS) - 1, green))
