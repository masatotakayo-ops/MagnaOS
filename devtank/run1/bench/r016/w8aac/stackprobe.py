#!/usr/bin/env python3
"""stackprobe: does every health check in a compose file mean something?

  python3 stackprobe.py COMPOSE.yml                 static L2 rules + empty-box test
  python3 stackprobe.py COMPOSE.yml --live -p NAME  also up, freeze test, wrong-secret test, stop

empty box : run the check in a container of the same image with no service and no network.
            Exit 0 = the check says healthy with nothing there (EMPTY_PASS).
            125, 126, 127 or "not found" = the check can never work in that image (NO_TOOL).
            Timeout = UNPROVEN, counted as a fail.
freeze    : SIGSTOP the service's main process, run the check: it must not exit 0.
wrong     : run the check with each variable it reads set to a wrong value (WARN only).

The probe deletes nothing. It stops what it starts and prints the names left behind.
Standard library only. Exit 1 if any FAIL line.
"""
import json
import os
import re
import subprocess
import sys


def sh(args, t=120):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=t)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return None, "", "timeout"


def unesc(s):  # `compose config` prints a literal $ as $$
    return s.replace("$$", "$")


def secs(d, default):
    if not d:
        return default
    unit = {"h": 3600, "m": 60, "s": 1, "ms": .001}
    return sum(float(n) * unit[x] for n, x in re.findall(r"([\d.]+)(ms|h|m|s)", d)) or default


def argv(h):
    test = [unesc(x) for x in (h or {}).get("test") or []]
    if test[:1] == ["CMD-SHELL"]:
        return ["/bin/sh", "-c", test[1]]
    if test[:1] == ["CMD"]:
        return test[1:]
    return None


fails = []
left = []


def out(kind, svc, rule, msg=""):
    print(f"{kind:5} {svc:12} {rule:14} {msg}".rstrip(), flush=True)
    if kind == "FAIL":
        fails.append((svc, rule))


def static(cfg):
    services = cfg["services"]
    oneshot = {d for s in services.values() for d, c in (s.get("depends_on") or {}).items()
               if c.get("condition") == "service_completed_successfully"}
    for n, s in services.items():
        h = s.get("healthcheck") or {}
        if n not in oneshot and (not h.get("test") or h.get("disable") or h["test"][0] == "NONE"):
            out("FAIL", n, "no_check", "no health check in the compose file")
        for p in s.get("ports") or []:
            if p.get("published") not in (None, "", "0"):
                out("FAIL", n, "fixed_port", f"publishes host port {p['published']}")
        img = s.get("image", "")
        if re.search(r"(^|/)redis:", img) and not re.search(r"redis:7\.2", img):
            out("FAIL", n, "redis_pin", img)
        if "block/buzz" in img:
            out("FAIL", n, "buzz_image", f"published image {img}, not the pinned source build")
        if (img and not s.get("build") and "@sha256" not in img
                and (img.endswith(":latest") or ":" not in img.split("/")[-1])):
            out("FAIL", n, "unpinned", img)
    images = " ".join(s.get("image", "") for s in services.values())
    for role, pat in [("keycloak", "keycloak"), ("livekit", "livekit-server"),
                      ("redis", "redis:7.2"), ("buzz", "aurora/buzz:82f5941")]:
        if pat not in images:
            out("FAIL", "-", "missing_role", f"{role}: no service uses {pat}")
    for role in ("slice", "contracts", "model"):
        if not any(role in n for n in services):
            out("FAIL", "-", "missing_role", f"no service named for {role}")
    for n, s in services.items():  # every host Buzz points at must be in the stack
        if "buzz" not in s.get("image", ""):
            continue
        env = s.get("environment") or {}
        for k in ("DATABASE_URL", "REDIS_URL", "BUZZ_S3_ENDPOINT"):
            if not env.get(k):
                out("FAIL", n, "buzz_dep", f"{k} not set")
                continue
            host = re.sub(r"^\w+://([^/]*@)?", "", env[k]).split("/")[0].split(":")[0]
            if host not in services:
                out("FAIL", n, "buzz_dep", f"{k} host '{host}' is not a service here")
            elif host not in (s.get("depends_on") or {}):
                out("FAIL", n, "buzz_order", f"does not wait for '{host}'")


def empty_box(cfg):
    for n, s in cfg["services"].items():
        h = s.get("healthcheck") or {}
        a = argv(h)
        if not a:
            continue
        img = s.get("image")
        if not img or sh(["docker", "image", "inspect", img])[0] != 0:
            out("FAIL", n, "UNPROVEN", f"image {img} not present, check never run")
            continue
        env = []
        for k, v in (s.get("environment") or {}).items():
            env += ["-e", f"{k}={unesc(v or '')}"]
        name = f"stackprobe-{os.getpid()}-{n}"
        left.append(name)
        t = secs(h.get("timeout"), 30)
        rc, _, err = sh(["docker", "run", "--name", name, "--network", "none", *env,
                         "--entrypoint", a[0], img, *a[1:]], t + 15)
        if rc is None:
            sh(["docker", "stop", name])
            out("FAIL", n, "UNPROVEN", "timed out in the empty box")
        elif rc == 0:
            out("FAIL", n, "EMPTY_PASS", "healthy with no service running")
        elif rc in (125, 126, 127) or "not found" in err:
            out("FAIL", n, "NO_TOOL", (err.strip().splitlines() or [""])[0][:90])
        else:
            out("ok", n, "empty_box", f"exit {rc}")


def live(cfg, base):
    try:
        rc, _, err = sh(base + ["up", "-d", "--wait", "--wait-timeout", "200", "--pull", "never"], 260)
        out("ok" if rc == 0 else "FAIL", "-", "up",
            "all healthy" if rc == 0 else (err.strip().splitlines() or ["?"])[-1][:120])
        for n, s in cfg["services"].items():
            h = s.get("healthcheck") or {}
            a = argv(h)
            if not a:
                continue
            cid = sh(base + ["ps", "-q", n])[1].strip()
            if not cid:
                out("FAIL", n, "not_running")
                continue
            t = secs(h.get("timeout"), 30)

            def check(extra=()):
                return sh(["docker", "exec", *extra, cid, *a], t + 2)[0]

            first = check()
            if first != 0:
                out("FAIL", n, "never_green", f"check exits {first} on the running service")
                continue
            for k in sorted(set(re.findall(r"\$\{?([A-Z_]+)", " ".join(a)))):
                if check(["-e", f"{k}=wrong-value"]) == 0:
                    out("WARN", n, "wrong_secret", f"still green with {k} wrong")
            sh(["docker", "kill", "-s", "STOP", cid])
            try:
                rc = check()
            finally:
                sh(["docker", "kill", "-s", "CONT", cid])
            if rc == 0:
                out("FAIL", n, "FREEZE_PASS", "green while the service is frozen")
            else:
                out("ok", n, "freeze", "red by timeout" if rc is None else f"exit {rc}")
    finally:
        sh(base + ["stop"], 180)


def main():
    f = sys.argv[1]
    proj = sys.argv[sys.argv.index("-p") + 1] if "-p" in sys.argv else "stackprobe"
    base = ["docker", "compose", "-p", proj, "-f", f]
    rc, o, e = sh(base + ["config", "--format", "json"])
    if rc != 0:
        print(e)
        sys.exit(2)
    cfg = json.loads(o)
    static(cfg)
    empty_box(cfg)
    if "--live" in sys.argv:
        live(cfg, base)
        print(f"left stopped: compose project {proj}")
    print("left stopped:", " ".join(left))
    print(f"{len(fails)} FAIL")
    sys.exit(1 if fails else 0)


main()
