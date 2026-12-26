"""Plant one break at a time in a copy of the master; the named test must FAIL and pytest must finish."""
import os, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
C = "aurora_slice/core.py"
PLANTS = [
 ("refused approve not recorded", C, '    @refusals_recorded("approve")\n', "", "tests/test_refusals.py"),
 ("refused deny not recorded", C, '    @refusals_recorded("deny")\n', "", "tests/test_refusals.py"),
 ("unnamed spoken try not recorded", C, 'self.refused_try(act, "unnamed", p, why)', "pass", "tests/test_refusals.py"),
 ("outage not caught (old code path)", C, "except OSError as why:          # ConnectionError", "except ZeroDivisionError as why:          # ConnectionError", "tests/test_outage.py"),
 ("first 'before' list forgotten", C, 'else self.plan[job.id].get("before")', "else None", "tests/test_outage.py"),
 ("no read after the send", C, '            adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})\n        except OSError', '        except OSError', "tests/test_outage.py"),
 ("restart dies with Buzz down", C, "            except ConnectionError:      # already held again, with its Decide item\n", "            except ZeroDivisionError:\n", "tests/test_outage.py"),
 ("blank detection cell", "specs/buzz/design.md", "now: event `admin.action` in `aurora_slice/core.py:Slice._run_send`; seen by: admin", "", "tests/test_designs.py"),
]
caught = 0
for name, path, old, new, test in PLANTS:
    d = tempfile.mkdtemp(); shutil.copytree(M, d + "/m")
    f = os.path.join(d, "m", path); t = open(f).read()
    assert t.count(old) == 1, (name, t.count(old))
    open(f, "w").write(t.replace(old, new))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", test], cwd=d + "/m",
                       capture_output=True, text=True, timeout=250)
    last = r.stdout.strip().splitlines()[-1]
    ok = r.returncode == 1 and " failed" in last
    caught += ok
    print("%s  %s: %s" % ("CAUGHT" if ok else "MISSED", name, last), flush=True)
    shutil.rmtree(d)
print("%d of %d planted breaks fail a test" % (caught, len(PLANTS)))
