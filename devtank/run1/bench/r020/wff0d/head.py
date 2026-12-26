import re
f="tools/design_head.md"; s=open(f).read()
C=re.compile(r"^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*\n", re.S|re.M)
blocks=C.findall(s)
ours,theirs=blocks[0]
table=theirs.replace('note, and it goes','note, and it goes').replace('`admin.action` "unreachable, held again"','`admin.action` "send failed"')
table=table.replace("| Buzz drops between the checker's two reads of a send that arrived | the job can end as replan although the message is there; \"run it again\" would send it twice | now: event `verify.fail`; admin | open, not tested |",
 "| The checker loses one read back after a send, or the reply to a post is lost | read again, or held again; the next yes finds the message and does not post it twice | now: `admin.action` \"send failed\" when held again; admin | `tests/test_outage.py` (stand-in relay; not injected on the real one) |")
table+="| No admin of a desktop has visited it yet | no set-up is asked for; the send is held again until an admin opens the desktop and a yes is given | now: the held send item; approver | not tested live |\n"
table+="| The asker tries to approve their own access change | refused on both doors, nothing moves | now: one signed `policy.block`; admin | `deploy/staging/gate_check.py`, `tests/test_second_person.py` |\n"
table+="| A desktop has one admin and no Owner | its access changes wait for ever; only the asker's no is accepted | now: the item stays in Decide; approver | open decision, section 5 |\n"
after=[
 '''- One command against a running stack: `sh deploy/smoke.sh NAME`. Result here, on each of two fresh
  stacks: **48 passed, 0 failed, 0 skipped**. It needs only `sh` and `docker` on the host, so it is the same
  command on the Mac; **the Mac run has not been done**.
- Refusals: 20 refused approve and deny tries by people without the right give 20 signed `policy.block`
  entries (12 Plant, 8 Finance).
- Outage (part of smoke): Buzz stopped under a held send; two yeses get 503 and a new held item; after
  Buzz returns the relay goes up by exactly one message. A frozen relay was not rerun on this tree.
- Meeting join: `python3 deploy/join_live.py NAME` after smoke (Linux; needs Node Playwright on the host).
  Result on each stack: 9 passed, 0 failed. A token or a signal socket records nothing, a media join writes
  one signed `meeting.join`, a report signed with another secret gets 401, a redelivery adds nothing.
''',
 '''| plant | 10 jobs (1 held), 1 open, 530 entries, 8 messages | 10 (1 held), 1 open, 531 entries, 8 | 10 done or cancelled, 0 open, 545 entries, 9 |
| finance | 5 jobs (1 held), 1 open, 203 entries, 3 messages | 5 (1 held), 1 open, 204 entries, 3 | 5 done or cancelled, 0 open, 218 entries, 4 |
''',
 '''- Full test files on this tree: @TESTS@. `test.sh`, which also plants a break per contract, was not run
  here. Live planted breaks of earlier rounds were not rerun.
''',
 '''- Open decision for the owner (add to the register): **who may approve an access change?** Built: a second
  person, meaning any other admin or delegated admin of that desktop, or the Owner. The asker may only take
  it back. Two exceptions are built: the Owner may approve their own, and a person may approve their own
  on their personal desktop, which nobody else can reach. Choices left: (a) keep this; (b) also let a sole
  admin approve their own; (c) second person only above a limit, else the asker; (d) no exception for the
  Owner or for personal budgets. Until decided, a new server needs an Owner or two admins per desktop.
  The first group set-up is asked in the name of the admin who visits, so that admin cannot approve it.
- Open: the Mac run; most failure modes have no live signal yet (section 5b); a signed-in person can add
  refusal entries to another desktop's Ledger without limit (a rate limit is needed; not built); unsigned
  callers are not recorded; a join while the slice is down past LiveKit's retries is lost; people's joins
  and meeting end are not recorded; Buzz signing is plain Python and not constant time;
''']
it=iter([table]+after)
s=C.sub(lambda m: next(it), s)
a=s.index("The same admin who asks may approve:"); b=s.index("The first time an",a)
s=s[:a]+'''The person who asked may not say yes (`permissions.may_approve`): another admin or the Owner must, and
the asker may still deny. The Owner, and a person on their own personal desktop, are excepted. '''+s[b:]
s=s.replace("in their name and waits for their yes.","in their name and waits for the yes of another admin.")
s=s.replace("with the staging password; on the server a person gives it.","as the second staging admin `bo`; on the server a person gives it.")
a=s.index("| Tries refused, then accepted"); b=s.index("The warning is shown in", a)
s=s[:a]+'''| Tries refused, then accepted (people without the right) | 22 refused, 10 accepted (each accepted yes refused when repeated) |
| The asker's own yes, then a second admin's | 12 refused (`/decide` and `/say`, nothing moved), 6 accepted: 2 group set-ups and 4 budget changes |
| Same desktop, no right | `mo` (member who did not ask) and `vic` (viewer): approve and deny refused on the start and the send; with `lena`, also on the access changes |
| 80 percent warning | desktop budget 2.50, spent 2: one `budget.warn` with used=0.80, signed in the Ledger, and on the Decide item `Budget warning: 80 percent used`; none at 50 percent |

'''+s[b:]
s=s.replace("A person who joins a desktop after its group was\n  set up","A person who joins a desktop after its group was\n  set up").replace(" Refused approval tries leave no\n  Ledger entry, and a LiveKit join is not an event yet."," ")
s=s.replace("- E0105 is the base. Folded in since: the detection column of E0100 (with its faster slice health check,\n  timeout raised to 30 s), and the no-Docker role test of E0104.",
 "- E0107 is the base. Folded in: the signed refusals of E0106, the meeting join of E0110, and from E0109 the\n  read back before the job leaves running and the start during an outage. E0108 and E0107 both build the\n  desktop list; E0107's `desktops.py` is kept (it refuses hyphenated group names, so one desktop cannot open\n  another's rooms). The role test of E0104 is carried.")
open(f,"w").write(s)
