"""Four theme-only breaks on a copy of master. usage: python3 plants.py combined|old|select"""
import os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
what = sys.argv[1]
d = os.path.join(tempfile.mkdtemp(), "m")
shutil.copytree(os.path.join(here, "master"), d)

def edit(name, old, new):
    p = os.path.join(d, "aurora_slice", name)
    s = open(p, encoding="utf-8").read()
    assert s.count(old) == 1, (name, old, s.count(old))
    open(p, "w", encoding="utf-8").write(s.replace(old, new))

if what in ("combined", "old"):
    # 1 dark only: Decide body ink close to the dark card.  2 light Signature only: the verified sweep is not painted.
    edit("bridge.js", "/* Ask: text typed",
         "document.head.insertAdjacentHTML('beforeend','<style>body.dark [data-slice] p{color:#232c40!important}"
         "body.sigpaper .chor-sweep{display:none}</style>');\n /* Ask: text typed")
    # 3 second Scape only: no world reaction
    edit("mockup.html", "const e=mk('chor-warm',L);", "if(th==='ksa') return; const e=mk('chor-warm',L);")
else:
    # 4 the command bar lists the themes but picking one does nothing
    edit("mockup.html", "h:'Theme',r:()=>setTheme(t[0])", "h:'Theme',r:()=>0")
tests = {"old": ["tests/test_l3.py"], "combined": ["tests/test_l3_themes.py"],
         "select": ["tests/test_l3_themes.py", "-k", "ksa-day"]}[what]
r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=line", *tests], cwd=d,
                   env=dict(os.environ, HOME=tempfile.mkdtemp(), PYTHONDONTWRITEBYTECODE="1"),
                   capture_output=True, text=True, timeout=280)
print("\n".join(l[:200] for l in r.stdout.splitlines() if l.startswith(("E ", "FAILED", "/", "assert")) or " passed" in l or " failed" in l))
shutil.rmtree(os.path.dirname(d))
