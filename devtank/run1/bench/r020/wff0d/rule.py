import json
M = "master/"
def sub(f, old, new, count=1):
    s = open(M + f).read()
    assert old in s, (f, old[:80])
    open(M + f, "w").write(s.replace(old, new, count))
P = "aurora_contracts/permissions.py"
sub(P, 'KINDS = ("person", "agent")\n', 'KINDS = ("person", "agent")\nPERSONAL = "p_"     # key prefix of a person\'s own desktop; nobody else reaches it\n')
sub(P, '''    if approver.role == "Owner":
        return True
''', '''    if approver.role == "Owner":
        return True
    # an access change needs a second person: the asker's own yes never widens access
    if effect == "access" and approver.id == requester_id and not desktop.startswith(PERSONAL):
        return False
''')
s = open(M + P).read().rstrip("\n") + '''

def may_refuse(approver, requester_id, effect, desktop):
    """A no widens nothing: an admin who may not approve their own access change may still take it back."""
    return may_approve(approver, "" if effect == "access" else requester_id, effect, desktop)
'''
open(M + P, "w").write(s)
sub("aurora_contracts/gate.py", '''        if not perm.may_approve(approver, item["owner"], item["effect"], item["desktop"]):
            raise''', '''        if not perm.may_approve(approver, item["owner"], item["effect"], item["desktop"]):
            if approver.id == item["owner"] and perm.may_refuse(approver, item["owner"], item["effect"], item["desktop"]):
                raise perm.Refused("you asked for this access change, so another admin or the owner must approve it")
            raise''')
sub("aurora_slice/core.py", '''        d, job = self._decidable(item_id)
        if not perm.may_approve(approver, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        if d["kind"] == "worker":
            if self.answer_mode()''', '''        d, job = self._decidable(item_id)
        if not perm.may_refuse(approver, d["owner"], d["effect"], d["desktop"]):
            raise perm.Refused("this person may not decide it")
        if d["kind"] == "worker":
            if self.answer_mode()''')
sub("aurora_slice/desktops.py", 'OWN = "p_"                 #', 'OWN = perm.PERSONAL        #')
# a second admin in the staging realm
R = "deploy/staging/realm.json"
realm = json.load(open(M + R))
ada = next(u for u in realm["users"] if u["id"] == "ada")
bo = json.loads(json.dumps(ada).replace("ada", "bo").replace("Ada", "Bo"))
realm["users"].insert(realm["users"].index(ada) + 1, bo)
json.dump(realm, open(M + R, "w"), indent=2)
G = "deploy/staging/gate_check.py"
sub(G, '''tally = {"refused": 0, "accepted": 0}''', '''tally = {"refused": 0, "accepted": 0}
own = {"refused": 0, "accepted": 0}     # the asker's own yes, and the second admin's''')
sub(G, '''def held(d, effect="access"):''', '''def second(d, item):
    """ada asked. Her own yes is refused on both doors and nothing moves; then bo, the other admin, says yes."""
    before = state(d, "ada")
    for code, out in (call("/decide", "ada", {"id": item, "decision": "approve", "desktop": d}),
                      say(d, "approve " + item, "ada")):
        need(code == 409 and "another admin or the owner" in out.get("error", ""), ("own yes", item, code, out))
        own["refused"] += 1
    after = state(d, "ada")
    need([(s["open"], s["sent"], s["budget"]) for s in (before, after)][0] ==
         (after["open"], after["sent"], after["budget"]), ("own yes moved something", item))
    accept(d, item, "bo")
    own["accepted"] += 1

def held(d, effect="access"):''')
sub(G, '''            accept(d, i, "ada")
            notes''', '''            second(d, i)
            notes''')
sub(G, '''    accept("plant", item, "ada")
    need(state("plant")["budget"]["limit"] == 1000''', '''    second("plant", item)
    need(state("plant")["budget"]["limit"] == 1000''')
s = open(M + G).read()
s = s.replace('accept("plant", change(', 'second("plant", change(')
s = s.replace('the right person\'s one\nyes runs them', 'a second admin\'s one\nyes runs them (never the asker\'s own)')
s = s.replace('held and runs on one admin yes", group)', 'held; the asker cannot approve, a second admin can", group)')
s = s.replace('held and runs on one admin yes", budget_gate)', 'held; the asker cannot approve, a second admin can", budget_gate)')
s = s.replace("after the admin's yes", "after the second admin's yes")
s = s.replace('print("COUNT refused=%(refused)d accepted=%(accepted)d" % tally)',
              'print("COUNT refused=%(refused)d accepted=%(accepted)d" % tally)\nprint("COUNT own_yes_refused=%(refused)d second_admin_accepted=%(accepted)d" % own)')
open(M + G, "w").write(s)
sub("deploy/staging/live_check.py", '''    need(approve("plant", out["held"], "ada")[0] == 200, "admin could not approve")''',
    '''    need(approve("plant", out["held"], "bo")[0] == 200, "a second admin could not approve")''')
sub("deploy/staging/outage_check.py", '''need(approve("plant", i, "ada")[0] == 200, "group set-up")''', '''need(approve("plant", i, "bo")[0] == 200, "group set-up")''')
D = "deploy/staging/desktop_check.py"
sub(D, '# (user, desktop as that user says it, who says yes to the group set-up)',
    '# (user, desktop as that user says it, the admin who comes by and so asks for the group set-up)\n# On a shared desktop a second admin, bo, says yes. A personal desktop has one person, who says it.')
sub(D, '''def ready(user, d, admin):
    """The desktop's admin comes by (that holds the group set-up), says yes, and old jobs are ended."""''', '''def ready(user, d, admin):
    """An admin comes by (that holds the group set-up), the yes is given, and old jobs are ended."""''')
sub(D, '''need(decide(admin, d, i)[0] == 200, (d, "group set-up"))''',
    '''if d != "personal":
                need(decide(admin, d, i)[0] == 409, (d, "the asker's own yes was taken"))
            need(decide(admin if d == "personal" else "bo", d, i)[0] == 200, (d, "group set-up"))''')
sub("deploy/desktop_check.sh", '''  fi' >/dev/null''', '''  fi
  bo=$(k get users -r aurora -q username=bo -q exact=true --fields id --format csv --noquotes)
  k update "users/$bo/groups/$gid" -r aurora -s realm=aurora -s userId="$bo" -s groupId="$gid" -n' >/dev/null''')
det = "tools/detections.py"
s = open(M + det).read()
w = open("../../r019/w609e/master/tools/detections.py").read()
import difflib
