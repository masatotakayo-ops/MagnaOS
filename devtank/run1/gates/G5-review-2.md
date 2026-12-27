# Gate G5 BUILD - PASSED

Sealed checks passed: 7 of 8. Round 29. 2026-12-27 21:49

# Examiner report: gate G5 BUILD

Artifact judged: E0154, the newest accepted MASTER. Its named evidence is `bench/r029/w6478/out/full.txt`, and the tree that produced it is `bench/r029/w6478/master`. I judged the stack built from that tree. Nothing from other entries counts. Everything ran on copies: `/tmp/g5ex/m` (compose project `g5ex`) for the main stack, and `/tmp/g5ex/m2` (project `g5ex2`) for a second wizard run with fresh names. I ran one stack at a time. Both ended with `down -v`, leaving 0 containers and 0 volumes. My probes are in `/tmp/g5ex/probe` and `/tmp/g5ex/indep`. They use no AURORA code except E0154's own `join.js` WebRTC client, which I fed my own LiveKit tokens.

## Re-run of the entry's own stages

I ran the stages in order on one stack, one command per stage, starting from an empty stack.

- wizard: 0 failed. The Arabic wizard page had 16 surfaces at each width, with 0 Latin strings, 0 left to right, and 0 layout faults.
- restart: 0 failed. The workspace chain held `['aur.worker_answer', 'sys.airgap', 'sys.model', 'sys.model']`, with 0 verify problems.
- truth: 0 failed.
- work: 0 failed (screens and team).
- arabic: 285 PASS, 0 FAIL.
- full: FAIL at all 3 widths. Each width had 1 untranslated string, and the layout and direction checks passed (68, 69, and 70 surfaces, 0 layout faults, 0 left to right). The string is the Ledger line "رُفضت الموافقة: no such desktop", which the Ledger shows after an outsider's refused approve. My S2 probe caused that refusal, so the result depends on order. It is still an English reason on a core screen.
- places: 0 failed.
- deny: 0 failed (deny, send, and outage parts).
- undeny: passed.
- airgap: 24 PASS, 0 FAIL.
- admin: 0 failed. The planted door break went red.
- outage: stopped at its second step. Its script asks lena to start a job, but my S7 probe had already made lena a Viewer, so this failure comes from my own changes and not from the build. It still ended with `down -v`.

## Sealed checks

- S1: FAIL. My random picks from the inventory's live rows were panel/simple-mode, admin/roles, and au/inbox. I tested two of them with no page reload. First, I changed moe's role straight in Keycloak's admin API, from Viewer to Member, and the Admin center showed Member. Second, I put a mail file straight into omar's data folder, and the Inbox showed it. The home screen showed none of the mockup samples I searched for (Mei, 93.0, 14 suppliers, and the rest), and 0 requests went outside. But the desktop switcher only changes the label. After I picked Plant, the home screen still showed Finance's numbers: 2 jobs and $2 spent, against Plant's 27 jobs and $23. Every `/board` call went out with no desktop named. Plant's data appears only through the `?desktop=` test parameter, so a screen labelled Plant shows another desktop's data.
- S2: PASS. From `down -v` I ran the served wizard in Chromium with fresh names: workspace Kestrel Optics, Owner ines, Members ayla and tomas, and a new desktop Optics. Its only 2 FAILs came from my rename, which broke the expected sort order. The Owner correctly saw all 4 desktops. ayla, a Member of Plant only, got 403 on 57 of 57 API calls against Finance, Optics, and the Owner's personal desktop. Those were 8 reads and 11 writes on each desktop. `/workspace` lists only plant for her, `/desktops` gives plant and personal, and `/?desktop=finance` gives 403. On the main stack, lena got 403 on 19 of 19 calls against Finance, and 403 on the Admin center.
- S3: PASS. I changed the model and air-gap settings in the served Settings window. After a full compose down and up, both held, and 12 of 12 desktop effects matched on 4 desktops. The workspace chain held exactly one entry per change. With air-gap on, a listener outside the compose network got 0 connections from the slice and 0 from the model service. Asks were refused on plant and finance (503), and on `/model/ask` (409). All 7 refusals are in the signed workspace Ledger, and the off control reached the listener. Limit: air-gap fences only AURORA's Python processes. The Buzz, LiveKit, and Keycloak containers are not fenced, but none of them made an outside request in these runs.
- S4: PASS. On Finance, pete (Member) tried to approve D1 (group set-up) and D2 (budget). He tried both through the command bar and through `/decide` with his own token, and all 4 attempts got 409 "this person may not approve it". omar, the right Admin, approved D1 and denied D2, each with 200. Downstream, Buzz now holds Finance leads with its members, and the Finance budget is unchanged. The signed desktop chain shows policy.block 55, 56, 57, and 58, and decision.done 60 (approved) and 70 (denied), with chain_ok true. The work stage showed a Member gets 0 approve controls in Decide.
- S5: PASS. The interface made group "Line two" and the agent post, approved in Decide (team stage). My own client reads the relay with its own NIP-98 auth, its own BIP-340 signing and verifying, and its own NIP-01 id. All 5 events read (3 kind 9, 2 metadata) have a correct id and a valid signature. One message is signed by the yield-analyst key 3f7f49be482a2372. The metadata reads private and closed. Non-member moe and a random key both read 0 events.
- S6: PASS. I started "Exam call" from the Meetings screen, which made LiveKit room plant-exam-call. Two participants joined through LiveKit with my own tokens, and the screen showed "In the room now: Exam Two, Exam One". I then stopped LiveKit. Meetings said "The service cannot be reached." within 5 s, and Decide said "LiveKit cannot be reached. Meetings cannot be started or joined until it is back." Both recovered without a reload once LiveKit returned, with the room shown as Ended.
- S7: PASS. lena's job J27 was waiting on its start hold D35. The Plant budget was then lowered to 23, the amount already spent: held as D36, approved, and recorded as admin.action 663. Approving the start then got 409 "desktop budget: cost 1, left 0; nothing was run", and the Ledger recorded policy.block 666. The admin stage drove the same change through the Admin center window: 3 of 3 jobs refused and 0 model calls. Taking lena from Member to Viewer, asked and approved through the Admin door, made her old token 401 on the next call, reads included. The workspace Ledger has admin.action 216 and 219. The Admin center has no "no role" option, so I removed a role by demoting.
- S8: PASS. Arabic at 320, 360, and 1280 by 800 covered 68 to 70 surfaces and 47 windows per width. It showed 0 left-to-right surfaces and 0 overflow, overlap, covered, or squeezed words. The arabic stage gave 285 PASS, with 0 page errors and 0 outside requests. The content security policy allows fonts from the stack only, and the stack serves Inter, DM Mono, and DejaVu for Arabic. One fault: a server refusal reason, "no such desktop", shows untranslated in the Ledger, so the entry's own full walk fails 1 string per width once such a refusal exists. Core UI strings are translated.

Passed: S2, S3, S4, S5, S6, S7, and S8. That makes 7 of 8, and 6 are needed.

## Kill criteria

- A feature that no adopted component provides and that cannot be built as an AURORA service from outside: not met. Every one of the 55 features is served live, or as a named stand-in behind an adapter with its gap stated in `deploy/INVENTORY.md`. No route has been shown impossible.
- AgentVerse OS cannot serve as the base: not met. Its licence allows commercial use (G1 canon E0011 and E0020), and nothing at this gate contradicts that.

RESULT passed=7 total=8 killed=no
