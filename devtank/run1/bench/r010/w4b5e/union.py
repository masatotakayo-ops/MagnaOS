# resolve conflict blocks by keeping both sides (used only for append-only lists such as breaks.py)
import re,sys
p=sys.argv[1]; t=open(p).read()
t,n=re.subn(r'^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n',lambda m:m[1]+m[2],t,flags=re.M|re.S)
open(p,'w').write(t); print(p,"union blocks",n)
