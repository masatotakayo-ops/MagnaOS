"""Every partial-fit candidate has a decision, and every candidate read has evidence that is really there."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# written by hand from the matrix and the search records, not read from the decisions under test
PARTIAL = {"artifacts", "autonomy", "calendar", "fidelity", "inbox", "integrations", "opcap"}
UNREAD = {"admincenter", "artifacts", "autonomy", "calendar", "desktops", "events", "fidelity", "inbox",
          "integrations", "opcap", "operability", "scapes", "settings", "workspace"}

def load(name):
    with open(os.path.join(ROOT, "spec", name)) as f:
        return json.load(f)

def text(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()

def test_no_plan_leaves_an_adoption_open():
    for i in load("candidates.json"):
        assert "still open" not in text("specs", i, "plan.md"), i

def test_every_partial_fit_has_a_decision_in_its_plan():
    c = load("candidates.json")
    for i in PARTIAL:
        d = c[i]["decision"]
        assert d.startswith(("Adopt. ", "Rejected. ")) and len(d) > 20, (i, d)
        assert "- **Decision**: " + d in text("specs", i, "plan.md")

def test_two_more_candidates_were_read_in_every_row_that_had_unread_results():
    c = load("candidates.json")
    for i in UNREAD:
        read = [x["repo"] for x in c[i]["read"]]
        assert len(set(read)) == 2, (i, read)
        assert not set(read) & set(c[i]["unread"])
        for r in read:
            assert "`%s`" % r in text("specs", i, "plan.md")

def test_every_cited_line_and_licence_is_there():
    n = 0
    for row in load("decisions.json").values():
        for x in ([row["first"]] if row["first"] else []) + row["also"]:
            base = ("spec", "reuse_ev", x["repo"].replace("/", "__"))
            line = text(*base, x["evidence"]["file"]).split("\n")[x["evidence"]["line"] - 1]
            assert x["evidence"]["text"] in line, x["repo"]
            lic = text(*base, x["licence_file"])[:1500]
            assert {"MIT": "Permission is hereby granted", "Apache-2.0": "Apache License"}[x["licence"]] in lic, x["repo"]
            assert x["verdict"] in ("Adopt", "Rejected") and len(x["commit"]) == 40, x["repo"]
            n += 1
    assert n == 35
