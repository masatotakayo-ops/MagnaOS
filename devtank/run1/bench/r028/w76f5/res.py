import sys, re
# python3 res.py <file> <n-th resolution files...>: replace each conflict block, in order, with the text of the given argument
p = sys.argv[1]; s = open(p).read(); new = [open(a).read() if a.startswith('@') is False and a.endswith('.res') else a for a in sys.argv[2:]]
blocks = list(re.finditer(r'^<<<<<<< ours\n(.*?)^=======\n(.*?)^>>>>>>> theirs\n', s, re.M | re.S))
assert len(blocks) == len(new), (len(blocks), len(new))
for m, t in reversed(list(zip(blocks, new))):
    ours, theirs = m.group(1), m.group(2)
    t = ours if t == 'OURS' else theirs if t == 'THEIRS' else ours + theirs if t == 'BOTH' else t
    s = s[:m.start()] + t + s[m.end():]
open(p, 'w').write(s)
