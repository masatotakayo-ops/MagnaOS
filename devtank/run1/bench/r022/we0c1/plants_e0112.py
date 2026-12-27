"""Plant each break in a copy; count it only when pytest reaches its end with a failure."""
import os, re, shutil, subprocess, sys, tempfile
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "master")
P = [("second person rule removed", "aurora_contracts/permissions.py", 'if effect == "access" and approver.id == requester_id and not', 'if False and not', "test_second_person.py"),
     ("personal exemption removed", "aurora_contracts/permissions.py", 'and not desktop.startswith(PERSONAL) and', 'and', "test_second_person.py"),
     ("asker cannot take back", "aurora_slice/core.py", "if not perm.may_refuse(approver", "if not perm.may_approve(approver", "test_second_person.py"),
     ("refusals not signed", "aurora_slice/core.py", '    @refusals_recorded("approve")\n', '', "test_refusals.py"),
     ("meeting signature not checked", "aurora_slice/meeting.py", "if not hmac.compare_digest(good, _unb64(sig)):", "if False:", "test_meeting_hook.py"),
     ("join counted twice", "aurora_slice/meeting.py", "        return False\n    ledger.emit", "        pass\n    ledger.emit", "test_meeting_hook.py"),
     ("no start during outage", "aurora_slice/core.py", "            except ConnectionError:\n                if i in self.doing:", "            except KeyError:\n                if i in self.doing:", "test_outage.py"),
     ("lost reply forgets before", "aurora_slice/core.py", 'x["before"] = self.plan[job.id]["before"] = ', 'x["before"] = ', "test_outage.py"),
     ("read back not retried", "aurora_slice/core.py", "                    back = self._read_back(job)\n                except OSError:", "                    back = []\n                except OSError:", "test_outage.py")]
caught = 0
for name, f, old, new, test in P:
    d = tempfile.mkdtemp(); shutil.copytree(M, d + "/m")
    s = open(d + "/m/" + f).read(); assert old in s, name
    open(d + "/m/" + f, "w").write(s.replace(old, new, 1))
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/" + test], cwd=d + "/m", capture_output=True, text=True, timeout=200)
    last = r.stdout.strip().split("\n")[-1]
    ok = r.returncode == 1 and re.search(r"\d+ failed", last); caught += bool(ok)
    print("%-32s %s  %s" % (name, "CAUGHT" if ok else "MISSED", last)); shutil.rmtree(d)
print("%d of %d caught" % (caught, len(P)))
