from pathlib import Path
def sub(f, old, new):
    p = Path(f); t = p.read_text(); assert t.count(old) == 1, (f, old, t.count(old)); p.write_text(t.replace(old, new))
sub("breaks.py", """'"bot" if', '"member" if'""", """'"agent": "bot"', '"agent": "member"'""")
sub("breaks.py", """ ('ask', 'aurora_contracts/ask.py', 'if len(keys) == 1:', 'if keys:'),\n""", "")
for a in ("if src not in SOURCES:", "if key in MINUTES"):
    p = Path("breaks.py"); p.write_text("".join(l.replace("('settings',", "('ask',") if a in l else l for l in p.read_text().splitlines(True)))
p = Path("tests/test_ask.py"); t = p.read_text()
i = t.index("def test_a_write_that_fails_midway"); j = t.index("def test_only_a_signed_in_person")
t = t[:i] + '''def test_a_write_that_fails_midway_is_rolled_back(ledger, member):
    s, ask = make(ledger)
    real = s.set
    def flaky(key, *a, **k):
        if key == "me.quiet":
            raise OSError("disk full")
        return real(key, *a, **k)
    s.set = flaky
    with pytest.raises(OSError):
        ask.request("turn on quiet hours at 9 pm", member)
    assert s.get("me.quietFrom", member) == 1320 and not ask.done
    assert changed(ledger)[-1] == ("me.quietFrom", 1260, 1320, "ask")

''' + t[j:]
p.write_text(t)
