import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import constcheck

def test_constitution_holds_every_rule():
    with open(os.path.join(ROOT, "constitution.md")) as f:
        text = f.read()
    assert constcheck.check(text) == []
    gate = text[text.index("### III."):text.index("### IV.")]
    assert "GATE" in constcheck.check(text.replace(gate, ""))
    assert "BR-banned" in constcheck.check(text.replace("banned words", "words"))
