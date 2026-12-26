import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def sub(path, old, new, count=1):
    p = os.path.join(HERE, "master", path)
    s = open(p).read()
    assert s.count(old) == count, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))
