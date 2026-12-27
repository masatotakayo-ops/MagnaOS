"""Run inside the slice after admin_check.js main and outage: every Admin change is in a Ledger that verifies."""
import sys; sys.path[:0] = ['/app']
from aurora_slice.ledger import check_folder
bad = broken = 0
def read(name):
    global broken
    problems, es = check_folder('/data/' + name); broken += len(problems); return es
def ok(name, c, x):
    global bad
    bad += not c; print("%s  %s  (%s)" % ("PASS" if c else "FAIL", name, x))
top, lab = read('_workspace'), read('lab')
roles = [(e['actor'], e['data']['act'], e['data']['obj']) for e in top if e['type'] == 'admin.action' and e['data'].get('cat') == 'role']
ok("Ledger: each role change asked and set once, by name", roles == [('omar', 'asked', 'ada Admin to Viewer'), ('omar', 'set', 'ada Admin to Viewer'),
   ('omar', 'asked', 'ada Viewer to Member'), ('omar', 'set', 'ada Viewer to Member')], roles)
# the doors() control also asks ada's budget of 999; it stays held
sets = [(e['actor'], e['data']['obj']) for e in lab if e['type'] == 'admin.action' and e['data'].get('cat') == 'budget']
need = [e['data']['id'] for e in lab if e['type'] == 'decision.needed' and 'budget' in e['data'].get('title', '')]
done = [e['data']['id'] for e in lab if e['type'] == 'decision.done' and e['data']['id'] in need]
ok("Ledger: budget 0 and budget 50 each held, decided, and set", sets == [('omar', 'lab 0'), ('omar', 'lab 50')] and len(done) == 2, "%s, %d held, %d decided" % (sets, len(need), len(done)))
blocks = sum(e['type'] == 'policy.block' and 'budget' in str(e['data']) for e in lab)
ok("Ledger verifies", not broken, "%d workspace and %d lab entries, %d budget blocks" % (len(top), len(lab), blocks))
sys.exit(bool(bad))
