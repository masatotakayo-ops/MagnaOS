"""python3 plants.py : breaks each rule of web.py on a copy; tests/test_web.py must go red."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
P = [("outside font links kept", "web.py", 'html = re.sub(rb"https://fonts\\.googleapis\\.com/css2', 'html = html or re.sub(rb"https://fonts\\.googleapis\\.com/css2'),
     ("no check for a left-over host", "web.py", "        if host in html:\n", "        if False:\n"),
     ("page not localised", "server.py", "return web.localise(head", "return (head"),
     ("Inter 400 served", "web.py", '("Inter", "inter", (500, 600))', '("Inter", "inter", (400, 500, 600))'),
     ("any host may be called", "web.py", "connect-src 'self'", "connect-src *"),
     ("cookie readable by script", "web.py", "; HttpOnly; SameSite=Strict%s", "; SameSite=Strict%s"),
     ("bad header falls back to cookie", "web.py", 'return tok if scheme == "Bearer" else ""\n', 'if scheme == "Bearer":\n            return tok\n'),
     ("any file name is read", "web.py", "if name in FILES:", "if name:"),
     ("no CSP on the small server", "server.py", '            self.send_header("Content-Security-Policy", web.CSP)\n', ""),
     ("no empty favicon", "web.py", """b'<link rel="icon" href="data:,">' + LINK""", "LINK")]
green = 0
for name, f, a, b in P:
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(M, t + "/m")
        path = t + "/m/aurora_slice/" + f
        s = open(path).read()
        assert s.count(a) == 1, (name, s.count(a))
        open(path, "w").write(s.replace(a, b))
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_web.py"],
                           cwd=t + "/m", capture_output=True, text=True, timeout=120)
        last = r.stdout.strip().splitlines()[-1]
        green += r.returncode == 0
        print("%-6s %-34s %s" % ("GREEN" if r.returncode == 0 else "red", name, last))
print("%d plants, %d stayed green" % (len(P), green))
