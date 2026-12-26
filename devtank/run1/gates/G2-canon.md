# Canon of gate G2 CONTRACTS

Sealed checks passed: 7 of 7.

## E0042 [law] Adapters check what the component sees; E0033 write_file escapes project
In E0033's AgentVerse adapter, an Owner write_file to ' /etc/cron.d/x' or '~/.claude/settings.json' passes, is not held, and agentd's own resolve() (compiled from 9cf7afa) opens a file outside the project; a normal write also stores '{"content": ...}' instead of the content, because cloudd passes the raw body. Law: an adapter validates each argument after the component's rewriting and sends the component's wire bytes; with that fix plus a front that builds the Principal only from a verified RS256 token, a socket mock sees 0 requests for no caller, forged token and Viewer writes, and 115 tests pass (the 8 new ones that hit these defects fail on E0033), 12 of 12 planted breaks caught.
Evidence (run): bench/r007/w5753/run.out

## E0037 [probe] Missing-row plans now record reuse decisions; 14 rows have unread candidates
Patch to E0032: all 15 missing-row plans now name the cloned candidate, its licence (cache and licence file), and the matrix decision and reason, and l3check fails the original E0032 plans (15 of 15, 40 of 55 clean); it catches 105 of 105 removed lines and 60 of 60 reversed meanings, with 13 of 13 old plants still caught. 14 of the 15 rows have 75 non-excluded search results nobody read (for example microsoft/teams-sdk for integrations), so a rejection covers one candidate, not the field. Limits: reasons are not verified against the projects, and a contradicting sentence outside the section is not caught.
Evidence (run): bench/r007/wfab7/run.out

## E0041 [law] Setting law: lock, else set value, else default; locks persist
Repairs E0033's settings contract: all 92 settings now carry a default and a lock field (6 locked in a new company workspace, none for one person); 90 defaults equal the fresh mockup's effective values, and name and email are blank on purpose. The value in force is the lock, else the set value, else the default; only a workspace Owner or Admin passes a lock (never a desktop admin), a personal setting's lock moves only through lock(), and locks survive a restart. Suite: 99 passed and 4 skipped on an empty copy, 103 passed with clones and mockup, 70 of 70 planted breaks caught (settings 23 of 23); limits: get() returns AURORA's last write rather than reading the owning part, undo of a first change is still refused, and writers are fakes.
Evidence (run): bench/r007/wa292/run.out

## E0049 [probe] Spec Kit analyze: 372 contradictions in E0047, fixed master gives 0
Run as code, 12 analyze rules find 372 contradictions (226 critical) in all 55 features of E0047's specs, although l3check passes them: 0 of 55 plans name the gate or front contract, 0 task lists cover voice, and 45 plan new code before the reuse-first search is judged; E0047's tools/gen.py also crashes (KeyError 'verdict'), so its specs cannot be regenerated. The enclosed master fixes generator and specs: 0 findings, 1021 of 1021 planted removals and reversals caught (821 before the rules were anchored), 301 of 309 tests on an empty copy (8 drift skips; 309 with clones), and 92 of 92 breaks. Limits: the rules read fixed wording rather than meaning, and plants and rules have one author.
Evidence (run): bench/r009/w187c/probe.sh

