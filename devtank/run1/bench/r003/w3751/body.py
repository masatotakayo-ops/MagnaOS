import os,re
B=os.environ.get('B','/tmp/claude-0/s/810509977660/bench')
def body(path, sig):
    """(line, text) of the block opened by the first line matching sig; None if absent."""
    L=open(os.path.join(B,path),errors='replace').read().split('\n')
    for i,l in enumerate(L):
        if re.search(sig,l):
            d=0;seen=False;out=[]
            for x in L[i:]:
                out.append(x)
                y=re.sub(r'"(\\.|[^"\\])*"|//.*','',x)
                d+=y.count('{')-y.count('}'); seen=seen or '{' in y
                if seen and d<=0: break
            return i+1,'\n'.join(out)
