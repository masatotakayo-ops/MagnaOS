import json,re,sys
d=json.load(open('strings.json')); src=open('tree/aurora_slice/arabic.js').read()
seen=[];s=set()
for k,v in d.items():
    for t in v:
        if t not in s: s.add(t); seen.append(t)
have=set(re.findall(r"'((?:[^'\\]|\\.)*)':'",src))
seen=[t for t in seen if t not in have]
json.dump(seen,open('todo.json','w'))
print(len(seen),sum(map(len,seen)))