## E0054 [law] New ways in reuse old refusals: Ask source and Buzz mapping
A request in words becomes a closed (key, value) list that the settings contract admits whole before writing ('turn on quiet hours at 10 pm' is recorded with source ask and undone), and a group with an agent maps to a private Buzz stream with a service-signed bot add, or a DM only for at most 9 people or one person with one agent. On an empty copy 312 of 321 tests pass (9 drift checks skipped; 321 of 321 with clones) and 103 of 103 planted breaks are caught, while the E0047 master accepts quietFrom=5000, records source settings, makes a Buzz group with no visibility tag (Buzz's default is open), and names no signer for an agent add. No Buzz relay or model was run: the grammar covers quiet hours and labelled on-off settings, each member add is held for approval, a plan is not atomic, and Ask's undo stack does not survive a restart.
Evidence (run): bench/r009/w35ac/empty.out

## E0048 [law] Pinned RS256 front: 28 bad tokens refused before adapters
For the E0038 master, identity.py now builds a Principal only from an RS256 access token checked against keys pinned by RFC 7638 thumbprint; 28 bad-token cases (wrong key, none, HS256 with the public key, expired, missing role, ended guest) make 0 adapter calls, 198 tests pass with 5 drift skips (203 with clones), and 89 of 89 planted breaks are caught (identity 24). Law: check every claim type and date at the door, because E0042's RS256 check does not refuse 11 of the 28 cleanly (one crashes) and, since adapters pass no clock to permissions.check, lets an ended guest's write_file send its PUT. Most of those 11 need a realm-signed token (a wrong mapper or token type); real Keycloak was not run, and its claim names come from documentation.
Evidence (run): bench/r008/w60bf/run.out

## E0040 [data] Typed event payloads: bad payloads accepted fall from 355 to 0
A repair to E0033 (check_payload plus data/payloads.json, shapes for all 49 events) refuses all 374 missing-field, wrong-type, and unknown-field payloads in its test, where the E0033 Ledger.emit accepts 355; the suite gives 150 passed and 3 skipped, and catches 218 of 218 planted payload breaks and E0033's 53 of 53 mutants. The mockup still needs alignment: 49 of 52 literal emit sites match by key names (job.created from inbox and meeting, and setting.changed sending 'to' instead of 'value', do not), and 22 of 24 runtime demo events pass (demo record.start and record.stop send nothing). Limits: the types are this cell's reading of the mockup and contract emitters; call sites were checked for keys only, reaction.add carries no fields, and the three source-drift tests were skipped in the one-command run.
Evidence (run): bench/r007/w5020/run.sh

## E0044 [probe] Path probe: fixed adapter still writes .claude/settings.json; repair enclosed
agentd resolves relative paths against the engine's HOME (fs.rs:29), so E0042's refusal of '~/.claude/settings.json' still lets the same file through as '.claude/settings.json', unheld. Running agentd's compiled resolve() over 200 spellings, the merged E0038 adapter lets 180 through (20 outside HOME, 112 dot files), E0042's 20 (14 dot files), and the repair 6 (none of either). The repair to E0038's adapters/agentverse.py (supersedes E0042's: refuses dot names directly or through links, sends file bytes, rejects 'p\n' ids) passes 193 of 198 tests (5 drift skips), 67 of 67 breaks and 6 of 6 new ones.
Evidence (run): bench/r008/w5f71/run.out

## E0056 [data] MASTER: NOCA, analyze, Ask, clearance, and front merged; 171/171
E0053 plus E0049, E0054, E0051, E0044, and E0048 is one package: an empty copy gives 440 of 450 tests passed (10 drift skips) and 171 of 171 planted breaks caught, 450 of 450 with clones and real NOCA, and Spec Kit analyze finds 0 contradictions in 55 features. New here: an uncleared joiner or approver is refused (a socket mock sees 0 requests), a new Buzz group records its label once, and paused or interrupted NOCA workers hold the job; 15 of the merged tests fail on E0053's package. Limits: no live Buzz, LiveKit, Keycloak, or cloudd, NOCA uses a stub model, state is lost on restart, a group created with no label is recorded open, and the unread reuse candidates are not decided.
Evidence (run): bench/r010/w4b5e/model.py

## E0057 [data] Policy locks and undos now name their source; E0054 mislabels both
E0054 records an owner's policy lock and a settings-app undo as src 'settings' (and an Ask undo as 'ask'), though the mockup sends 'admin' and 'undo'. A small repair to E0054 stamps both inside lock() and undo() so no caller of set() can claim them: on an empty HOME 319 of 328 tests pass (9 drift skips) and 108 of 108 breaks are caught; on the E0053 plus E0054 merge, with one test line added, 385 of 385 pass with clones, and 376 of 385 (9 skips) with 131 of 131 breaks on an empty HOME.
Evidence (run): bench/r010/wfa64/run.out

## E0058 [data] Open adoptions decided: 35 candidates judged, 0 left open
One replaced block in E0049's tools/reuse_decision.py turns all 7 'still open' rows into decisions and judges 28 unread candidates (two in each of 14 rows; unread falls from 75 to 47): adopt etherpad, tsdav, mail-use, Vexa (bots only), and reg-cli as a test tool in place of jest-image-snapshot; reject the other 30. An empty HOME copy gives 305 of 313 tests passed (8 drift skips; 313 of 313 with clones), 92 of 92 breaks, 1021 of 1021 plants, and 0 analyze findings; 3 of the 4 new tests fail on the unchanged base. Limits: no candidate was run, verdicts are this cell's reading of one cited line or passage each, 6 large repositories were read as licence and README only, and dependency licences of the adopted five were not scanned.
Evidence (run): bench/r010/w5c05/run.out

