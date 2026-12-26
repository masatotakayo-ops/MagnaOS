# resolve.py FILE ours|theirs : take one side of every conflict hunk
import re, sys
p, side = sys.argv[1], sys.argv[2]
s = open(p).read()
s = re.sub(r"(?ms)^<<<<<<< .*?\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n", lambda m: m[1] if side == "ours" else m[2], s)
open(p, "w").write(s)
