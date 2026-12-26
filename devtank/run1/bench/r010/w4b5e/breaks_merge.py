# merge breaks.py as a list: master + entries SRC added to base - entries SRC removed from base
import runpy,sys,re
B,S,M=sys.argv[1:]
L=lambda p:runpy.run_path(p)["BREAKS"]
b,s,m=L(B),L(S),L(M)
gone=[x for x in b if x not in s]; add=[x for x in s if x not in b and x not in m]
out=[x for x in m if x not in gone]+add
head=open(M).read().split("BREAKS = [")[0]
open(M,"w").write(head+"BREAKS = [\n"+"".join(" %r,\n"%(x,) for x in out)+"]\n")
print("breaks: +%d -%d = %d"%(len(add),len(gone),len(out)))
