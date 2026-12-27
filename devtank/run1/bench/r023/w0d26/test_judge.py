import copy, json, os, pytest, judge
W = os.path.dirname(os.path.abspath(__file__))
INV = json.load(open(W + "/inventory.json")); M = json.load(open(W + "/measured.json"))
def test_inventory_agrees_with_served_page(): assert judge.judge(INV, M) == []
def test_red_on_bridge_broken_tree():
    assert len(judge.judge(INV, json.load(open(W + "/measured_naive.json")))) == 8
def row(i, s): return next(r for r in i["rows"] if r["screen"] == s)
PLANTS = {
 "row_removed": lambda i, m: i["rows"].pop(0),
 "ledger_claimed_live": lambda i, m: row(i, "app:ledger").update(backing="mixed", api=["GET /state"]),
 "invented_route": lambda i, m: row(i, "app:ledger").update(unused=["GET /ledger"]),
 "feature_dropped": lambda i, m: [r.update(features=[f for f in r["features"] if f != "inbox"]) for r in i["rows"]],
 "empty_reason": lambda i, m: row(i, "app:store").update(reason=" "),
 "work_called_standin": lambda i, m: row(i, "app:work").update(backing="stand-in"),
 "screens_vanished": lambda i, m: [m["screens"].pop(k) for k in list(m["screens"]) if k.startswith("admin:")],
 "new_screen": lambda i, m: m["screens"].update({"app:new": {"chars": 1, "live": False}}),
}
@pytest.mark.parametrize("name", PLANTS)
def test_planted_break_is_caught(name):
    i, m = copy.deepcopy(INV), copy.deepcopy(M)
    PLANTS[name](i, m); assert judge.judge(i, m)
    if os.environ.get("PLANT_SHOW"): raise AssertionError(judge.judge(i, m)[0])
