# E0073: no facts to compare is not a pass; evidence that cannot be read is a failed check, not a crash
from lib import sub
C = "aurora_slice/core.py"
sub(C, '''        seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
        new = [e for e in seen if''', '''        try:        # evidence that cannot be read is a failed check, never a crash that strands the job (E0073)
            seen = self.buzz(checker).call(checker, "read_group", job.desktop, {"channel": self.channel})
        except OSError:
            seen = []
        new = [e for e in seen if''')
sub(C, '''            said = bool(new) and all(re.search(r"(?<![\\w.])%s(?!\\w|\\.\\d)" % re.escape(str(facts[k])), new[0]["content"])
                                     for k in self.story["facts"])
''', '''            wanted = [str(facts[k]).strip() for k in self.story["facts"]]
            said = bool(new and wanted) and all(wanted) and all(      # an empty list compares nothing
                re.search(r"(?<![\\w.])%s(?!\\w|\\.\\d)" % re.escape(w), new[0]["content"]) for w in wanted)
''')
open("master/tests/test_evidence.py", "w").write('''"""E0073: each way the evidence can vanish ends in Replan, never Done."""
import json, shutil, os
import pytest
from aurora_slice import core
from aurora_slice.__main__ import person
from test_slice import recorded

CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aurora_slice", "config")

@pytest.mark.parametrize("fault", ["deleted", "emptied", "broken", "no-facts", "blank-facts"])
def test_vanished_evidence_means_replan(fault, tmp_path):
    shutil.copytree(CONFIG, tmp_path / "config")
    story = core.load_story(str(tmp_path / "config" / "story.json"))
    s, me = core.Slice(story), person(story)
    s.say(story["request"], me)
    s.say("approve the start", me)
    path = tmp_path / "config" / story["file"]
    if fault == "deleted":
        path.unlink()
    elif fault == "emptied":
        path.write_text("{}")
    elif fault == "broken":
        path.write_text("{")
    else:
        story["facts"] = [] if fault == "no-facts" else ["blank"]
        path.write_text(json.dumps(dict(json.loads(path.read_text()), blank=" ")))
    s.say("approve the send", me)
    assert s.jobs["J1"].state == "replan" and len(s.buzz_mock.log) == 1 and recorded(s)
    assert [e["type"] for e in s.ledger.feed() if e["type"].startswith("verify.")] == ["verify.fail"]
''')