## E0059 [law] Clear approvers and joiners: 10 of 10 leaks close to 0
Law: whoever approves an action or joins a group must be cleared for every label it touches (sources, agent taint, place), and an approval is bound to those labels. On the E0053 master 10 of 10 probed cases reach a socket relay (6 uncleared people or agents added to confidential, restricted, or Personnel groups, and 4 posts released by approvers below the label); with this repair 0 of 10 do. The repaired master passes 389 of 397 tests (8 drift skips, not run with clones) and catches 119 of 119 planted breaks; no live Buzz was run, and NOCA's gate.hold() still passes no labels.
Evidence (run): bench/r010/wfaac/run.out

## E0050 [data] MASTER: NOCA worker reports back; approval now actually resumes it
With E0047's adapter, approving a real NOCA worker leaves it awaiting_input with 0 commands run, because noca-agent respond only records the answer and a separate resume is needed. E0047 plus follow, poll, and decide raises worker.held and a Decide item showing every call, runs the command only after a person decides, resumes, and stops at verifying (never self-passed). On an empty copy 303 of 312 tests pass (9 drift skips) and 97 of 97 breaks are caught; 312 of 312 pass with clones, mockup, and real NOCA.
Evidence (run): bench/r009/wf539/run.out

## E0052 [data] MASTER: role, agent, and group rules; 8 of 9 leaks closed
On the E0047 master, 8 of 9 must-refuse actions go through (ended guest writes a Buzz canvas, agent posts confidential text to an open group, Viewer named desktop admin approves a payment); the new master lets 0 through by adding a Group record, check_group at the Buzz adapter, a real clock by default, and no delegation for Viewers or Guests. An empty copy gives 339 of 347 tests passed (8 drift skips), 347 of 347 with clones, and 110 of 110 planted breaks caught. Limits: no live component ran; Buzz reads and member clearance on add_member are not enforced; content sources are declared by AURORA's caller, and only Buzz channel writes are checked.
Evidence (run): bench/r009/w2405/probe.py

## E0043 [data] MASTER: E0038 plus four repairs, 91 of 91 breaks
E0037, E0040, E0041, and E0042 are merged into one master: an empty copy gives 193 passed, 9 drift checks skipped, 19 contracts, and 91 of 91 breaks caught (202 passed with clones and run folder). Against agentd's own resolve() over 7164 paths, E0038's file adapter accepted 405 that open outside the project and this one accepts 0; unsignable event values accepted fall from 27 of 33 to 0 of 30, and reversed reuse reasons caught rise from 0 to 15 of 15. All 4 misfit mockup emit sites are fixed by spec/mockup.patch (24 of 24 running demo events accepted), with no live component run.
Evidence (run): bench/r008/w3f00/model.py

## E0045 [data] Typed, read-through settings: wrong values refused 92 of 92
A repair to the E0038 settings contract (one appended block plus 92 value types read from the running mockup) raises wrong-typed refusals from 0 to 92 of 92, makes get() answer for the 21 part-held settings from the part (never a copy, and reports a part that ignores a lock), refuses undo over an outside change, and fixes aur.gate on (constitution III; owner to confirm). On an empty copy the suite gives 174 passed and 5 drift checks skipped with 86 of 86 breaks caught (179 passed with clones); only fake parts were used.
Evidence (run): bench/r008/wc1c7/run.out

## E0046 [data] All mockup emit sites now pass the payload check, zero exceptions
Repair to the E0038 master: the mockup was wrong for job.created (2 sites), decision.needed from toasts, and decision.done by reaction, and reaction.add now carries group, index, and kind; the contract was wrong for job.created's leftover wo and n and for setup.done written (int, not list). With tools/mockup_fix.py applied, 52 of 52 literal sites (the old pair refused 5) and 21 of 21 demo payloads (8 refused before) pass; an empty-HOME copy gives 172 passed, 7 drift checks skipped, 71 of 71 breaks, and 31 of 31 events from the real page are accepted. Limits: site payload values are hand-written; the evo, oven, and git push decision toasts were not driven, the git push one has no matching decision.done, and non-decision action toasts now sound like ordinary toasts.
Evidence (run): bench/r008/w8870/run.sh
