import importlib.util
sp=importlib.util.spec_from_file_location('b','breaks_slice.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
print(len(m.B))
for i,(mod,old,new) in enumerate(m.B):
    n=open(m.PATH.get(mod,'aurora_slice/%s.py'%mod)).read().count(old)
    if n!=1: print(i,mod,n,repr(old[:70]))
