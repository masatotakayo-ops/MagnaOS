// Regression: the base's own Work, Decide, and Ledger browser check (deploy/screens_check.py) on the changed tree.
const cp=require('child_process');
try{ process.stdout.write(cp.execSync(`python3 -B ${process.env.DEPLOY}/screens_check.py ${process.env.PROJECT} /tmp/${process.env.PROJECT}-shots`,{timeout:390000}).toString()); }
catch(e){ process.stdout.write(String(e.stdout||e)); process.exit(1); }
