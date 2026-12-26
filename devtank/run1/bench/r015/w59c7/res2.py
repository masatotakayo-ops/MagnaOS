import re
p = "master/aurora_slice/core.py"
s = open(p + ".merged").read()
def pick(new):
    global s
    s, n = re.subn(r"<<<<<<< ours\n.*?>>>>>>> theirs\n", lambda m: new(m[0]), s, count=1, flags=re.S); assert n == 1
def ours(m): return m.split("<<<<<<< ours\n")[1].split("=======\n")[0]
def theirs(m): return m.split("=======\n")[1].split(">>>>>>> theirs")[0]
pick(lambda m: ours(m).replace("import Job", "import BadMove, Job"))
pick(theirs)
pick(ours)
pick(lambda m: ours(m) + "\n".join(theirs(m).split("\n")[2:]))
assert "<<<<<<<" not in s
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
# E0079's own budget lines go out; E0082's replace them
sub('        spent = sum(j.spent_money for j in self.jobs.values() if j.desktop == desktop)\n', '')
sub('"text": text,   # budget: what the desktop has left\n                          "budget": s.get("budget", 1.0) - spent, "cost": s.get("cost", 0.0)}', '"text": text}')
i = s.index('        if self.plan[job.id]["cost"] > job.budget_money'); j = s.index('        try:\n            self.noca.call(p, "run"', i); s = s[:i] + s[j:]
sub('        if not job.spent_requests:\n            job.spend(money=self.plan[job.id]["cost"])      # refused past the limit, warns past 80 percent\n', '')
open(p, "w").write(s)
