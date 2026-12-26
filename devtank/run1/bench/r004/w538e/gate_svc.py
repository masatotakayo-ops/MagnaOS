#!/usr/bin/env python3
"""E0011 gate on the old BOM, then with one row for the NOCA service archives."""
import json, os, subprocess, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ev'))
old=json.load(open('bom.json'))
new=old+[{"name":"noca-service-archives","licence":"LicenseRef-outbound-not-established","mode":"service","distributed":True,"modified":False,
 "evidence":"/tmp/claude-0/s/810509977660/bench/NOCA/third_party/inventories/controllers/FULL_RELEASE_REVIEW.md","pattern":"does not establish the outbound terms"}]
for name,b in (('19 rows',old),('with NOCA service archives',new)):
    json.dump(b,open('.bom_tmp.json','w'))
    o=subprocess.run([sys.executable,'-B','licence_gate.py','.bom_tmp.json'],capture_output=True,text=True).stdout.split('\n')
    print(name,'->',' | '.join(x for x in o if x.startswith(('BLOCK','BLOCKED'))))
os.remove('.bom_tmp.json')
