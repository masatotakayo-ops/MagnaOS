import sys
root = sys.argv[1]
def sub(path, old, new):
    p = root + "/" + path
    s = open(p).read()
    assert s.count(old) == 1, (path, old, s.count(old))
    open(p, "w").write(s.replace(old, new))
M = "tools/make_designs.py"
sub(M, '''S+"core.py:Slice.set_budget "+S+"core.py:Slice.retry",''',
       '''S+"core.py:Slice.set_budget "+S+"core.py:Slice.retry "+S+"admin_effects.py:Admin",''')
sub(M, '''"Desktop: allowance and spent by its other jobs; agent allowance is not built"],''',
       '''"Desktop: allowance and spent by its other jobs; agent allowance is not built",
   "Setting a desktop budget is a gated call (aurora.set_budget, effect access): held in Decide, approved once, recorded"],''')
sub(M, '''  ["A cost is too dear > nothing runs, by any sentence''', '''  ["A budget change is not approved > the old budget stays > test_gated_admin.py::test_a_budget_changes_only_after_approval_and_a_no_leaves_it",
   "A yes for one amount is used for another or twice > refused > test_gated_admin.py::test_a_token_for_one_amount_does_not_set_another_or_work_twice",
   "A cost is too dear > nothing runs, by any sentence''')
sub(M, '''  ["A group type refuses agents or a DM passes 9 people''', '''  ["A group is set up without a yes > nothing reaches the relay until an admin approves in Decide > test_gated_admin.py::test_group_set_up_sends_nothing_until_an_admin_approves_and_only_once",
   "The relay fails during an approved set-up > the yes is spent and a new item asks again > test_gated_admin.py::test_a_relay_failure_spends_the_yes_and_asks_again",
   "A group type refuses agents or a DM passes 9 people''')
H = "tools/design_head.md"
sub(H, "| POST /budget | amount, desktop | 409 unless a person who is owner, admin, or delegated admin |",
       "| POST /budget | amount, desktop | 409 unless a person who is owner, admin, or delegated admin; returns the held Decide item, nothing changes yet |")
sub(H, "Buzz object used for an AURORA group:", """**The two workspace effects pass the safety gate.** Setting up a group's Buzz stream and setting a
desktop budget are calls of one adapter (`aurora_slice/admin_effects.py`, effect `access`, which no rule
may relax). Each is held in Decide, approved once, and recorded (`decision.needed`, `decision.done`,
`admin.action`). After a fresh start an admin approves one group item per desktop before agents can post.
Live stack, counted in Buzz's PostgreSQL and the Plant Ledger file:

| State | Buzz channels, members | Ledger group calls, budget changes | A job with budget 0 asked for |
|---|---|---|---|
| Before this change, nobody approved | 2, 10 | 0, 1 | refused: the budget changed with no approval |
| Fresh stack, after member and other desktop tried to approve | 0, 0 | 0, 0 | starts: the budget did not change |
| After one approval each on Plant; a second approval gets 409 | 1, 5 (Plant) | 1, 1 | refused by budget |

Buzz object used for an AURORA group:""")
sub(H, """- Open: the group is made by the workspace at start and not through a gated adapter call; setting a budget
  is permission-checked and recorded but does not pass the safety gate; Buzz signing""",
"""- Open: a set-up cut off part way asks a person again, and whether Buzz accepts the repeated create is not
  tested; Buzz signing""")
sub(H, "**33 passed, 0 failed, 0 skipped** (8 service", "**37 passed, 0 failed, 0 skipped** on a fresh stack and 33 on the second run, when the groups already exist (8 service")
sub(H, "9 sign-in and story checks, 4 live checks)", "9 sign-in and story checks, 4 group approval checks on the first run, 4 live checks)")
