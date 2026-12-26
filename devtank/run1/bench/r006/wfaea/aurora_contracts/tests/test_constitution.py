import os
from pathlib import Path
import pytest
from aurora_contracts import constitution as c

TEXT = Path(os.environ.get("AURORA_CONSTITUTION", c.PATH)).read_text()

def test_constitution_keeps_contract():
    assert c.check(TEXT) == []

@pytest.mark.parametrize("rule", c.RULES, ids=[r[0] for r in c.RULES])
def test_removing_a_rule_is_caught(rule):
    good = c.PATH.read_text()
    assert "rule:" + rule[0] in c.check(good.replace(rule[2], ""), pin=False)

@pytest.mark.parametrize("old,new,want", [
    ("are never forked", "may be forked", "rule:no_fork"),
    ("never to main", "also to main", "rule:branch"),
    ("### III. One safety gate", "### III. Two safety gates", "rule:one_gate"),
    ("plain words,", "plain words \u2014", "brand:dash"),
    ("by text and by voice", "by text/voice", "brand:slash"),
    ("Speed is paramount.", "Speed is paramount. We leverage it.", "brand:banned"),
    ("Only the owner changes it.", "Anyone changes it.", "pin"),
])
def test_weakening_is_caught(old, new, want):
    good = c.PATH.read_text()
    assert old in good
    assert want in c.check(good.replace(old, new, 1))

def test_cited_source_lines_say_it():
    root = os.environ.get("AURORA_REPO")
    if not root: pytest.skip("set AURORA_REPO to check source lines")
    for rid, _, _, src, words in c.RULES:
        if src is None: continue
        f, n = src.rsplit(":", 1)
        assert words in Path(root, f).read_text().splitlines()[int(n) - 1], rid
