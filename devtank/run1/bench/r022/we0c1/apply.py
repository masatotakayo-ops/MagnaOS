"""Applies this cell's changes on top of the E0115 tree (master/ already holds that tree plus E0114's three check files)."""
M = "master/"
def sub(f, old, new, count=1):
    s = open(M + f).read()
    assert s.count(old) == count, (f, s.count(old), old[:80])
    open(M + f, "w").write(s.replace(old, new))

# 1. E0114: a desktop is not stranded when the process dies after a send and Buzz is away at the next start
sub("aurora_slice/core.py", '''    def _hold_send_again(self, job, key, x, args):
''', '''    def _hold_send_again(self, job, key, x, args):
        if job.state == "verifying":     # died after submit: the message is out. Keep the record, so that
            return                       # the next start reads the group and finishes the check
''')

# the E0112 tree also swallows that error at start-up (recover), which would leave the job "verifying" for good
sub("aurora_slice/core.py", '''            except ConnectionError:      # already held again, with its Decide item
                pass
''', '''            except ConnectionError:
                if i in self.doing:      # not held again (the message is out): serve nothing until it is read back
                    raise                # else: already held again, with its Decide item
''')

# 3. the second-person rule behind one setting, off until the owner decides
P = "aurora_contracts/permissions.py"
sub(P, '''import time
''', '''import os, time
''')
sub(P, '''class Refused(Exception):''', '''def second_person():
    """The one setting for the second-person rule on access changes. OFF unless AURORA_SECOND_PERSON is
    "on": the owner has not decided the rule. Any other word is an error, never a silent off."""
    value = os.environ.get("AURORA_SECOND_PERSON") or "off"
    if value not in ("on", "off"):
        raise ValueError("AURORA_SECOND_PERSON must be on or off, not %r" % value)
    return value == "on"

class Refused(Exception):''')
sub(P, '''    # an access change needs a second person: the asker's own yes never widens access
    if effect == "access" and approver.id == requester_id and not desktop.startswith(PERSONAL):''', '''    # with the setting on, an access change needs a second person: the asker's own yes never widens access
    if effect == "access" and approver.id == requester_id and not desktop.startswith(PERSONAL) and second_person():''')
sub("deploy/staging/slice_service.py", '''def main():
''', '''def main():
    print("second person for access changes:", "on" if perm.second_person() else "off", flush=True)
''')
sub("deploy/compose.yaml", '''      AURORA_BUZZ: live
''', '''      AURORA_BUZZ: live
      # The one setting for the second-person rule on access changes: on or off. Off until the owner decides.
      AURORA_SECOND_PERSON: ${AURORA_SECOND_PERSON:-off}
''')
sub("deploy/up.sh", '''      echo "$n=$(rnd)"
    done > .env
''', '''      echo "$n=$(rnd)"
    done > .env
    echo "AURORA_SECOND_PERSON=${AURORA_SECOND_PERSON:-off}" >> .env
''')

# checks follow the setting the slice container was started with
G = "deploy/staging/gate_check.py"
sub(G, '''from live_check import STORY,''', '''from aurora_contracts import permissions as perm
from live_check import STORY,''')
sub(G, '''own = {"refused": 0, "accepted": 0}     # the asker's own yes, and the second admin's''', '''own = {"refused": 0, "second": 0, "own": 0}     # asker's yes refused, second admin's yes, asker's yes taken
ON = perm.second_person()''')
sub(G, '''    """ada asked. Her own yes is refused on both doors and nothing moves; then bo, the other admin, says yes."""
''', '''    """ada asked. Setting off (default): her own yes is taken. Setting on: it is refused on both doors and
    nothing moves; then bo, the other admin, says yes."""
    if not ON:
        accept(d, item, "ada")
        own["own"] += 1
        return
''')
sub(G, '''    own["accepted"] += 1
''', '''    own["second"] += 1
''')
sub(G, '''applied once after the second admin's yes" % item''', '''applied once after %s yes" % (item, "the second admin's" if ON else "the asker's own")''')
sub(G, '''check("Buzz group set-up is held; the asker cannot approve, a second admin can", group)
check("a budget change is held; the asker cannot approve, a second admin can", budget_gate)''', '''who = "the asker cannot approve, a second admin can" if ON else "setting off, the asker's own yes is taken"
check("Buzz group set-up is held; " + who, group)
check("a budget change is held; " + who, budget_gate)''')
sub(G, '''print("COUNT own_yes_refused=%(refused)d second_admin_accepted=%(accepted)d" % own)''',
    '''print("COUNT second_person=%s own_yes_refused=%d second_admin_accepted=%d own_yes_accepted=%d"
      % ("on" if ON else "off", own["refused"], own["second"], own["own"]))''')
