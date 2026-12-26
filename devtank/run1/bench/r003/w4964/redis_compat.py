"""Does a BSD Redis (local 7.0.15) accept every command and Lua script Buzz's source sends?"""
import pathlib, re, subprocess, sys, tempfile, time, shutil
B = pathlib.Path("/tmp/claude-0/s/810509977660/bench/buzz/crates")
src = {p: p.read_text(errors="ignore") for p in B.rglob("*.rs")}
cmds = sorted({c for s in src.values() for c in re.findall(r'cmd\("([A-Z]+)"\)', s)} | {"SUBSCRIBE", "PSUBSCRIBE", "UNSUBSCRIBE", "INCR", "PEXPIRE", "PTTL", "EVALSHA", "SCRIPT", "MULTI", "EXEC"})
scripts = [(p.relative_to(B), m) for p, s in src.items() for m in re.findall(r'r#?"((?:(?!"#).)*?redis\.call(?:(?!"#).)*?)"#?', s, re.S)]
d = tempfile.mkdtemp(); sock = d + "/r.sock"
srv = subprocess.Popen(["redis-server", "--port", "0", "--unixsocket", sock, "--save", "", "--dir", d], stdout=subprocess.DEVNULL)
def cli(*a): return subprocess.run(["redis-cli", "-s", sock, *a], capture_output=True, text=True).stdout.strip()
try:
    for _ in range(50):
        if cli("PING") == "PONG": break
        time.sleep(0.1)
    print(cli("INFO", "server").split("\n")[1].strip())
    missing = [c for c in cmds if c.lower() not in cli("COMMAND", "INFO", c).lower()]
    print(f"commands checked: {len(cmds)} {cmds}")
    print(f"missing: {missing}")
    bad = 0
    for path, body in scripts:
        out = cli("SCRIPT", "LOAD", body)
        ok = re.fullmatch(r"[0-9a-f]{40}", out) is not None
        bad += not ok
        print(f"script {path} {len(body.splitlines())} lines: {'loads' if ok else out}")
    rl = next(b for p, b in scripts if p.name == "rate_limiter.rs")
    print("rate limit script run twice:", cli("EVAL", rl, "1", "k", "60").split(), cli("EVAL", rl, "1", "k", "60").split())
    print(f"scripts: {len(scripts)}, failed to load: {bad}")
finally:
    srv.terminate(); srv.wait(); shutil.rmtree(d)
