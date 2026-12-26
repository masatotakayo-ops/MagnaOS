"""Usage: testnames.py <merged> <source>...  Lists duplicate (shadowing) and lost test functions."""
import ast, sys, collections, pathlib
def names(root):
    out = collections.defaultdict(list)
    for f in pathlib.Path(root, "tests").glob("test_*.py"):
        for n in ast.parse(f.read_text()).body:
            if isinstance(n, (ast.FunctionDef, ast.Assign)):
                k = n.name if isinstance(n, ast.FunctionDef) else getattr(n.targets[0], "id", None)
                if k: out[(f.name, k)].append(ast.dump(n))
    return out
base = names(sys.argv[-1]); m = names(sys.argv[1])
dup = [k for k, v in m.items() if len(v) > 1 and len(set(v)) > 1]
lost = [k for s in sys.argv[2:] for k in names(s) if k not in m]
# a test changed by a source that the merge did not keep in its changed form
stale = [(s.split("/")[-2], k) for s in sys.argv[2:-1] for k, v in names(s).items()
         if k in m and base.get(k) != v and m[k][-1] != v[-1]]
print("defined twice with different bodies:", dup); print("lost:", lost); print("source edit not in force:", stale)
