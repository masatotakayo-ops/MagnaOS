# MASTER, gate G5, round 24 (cell c005)

Base: E0117 (bench/r022/we0c1/master). Merged: E0119, E0120, E0122, and E0123. E0118 and E0121 were rejected and are not merged.

## Lab checks

| Check | State on this tree | Evidence (bench/r024/wdf7e) |
|---|---|---|
| L1 served by the stack, clean load | Met: 17 of 17 in headless Chromium on the live stack, 47 app ids, 12 themes, 28 requests, 0 outside hosts, 0 console errors or warnings | live2.txt, part l1 |
| L2 screen inventory | Carried: 94 screens (5 live, 1 live input, 88 stand-in) measured on E0117, rows changed by this merge edited, not re-measured | master/SCREENS.md |
| L3 Ask | Met on the live stack with the stand-in model: 3 API checks and 5 browser checks, question job done with 6 Ledger events | live1.txt, part ask |
| L4 brand | Met on the live stack: 111 screen states, 24856 strings, 0 outside, off brand family or weight, em dash, slash, list comma, or glyph finding | live3.txt, part brand |

## Where two entries disagreed

| Point | Kept | Dropped | Why |
|---|---|---|---|
| Fonts and copy | E0123 (brand.py): Inter 500 and 600 with Cyrillic, weights rewritten, listed copy fixes | E0120 font list (Latin only) and its web.localise | E0123 walked 111 screen states and found that Latin faces alone let Cyrillic words fall back |
| Content security policy | E0120: same origin only, no unsafe-eval, on every response | E0123: allowed unsafe-eval, pages only | The stricter one passes E0120's live run and E0123's walk on this tree |
| Sign-in, cookie, artwork stand-ins | E0120 (web.py) | none | Only E0120 has them |
| E0120's three font tests and two names in web_check.py | Rewritten against brand.py | the old assertions | They tested the dropped code |

## Added by the merge: the card law

A server job's status on screen is copied from GET /state. The page never computes it.

1. After every read of /state, each server card takes the server's state: queued with an open decision is Waiting on you, queued without one is Scheduled, verifying is Running, replan is Waiting on you, failed and cancelled are Paused.
2. A server card is outside both mockup demo timers.
3. The page reads /state on load and every 4 seconds while visible.

Before (E0119): the page said J1 was done while the server held it queued with D1 open. After: the page said waiting for the whole 150 s of E0119's drift script (drift_merged.txt). tests/test_cards.py forces a wrong status, reloads, and checks the Work card and the Decide card. Breaks: 4 of 4 planted breaks go red and the unbroken tree is green (plants.txt, plants.py).

## Tests

805 passed, 10 skipped (suite_al.txt 385 and 10, suite_mz.txt 420). Live checks in the slice container: 20 PASS, 0 FAIL across gate, refusal, up, live, and meeting (live4.txt), and 3 of 3 door checks (live3.txt).

## Not done

- Work, Decide, and Ledger still show the mockup's sample cards beside server data. The Ledger screens call no route.
- Not run on this tree: restart, verify kill, outage, desktop, and workspace checks, the whole smoke.sh in one run, and the Mac.
- One live start failed because the Buzz container exited at load 22 (live2_failed.txt); the next start passed.
- Open trunk slots closed here: none (wizard, Settings, Admin center, Arabic).
- Owner decision still open: who may approve access changes. The setting stays off.

## Run

sh bench/r024/wdf7e/live.sh ask            (stack up, Ask checks, down -v)
sh bench/r024/wdf7e/live.sh l1 web         (served interface in Chromium)
sh bench/r024/wdf7e/live.sh web brand      (brand walk)
sh bench/r024/wdf7e/live.sh checks         (gate, refusal, up, live, meeting)
cd bench/r024/wdf7e && python3 -B plants.py
