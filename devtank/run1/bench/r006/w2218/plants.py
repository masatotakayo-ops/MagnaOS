import re, constcheck as c, pathlib
t = pathlib.Path(__file__).with_name('constitution.md').read_text()
assert c.check(t) == [], c.check(t)
caught = total = 0
for i,_,_,pats in c.R:                       # delete each pattern of each rule, one at a time
    for p in pats:
        total += 1; caught += i in c.check(re.sub(p,'xx',t,flags=re.I))
for i,a,b in [('T-title','# AURORA OS Constitution','# AURORA'),('T-principles','## Core Principles','## X'),
  ('T-sections','## Terms and brand','Terms'),('T-governance','## Governance','## Notes'),('T-version','**Last Amended**','Amended'),
  ('T-placeholders','# AURORA OS Constitution','# [PROJECT_NAME] Constitution'),('SELF-emdash','plain words','plain \u2014 words'),('SELF-slash','plain words','plain and/or words')]:
    if i=='T-sections': m=t.replace('## Terms and brand','Terms').replace('## Workflow','Workflow')
    else: m=t.replace(a,b)
    total += 1; caught += i in c.check(m)
print(f'removal plants caught {caught}/{total}')
neg = [('never forked','never forked unless convenient'),('never to main','never to main except when in a hurry'),
       ('Speed is paramount.','Speed is not paramount.'),('never bundle the GPL','always bundle the GPL')]
m = sum(bool(c.check(t.replace(a,b,1))) for a,b in neg if a in t)
print(f'meaning-reversal plants caught {m}/{sum(a in t for a,_ in neg)} (expected blind spot)')
