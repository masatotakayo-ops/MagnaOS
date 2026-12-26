#!/usr/bin/env python3
"""python3 apply.py MASTER : stamp the two missing sources on E0054's settings (policy lock, undo).
Each old text must occur exactly once, else nothing is written."""
import pathlib, sys
root = pathlib.Path(sys.argv[1])
EDITS = {
 "aurora_contracts/settings.py": [
  ('n = self._change(key, p, value, desktop, policy=True, src="settings")',
   'n = self._change(key, p, value, desktop, policy=True, src="settings", stamp="admin")'),
  ('def _change(self, key, p, value, desktop, policy, src):',
   'def _change(self, key, p, value, desktop, policy, src, stamp=None):\n'
   '        """src is the channel the caller used; stamp is what the change was (a policy, an undo).\n'
   '        Only lock() and undo() stamp, so no caller of set() can claim either."""'),
  ('self.history.append((key, where, was, value, src))\n        self._note(p.id, key, where, was, value, src)',
   'self.history.append((key, where, was, value, stamp or src))\n        self._note(p.id, key, where, was, value, stamp or src)'),
  ('return self.set(key, p, old, desk, src=src)',
   'return self._change(key, p, old, desk, policy=False, src=src, stamp="undo")'),
 ],
 "tests/test_ask.py": [
  ('assert [c[3] for c in changed(ledger)[3:]] == ["ask", "ask"]',
   'assert [c[3] for c in changed(ledger)[3:]] == ["undo", "undo"]'),
  ('assert changed(ledger)[-1] == ("me.quietFrom", 1260, 1320, "ask")',
   'assert changed(ledger)[-1] == ("me.quietFrom", 1260, 1320, "undo")'),
 ],
 "breaks.py": [
  ("BREAKS = [\n",
   "BREAKS = [\n"
   " ('settings', 'aurora_contracts/settings.py', 'src=\"settings\", stamp=\"admin\")', 'src=\"settings\")'),\n"
   " ('settings', 'aurora_contracts/settings.py', 'src=src, stamp=\"undo\")', 'src=src)'),\n"
   " ('settings', 'aurora_contracts/settings.py', 'value, stamp or src))', 'value, src))'),\n"
   " ('settings', 'aurora_contracts/settings.py', 'was, value, stamp or src)\\n', 'was, value, src)\\n'),\n"
   " ('settings', 'aurora_contracts/settings.py', '\"to\": value, \"src\": src}', '\"to\": value, \"src\": \"settings\"}'),\n"),
 ],
}
out = {}
for rel, edits in EDITS.items():
    t = (root / rel).read_text()
    for old, new in edits:
        if t.count(old) != 1:
            sys.exit("%s: %d matches for %r" % (rel, t.count(old), old))
        t = t.replace(old, new)
    out[rel] = t
tail = (pathlib.Path(__file__).parent / "test_source.py").read_text()
ts = root / "tests/test_settings.py"       # the settings breaks run this file only
assert "def test_each_way_of_changing" not in ts.read_text()
ts.write_text(ts.read_text() + "\n\n# --- source of each change ---\n" + tail)
for rel, t in out.items():
    (root / rel).write_text(t)
print("applied")