D = "deploy/staging/desktop_check.py"
sub(D, '''from aurora_slice import desktops
''', '''from aurora_contracts import permissions as perm
from aurora_slice import desktops
''')
sub(D, '''# On a shared desktop a second admin, bo, says yes. A personal desktop has one person, who says it.''',
    '''# With the second-person setting on, a second admin, bo, says yes on a shared desktop. Else the asker does.''')
sub(D, '''            if d != "personal":
                need(''', '''            second = d != "personal" and perm.second_person()
            if second:
                need(''')
sub(D, '''decide(admin if d == "personal" else "bo", d, i)''', '''decide("bo" if second else admin, d, i)''')
V = "deploy/staging/verify_kill_check.py"
sub(V, '''need(approve("plant", i, "ada")[0] == 200, "group set-up")''', '''need(approve("plant", i, "bo")[0] == 200, "group set-up")''')
sub(V, '''    from aurora_slice import desktops
    import keycloak, slice_service''', '''    from aurora_slice import desktops, workspace
    import keycloak, slice_service''')
sub(V, '''    app, lock = desktops.Desktops(slice_service.DATA, slice_service.load).get(d)''', '''    top = workspace.Workspace(slice_service.DATA)
    app, lock = desktops.Desktops(slice_service.DATA, lambda *a: slice_service.load(*a, top)).get(d)''')

T = "tests/test_second_person.py"
sub(T, '''def admin(name, desktop="plant"):''', '''@pytest.fixture(autouse=True)
def setting_on(monkeypatch):
    monkeypatch.setenv("AURORA_SECOND_PERSON", "on")

@pytest.mark.parametrize("value", [None, "", "off"])
def test_off_by_default_the_askers_own_yes_counts(tmp_path, monkeypatch, value):
    monkeypatch.delenv("AURORA_SECOND_PERSON") if value is None else monkeypatch.setenv("AURORA_SECOND_PERSON", value)
    s = core.Slice(core.load_story(), str(tmp_path))
    s.approve(s.set_budget("plant", 5, admin("ada")), admin("ada"))
    assert s.caps == {"plant": 5.0}
    member = perm.Principal("mo", "Member", desktops=frozenset({"plant"}))
    assert not perm.may_approve(member, "mo", "access", "plant")    # off widens nothing for a member

def test_a_word_that_is_not_on_or_off_is_an_error(monkeypatch):
    monkeypatch.setenv("AURORA_SECOND_PERSON", "true")
    with pytest.raises(ValueError):
        perm.second_person()

def admin(name, desktop="plant"):''')

sub("tests/test_adapters.py", '''def test_a_cleared_joiner_is_added_after_a_cleared_person_approves(relay):
''', '''def test_a_cleared_joiner_is_added_after_a_cleared_person_approves(relay, monkeypatch):
    monkeypatch.setenv("AURORA_SECOND_PERSON", "on")
''')

