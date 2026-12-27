# usage: plant.py TREE NAME ; one live break per rule, applied to the mounted copy
import sys
tree, name = sys.argv[1:]
P = {"all_desktops": ("aurora_slice/first_run.py", "    if not run.done:\n        return html\n", "    return html\n"),
     "no_code": ("aurora_slice/first_run.py", "if not self.code or not isinstance(given, str) or not hmac.compare_digest(given.encode(), self.code.encode()):", "if False:"),
     "model_ignored": ("deploy/staging/slice_service.py", 'model.Model(name=setup.record.get("model"))', "model.Model()"),
     "setup_stays_open": ("aurora_slice/first_run.py", '        """Why setup cannot run, or None."""\n', '        """Why setup cannot run, or None."""\n        return None\n')}
f, old, new = P[name]
s = open(tree + "/" + f).read()
assert s.count(old) == 1, name
open(tree + "/" + f, "w").write(s.replace(old, new))
