"""One break at a time in a copy of master/; the named test file must fail."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
C, H = "aurora_slice/core.py", "aurora_slice/meeting.py"
P = [("refused approve not recorded", C, '    @refusals_recorded("approve")\n', "", "test_refusals"),
     ("refused deny not recorded", C, '    @refusals_recorded("deny")\n', "", "test_refusals"),
     ("unnamed try not recorded", C, 'self.refused_try(act, "unnamed", p, why)', "pass", "test_refusals"),
     ("outage not held", C, "            self._hold_send_again(job, key, x, args)\n            raise\n", "            raise\n", "test_outage"),
     ("first 'before' list forgotten", C, 'x["before"] = self.plan[job.id].setdefault("before", [e["id"] for e in seen])', 'x["before"] = [e["id"] for e in seen]', "test_outage"),
     ("restart dies with Buzz down", C, "            except OSError:          # Buzz is away", "            except ZeroDivisionError:          # Buzz is away", "test_outage"),
     ("meeting signature not checked", H, "if not hmac.compare_digest(good, _unb64(sig)):", "if False:", "test_meeting_hook"),
     ("any meeting event counts", H, 'if ev.get("event") != "participant_joined":', "if False:", "test_meeting_hook")]
caught = 0
for name, path, old, new, test in P:
    d = tempfile.mkdtemp(); shutil.copytree(M, d + "/m")
    f = os.path.join(d, "m", path); t = open(f).read()
    assert t.count(old) == 1, (name, t.count(old))
    open(f, "w").write(t.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/%s.py" % test],
                       cwd=d + "/m", capture_output=True, text=True, timeout=120)
    last = r.stdout.strip().splitlines()[-1]
    ok = r.returncode == 1 and " failed" in last
    caught += ok
    print("%s  %s: %s" % ("CAUGHT" if ok else "MISSED", name, last), flush=True)
    shutil.rmtree(d)
print("%d of %d planted breaks fail a test" % (caught, len(P)))
