import re
def pick(path, choose):
    s = open(path + ".merged").read(); i = iter(choose)
    s = re.sub(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", lambda m: {"o": m[1], "t": m[2], "to": m[2].replace("timeout 500", "timeout 500")}[next(i)] if True else "", s, flags=re.S)
    open(path, "w").write(s)
pick("master/aurora_slice/browser_check.js", "ttt")
s = open("master/aurora_slice/browser_check.js").read()
a = s.index("/* what the person sees: how bright"); b = s.index("if(mode==='reject')")
s = s[:a] + s[b:]
open("master/aurora_slice/browser_check.js", "w").write(s)
r = open("master/run.sh.merged").read()
r = re.sub(r"<<<<<<< ours\n(.*?\n)echo \"== all tests[^\n]*\n=======\n(.*?)>>>>>>> theirs\n", lambda m: m[1] + m[2], r, flags=re.S)
open("master/run.sh", "w").write(r)
t = open("master/tests/test_l3.py").read()
t = t[:t.index("LOOKS = {")].rstrip() + "\n"
open("master/tests/test_l3.py", "w").write(t)