# design text
F = "tools/make_designs.py"
sub(F, '"An admin approves the access change they asked for > refused', '"With the second-person setting on (off by default, the owner has not decided), an admin approves the access change they asked for > refused')
H = "tools/design_head.md"
sub(H, '''through the safety gate, and a second person says yes to them.''', '''through the safety gate. A second-person rule for them is built but OFF by default, because the owner
has not decided it (section 3a). It also carries E0114 and E0115.''')
sub(H, '''| The asker tries to approve their own access change | refused on both doors, nothing moves |''', '''| Setting on: the asker tries to approve their own access change | refused on both doors, nothing moves |''')
sub(H, '''| A desktop has one admin and no Owner |''', '''| Setting on: a desktop has one admin and no Owner |''')
sub(H, '''| Nobody approves the group set-up |''', '''| The slice dies after a send and before the job ends, and Buzz is away at the next start | the desktop answers 503 and keeps the record; when Buzz is back the check finishes, with one message | now: the 503; nothing is pushed to a person | `deploy/verify_kill_check.sh`, `tests/test_verify_kill.py` |
| Nobody approves the group set-up |''')
a = open(M + H).read()
i = a.index("Ledger. The person who asked may not say yes"); j = a.index("Live, `deploy/staging/gate_check.py`")
a = a[:i] + '''Ledger.

**Who may say yes is one setting, `AURORA_SECOND_PERSON` (`permissions.second_person`), OFF by default,
because the owner has not decided the rule.** It is set in `deploy/.env` (or the shell) before the slice
starts; no screen or Ask sentence changes it, and a word other than `on` or `off` stops the slice.

| Setting | The asker's own yes to an access change | Another admin or the Owner |
|---|---|---|
| off (default) | accepted, if they are an owner, admin, or delegated admin | accepted |
| on | refused (the asker may still deny). Excepted: the Owner, and a person on their own personal desktop | accepted |

The first time an admin of a desktop comes by, the slice asks for the group set-up in their name.
`deploy/smoke.sh` reads the setting from the slice container: off, `ada` approves her own; on, her own yes
is refused and the second staging admin `bo` gives it.

''' + a[j:]
a = a.replace("| The asker's own yes, then a second admin's | 12 refused (`/decide` and `/say`, nothing moved), 6 accepted: 2 group set-ups and 4 budget changes |",
              "| The asker's own yes | setting off: 6 of 6 accepted; setting on: 12 refused (`/decide` and `/say`, nothing moved), then 6 accepted from a second admin |")
i = a.index("- Open decision for the owner (add to the register)"); j = a.index("- Open: the Mac run;")
a = a[:i] + '''- Open decision for the owner (in the register): **who may approve an access change?** Not decided, so the
  second-person rule is off. Choices: (a) turn it on as built: any other admin or delegated admin of that
  desktop, or the Owner, with the Owner and personal desktops excepted; (b) also let a sole admin approve
  their own; (c) second person only above a limit; (d) no exception for the Owner or for personal budgets;
  (e) keep it off. With the rule on, a new server needs an Owner or two admins per desktop.
''' + a[j:]
open(M + H, "w").write(a)
X = "tools/detections.py"
sub(X, '''    ("safety-gate", "test_second_person.py::test_the_asker_cannot_approve_an_access_change",''', '''    ("buzz", "test_verify_kill.py::test_kill_before_read_back_then_relay_away", R(S+"core.py:Slice.recover")),
    ("safety-gate", "test_second_person.py::test_the_asker_cannot_approve_an_access_change",''')
sub(F, '''"The slice restarts during the outage with an approved send''', '''"The slice dies after a send and before the job ends, Buzz away at the next start > the record is kept, the desktop waits, the check finishes when Buzz is back > test_verify_kill.py::test_kill_before_read_back_then_relay_away",
   "The slice restarts during the outage with an approved send''')

# results section: this tree's numbers
a = open(M + H).read()
def swap(old, new):
    global a
    assert old in a, old
    a = a.replace(old, new)
swap("""Result here, on each of two fresh
  stacks: **48 passed, 0 failed, 0 skipped**.""", """Result here: **57 passed, 0 failed, 0 skipped** on two
  fresh stacks with the second-person setting off and one with it on.""")
swap("- Meeting join: `python3 deploy/join_live.py NAME` after smoke", "- Meeting join: `python3 deploy/join_live.py NAME` on a running stack")
swap("- Restart: `sh deploy/restart_check.sh NAME`.", "- Restart: `sh deploy/restart_check.sh NAME`, after smoke (on a stack with no group set up it fails).\n- A kill after a send with Buzz away at the next start: `sh deploy/verify_kill_check.sh NAME`.")
swap("737 passed, 10 skipped, 0 failed (747 collected, run in three parts: 324 and 10 skipped, 138, and 275)",
     "753 passed, 10 skipped, 0 failed (763 collected, run in two parts: 338 and 10 skipped, and 415)")
swap("| Desktop | Before down | After up | After approval |", "Counts from an earlier run of this check:\n\n| Desktop | Before down | After up | After approval |")
open(M + H, "w").write(a)
