"""Writes specs/<service>/design.md. Signatures and line counts are read from the code, never typed here.
In FAIL rows: 'what breaks > what AURORA does > test' where test is file::name, or a short todo name."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
from test_designs import symbol
sys.path.insert(0, os.path.join(ROOT, "tools"))
from detections import D as DETECT
C, S, A = "aurora_contracts/", "aurora_slice/", "aurora_contracts/adapters/"
D = {}
def d(slug, title, summary, deps, store, built, plan, data, fail, est, cost="", live="", gates=""):
    D[slug] = dict(title=title, summary=summary, deps=deps, store=store, built=built.split(), plan=plan,
                   data=data, fail=fail, est=est, cost=cost, live=live, gates=gates)
new = lambda s, sig: "services/%s.py:%s" % (s, sig)

# ---- kernel services
d("job", "Job model", "The one unit of work. State changes are events; only the checker closes a job.",
  "Work Ledger, permissions", "Ledger events; rebuilt on restart",
  C+"job.py:Job "+C+"job.py:Job.step "+C+"job.py:Job.hold "+C+"job.py:Job.check "+C+"job.py:Job.cancel "+S+"restore.py:job",
  ["jobs:JobStore.of_desktop(self, desktop)", "jobs:Runner.run_all(self, desktops)"],
  ["Job: id, asked_by, desktop, project, agents, engines, budget, trust, state, steps, evidence, result, paid refs",
   "States: queued, running, held, verifying, replan, done, failed, cancelled; the closed table is job.MOVES"],
  ["A caller marks a job done without evidence > refused; only check() reaches done > test_job.py::test_no_shortcut_to_done",
   "A kill between two writes > replay from the Ledger ends as the unbroken run > test_r14_crash.py::test_a_kill_at_any_write_ends_the_same",
   "Two desktops run jobs at once > each job is locked on its own; one Ledger writer > concurrent_desktops"], 250)
d("ledger", "Work Ledger", "Signed, hash-chained record of every step; the single source for Activity, Decide, and audit.",
  "Ed25519 (ours), optional outside witness; Buzz audit log is the planned second copy", "ledger.jsonl, head.json, ledger.key (mode 600)",
  S+"workspace.py:Workspace.anchor "+S+"workspace.py:Workspace.admit "+S+"workspace.py:problems "+
  S+"ledger.py:WorkLedger.emit "+S+"ledger.py:WorkLedger.commit "+S+"ledger.py:check_folder "+S+"witness.py:Witness.note "+C+"events.py:Ledger.check",
  ["ledger:WorkLedger.export(self, since, classes)", "ledger:WorkLedger.rotate_key(self, new_key)", "ledger:mirror_to_buzz(entry, relay)"],
  ["Entry fields: seq, type, ts, actor, desktop, job, data, prev, sig", "Head record: count, head hash, signature; witness holds the same notes on another account"],
  ["A desktop chain is deleted or put back older > not opened, health red, other desktops served > test_workspace.py::test_an_older_or_deleted_desktop_is_refused",
   "A desktop chain is rewritten with its own key > the workspace chain no longer matches > test_workspace.py::test_a_history_rewritten_with_the_desktops_own_key_is_refused",
   "Killed after a desktop write, before the anchor > allowed; those entries are not yet covered > test_workspace.py::test_entries_written_after_the_last_anchor_are_allowed_and_not_yet_covered",
   "Both chains are put back together > seen only by an anchor outside the server > test_workspace.py::test_putting_back_both_chains_together_needs_an_outside_anchor",
   "The workspace chain is changed > no desktop is served until it is repaired > test_workspace.py::test_a_changed_workspace_chain_stops_the_start",
   "An entry is edited, removed, or reordered > the ledger refuses to open > test_slice.py::test_tamper_suite_refuses_all",
   "An older copy is put back > the witness refuses start > test_witness.py::test_the_slice_refuses_to_start_on_a_rolled_back_ledger",
   "Power loss leaves a torn line > refused, a person repairs > test_r13.py::test_a_torn_ledger_line_is_refused",
   "The signing key is stolen > witness limits rollback only; rotation is not built > key_rotation"], 300,
  "ledger_emit 4.8 ms and a full check of 100 entries 398 ms (pure Python Ed25519); the check grows linearly, so checkpointed verification is needed before large ledgers.")
d("decide", "Decide", "One queue of everything waiting on a person, with evidence, who may approve, and an undo window.",
  "Safety gate, budgets, job model", "Ledger events decision.needed and decision.done",
  S+"core.py:Slice.approve "+S+"core.py:Slice.deny "+S+"core.py:Slice.approvable "+C+"gate.py:Gate.approve "+C+"permissions.py:may_approve",
  ["decide:Queue.items(self, principal)", "decide:Queue.expire(self, now)", "decide:Queue.undo(self, item_id, principal)", "decide:Queue.add_from(self, source, evidence)"],
  ["Item: id, job, title, body, kind, source, effect, desktop, requester, owner, digest, labels, undo window"],
  ["The wrong person approves > refused, the item stays, and the try is a signed refusal in the Ledger > test_slice.py::test_who_may_not_approve",
   "A refused try leaves no trace > every refused approve and deny is one signed policy.block entry naming the person > test_refusals.py::test_every_refused_try_is_one_signed_entry",
   "One yes is used twice > the token is popped on first use > test_slice_carried.py::test_an_approval_is_spent_once",
   "The job dies while an item is open > the held effect cannot be released > test_r14.py::test_a_dead_jobs_held_effects_cannot_be_released",
   "An item waits past its undo or expiry time > no expiry is built yet; expiry must deny, never allow > expiry_denies"], 350,
  gates="Warn at 80 or past 80 percent is recorded as an owner confirmation still open on the board.")
d("safety-gate", "Safety gate", "Every effect passes one verdict: allow, hold, or block. The stricter opinion wins; approvals are single use.",
  "permissions, Hover, NeMo", "pending and approved tables in memory, mirrored in the Ledger",
  C+"gate.py:Gate.verdict "+C+"gate.py:Gate.pass_through "+C+"gate.py:Gate.approve "+C+"permissions.py:check "+C+"front.py:front_call",
  ["safety_gate:five_questions(step, screen, previous)", "safety_gate:classify_effect(capability)"],
  ["Effects: read, write, send, delete, pay, access, credential, outside_write; pay, access, and credential may never be relaxed",
   "Question 1 target and 5 one clear target come from the capability card, 2 from the effect, 3 from NeMo, 4 from the checker"],
  ["With the second-person setting on (off by default, the owner has not decided), an admin approves the access change they asked for > refused on both doors, another admin or the owner must say yes > test_second_person.py::test_the_asker_cannot_approve_an_access_change",
   "A rule tries to relax money, access, or credentials > the gate refuses to start > test_permissions.py::test_rules_may_relax_send_but_never_money_access_or_credentials",
   "An outside screen says Allow to a held effect > ignored, only tightening counts > test_permissions.py::test_outside_opinion_only_tightens",
   "A worker acts without asking > the jail leaves one port that holds it > test_hands.py::test_every_unasked_effect_is_held_and_nothing_happens",
   "An effect is wrongly labelled read > effect must come from the declared capability, not the label > effect_from_capability"], 300,
  "gate_verdict under 0.001 ms; Hover keyword rules alone hold 9 of 32 risky strings (E0006), so they add nothing but tightening.")
d("budgets", "Budget Economy", "Money and request limits per job and desktop, on AgentVerse's spend record.",
  "Job model, AgentVerse spend record, settings aur.warn", "spent counters and paid refs in the Ledger",
  C+"job.py:Job.afford "+C+"job.py:Job.spend "+S+"core.py:Slice.set_budget "+S+"core.py:Slice.retry",
  ["budgets:read_spend(agentverse_record)", "budgets:reset_daily(now)"],
  ["Job: budget_money, budget_requests, spent, paid refs, warn_at 0.8", "Desktop: allowance and spent by its other jobs; agent allowance is not built"],
  ["A cost is too dear > nothing runs, by any sentence > test_budget.py::test_too_dear_for_the_desktop_nothing_runs_by_any_sentence",
   "A restart charges twice > one ref is paid once > test_budget.py::test_contract_pays_one_ref_once",
   "Two jobs spend one allowance at once > reserve under one lock before the first effect > concurrent_reserve",
   "A person raises the budget > the stopped job continues, and the budget survives a restart > test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart",
   "A budget is changed without a yes > the gate holds it as an access change; one approval, once > test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart",
   "Spending passes 80 percent unseen > budget.warn is signed into the Ledger and shown on the Decide item > test_staging.py::test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide"], 250,
  "No money is measured here: the model is a stand-in. Price per run stays 'not measured' until a real model reports tokens.")
d("autonomy", "Earned autonomy", "Trust per agent and routine: Propose, Act with review, Act and report.",
  "Job model, Ledger", "derived from verify.pass and verify.fail events; never stored as a free value",
  C+"job.py:next_trust",
  ["autonomy:level_of(ledger, agent, desktop)", "autonomy:offer_takeover(ledger, pattern)", "autonomy:apply(job, level)"],
  ["Inputs: verified jobs without human correction, failed checks, reverted changes; threshold 5"],
  ["A failed check follows a good run > one level down > test_job.py::test_trust_ladder",
   "An agent writes its own record > level is computed from signed checker events only > level_from_ledger",
   "High trust releases a held effect > trust never changes the gate's HOLD set > trust_never_relaxes_gate"], 200)
d("operability", "Operability layer", "Maps each installed app to callable actions, tests each by asking, and scores coverage.",
  "AgentVerse store, NOCA worker for screen only functions, model gate", "capability cards in the workspace database",
  C+"adapters/base.py:Adapter.call "+C+"adapters/base.py:Op",
  ["operability:map_app(app, sandbox)", "operability:card(function, how, risk, undo)", "operability:score(cards, runs)", "operability:publish_check(manifest)"],
  ["Card: app, function, route (API, MCP, or screen), effect class, undo, ask phrases, last test result, app version"],
  ["An app updates and a route breaks > score falls and the Fully operable mark is removed > remap_on_update",
   "The mapper marks a delete as read > effect is confirmed by a sandbox diff before use > effect_by_sandbox_diff",
   "App text tries to instruct the mapper > runs sealed with no outside network > mapper_sealed"], 1500,
  "Per app: one mapping run plus one asked test per function; model requests not measured.", gates="Sandbox needs KVM: not run here.")
d("evolve", "Evolve", "Notices repeated work, proposes routines, and keeps a changed prompt only if it beats the current one.",
  "Ledger, AgentVerse routines, held-out test sets", "candidates and scores in the workspace database; locked scores are read only",
  C+"job.py:next_trust",
  ["evolve:find_repeats(ledger, threshold=5)", "evolve:compare(current, candidate, heldout)", "evolve:offer(candidate)"],
  ["Candidate: pattern, job ids, proposed routine, scores on held-out, replay, and safety sets, admin decision"],
  ["A candidate edits its own score set > sets are outside its write area > scores_locked",
   "A change wins on tests and fails safety > any safety drop rejects > safety_veto",
   "An update ships unapproved > admin approval is required in version 1 > admin_approves"], 700)
d("settings", "Settings service", "One place for every setting, written through to the part that owns it, with undo.",
  "Keycloak, Buzz, LiveKit, AgentVerse, Tauri interfaces", "locks and AURORA values; other values stay in their owner",
  C+"settings.py:Settings.get "+C+"settings.py:Settings.set "+C+"settings.py:Settings.lock "+C+"settings.py:Settings.undo "+C+"settings.py:Settings.admit",
  ["settings:register_app_manifest(manifest)", "settings:writer_for(owner)"],
  ["Catalog: data/settings.json (key, type, choices, scope, owner, default, lock); 8 of 92 held by adopted parts today (E0021)"],
  ["A write to the owning part fails > nothing changes > test_settings.py::test_a_failed_write_changes_nothing",
   "Someone turns the gate off > fixed value > test_settings.py::test_the_safety_gate_cannot_be_turned_off",
   "Undo after a later change > refused > test_settings.py::test_undo_refuses_when_changed_since",
   "The owning part changes a value behind AURORA > read from the owner, no copy kept > test_settings.py::test_get_reads_the_owning_part_and_keeps_no_copy"], 500)
d("ask", "Ask and assistant", "One place to ask; every screen action has a sentence.",
  "Engines, job model, settings, adapters", "none of its own",
  C+"ask.py:intent "+C+"ask.py:Ask.request "+C+"ask.py:Ask.undo "+S+"core.py:Slice.ask "+S+"core.py:Slice.say "+S+"answer.py:question "+S+"answer.py:begin "+S+"answer.py:end",
  ["ask:route(text, principal, engines)", "ask:catalog_phrases(adapters, cards)"],
  ["Intent: verb, object, value; unknown text becomes a model request, never an action",
   "Answer job: a sentence that starts with no command word; its answer is data and is never read as a command"],
  ["The model does not report a finished answer > the job fails with the reason > test_ask_answer.py::test_without_the_models_done_report_nothing_is_answered",
   "An unclear request > changes nothing > test_ask.py::test_unclear_or_forbidden_requests_change_nothing",
   "A multi change request half fails > rolled back > test_ask.py::test_a_write_that_fails_midway_is_rolled_back",
   "A model invents an operation > closed operation list per adapter > model_output_closed_list"], 600, "ask_intent under 0.01 ms for the fixed sentences; model routing not measured.")
d("model-gate", "Model gate", "The one way to a model. The model is one setting: stand-in here, Ollama on the Mac, server models later.",
  "Ollama or vLLM, AgentVerse llm capability, classification labels", "request record per job",
  S+"model.py:Model.reply "+S+"core.py:Slice.cloud_model "+S+"egress.py:fence",
  ["model_gate:complete(prompt, job, data_class)", "model_gate:choose(desktop_setting, data_class)"],
  ["Record: job, model, local or cloud, tokens, data class; keys stay in the gate"],
  ["Classified text is sent to a cloud model > refused by data class > test_staging.py::test_a_cloud_model_gets_no_classified_data_and_nothing_while_air_gapped",
   "Air-gapped and a cloud call is tried > refused and recorded > test_slice.py::test_air_gapped_story_completes_and_outside_calls_are_refused_and_recorded",
   "The model is down > the job waits and says so; no silent cloud fallback > no_cloud_fallback"], 250, "About 57 tokens per second for a 9B model on the owner's Mac (charter Mac results).")
d("worker-port", "Worker port", "One door to any screen worker, so NOCA or the stand-in can be swapped with no core change.",
  "NOCA, OpenShell, Linux namespaces", "worker task files; AURORA keeps the record",
  S+"workers.py:Port "+S+"hands.py:jailed "+S+"hands.py:request "+A+"noca.py:NocaBridge.pull "+A+"noca.py:NocaBridge.decide",
  ["workers:Port.openshell_policy(self, task)"],
  ["Task: job id, query, mode; events: step, approval request, question, verdict"],
  ["A worker acts before asking > conformance rules fail it > test_worker_port.py::test_broken_worker_is_caught",
   "No sandbox can be made > no worker runs > test_hands.py::test_no_sandbox_no_worker",
   "A world open socket file on the host > still reachable, a known limit > test_hands.py::test_limit_a_world_open_socket_file_is_still_reachable",
   "Real OpenShell egress is open > deny all but the port > openshell_egress_deny"], 200, gates="NOCA sandboxes are stand-ins through G5.")
d("identity", "Identity and front gate", "Keycloak token to Principal; deny by default in front of AgentVerse.",
  "Keycloak realm, Buzz signing keys", "pinned signing key thumbprints",
  C+"identity.py:authenticate "+C+"identity.py:load_jwks "+C+"front.py:front_call "+C+"front.py:http_transport",
  ["identity:map_groups(claims)", "identity:issue_buzz_key(person)", "identity:sync_directory(since)"],
  ["Principal: id, kind, role, desktops, clearances, owner, expiry"],
  ["A forged or expired token > refused before any adapter > test_identity.py::test_refused_before_any_adapter_call",
   "A request with no token reaches cloudd > refused at the front > test_front.py::test_no_caller_is_refused_before_cloudd",
   "Keycloak rotates its key > unknown thumbprint is refused until pinned by an admin > key_rotation_pin",
   "A removed person holds a live token > short token life plus sign out > removed_person_signed_out"], 300, "token_verify 0.17 ms per call.")
d("events", "Event contract and stream", "A closed catalog of events; the interface plays them.",
  "Ledger, server stream", "data/events.json",
  C+"events.py:check_payload "+C+"events.py:plays "+S+"server.py:make",
  ["events:stream(principal, since)"],
  ["Catalog entry: type, sound, visual, source, required and typed fields"],
  ["An unknown event or field > refused > test_events.py::test_closed_catalog_and_required_fields",
   "Quiet hours hide a decision > decision.needed still plays > test_events.py::test_quiet_hours",
   "A viewer receives events of another desktop > filter by permission before sending > stream_filtered"], 150)
d("interface", "Interface and fidelity", "AgentVerse's Svelte desktop restyled to the mockup, packaged in Tauri; no business logic.",
  "Event stream, service APIs, mockup", "none",
  S+"server.py:page "+A+"tauri.py:Tauri.capability",
  ["interface:capture(screen, theme, size)", "interface:compare(capture, reference, tolerance)"],
  ["Inputs: state endpoint and events; fonts Inter and DM Mono bundled for offline use; a content security policy in the shell"],
  ["A control event alone paints a held glow > only worker events do > test_l3.py::test_control_events_alone_do_not_glow",
   "A screen drifts from the mockup > capture diff fails the release > capture_diff",
   "Fonts load from the internet > air-gap test with network off > offline_fonts"], 6000)
d("airgap", "Air-gapped mode", "One admin switch; no outside call; the change is in the Ledger.",
  "Egress fence, settings, offline bundles", "workspace.mode events",
  S+"egress.py:fence "+S+"egress.py:local",
  ["airgap:verify_bundle(path, fingerprints)", "airgap:pause_connectors(connectors)"],
  ["Mode, who switched it, when; bundle manifest with fingerprints"],
  ["Native code opens a socket past the hook > loading it is refused > test_r13.py::test_loading_native_code_is_refused_air_gapped",
   "A member switches the mode > only an admin > test_slice.py::test_only_an_admin_switches_air_gap",
   "Another container reaches out > compose network has no outside route > compose_internal_network"], 250, gates="The process hook is not a network boundary; the server needs a firewall rule.")
d("setup-wizard", "First-run wizard", "One wizard, 15 steps for a company and 14 for one person; each step can be skipped, resumed, or asked.",
  "Settings service, Keycloak, AgentVerse first boot", "step state in settings; setup.done",
  C+"settings.py:Settings.set",
  ["wizard:steps(path)", "wizard:apply(step, answers, principal)", "wizard:resume(state)"],
  ["Step: id, path, answers, done or skipped"],
  ["A step dies half way > rerun is safe, writes are idempotent > resume_half_step",
   "A stranger reaches the wizard first > one time boot code printed on the server > boot_code_required",
   "A model file fails its fingerprint > step blocked > fingerprint_mismatch"], 700)
d("admin-center", "Admin center", "One console on Keycloak, Buzz memberships, AgentVerse grants, and settings.",
  "Keycloak Admin API, Buzz, AgentVerse grants, Settings", "none of its own; reads owners",
  A+"keycloak.py:Keycloak.build "+C+"permissions.py:delegated "+C+"settings.py:Settings.lock",
  ["admin:remove_person(person, principal)", "admin:matrix(desktop)", "admin:licences()"],
  ["People, groups, roles, agents with owners and budgets, devices, policies"],
  ["A removed person keeps access in one part > removal runs all parts and reports each > remove_everywhere",
   "A delegated admin lifts a viewer > never > test_permissions.py::test_delegated_admin_never_lifts_a_viewer_or_guest",
   "The last owner is removed > refused > last_owner_kept"], 1200)
d("inbox", "Inbox", "Messages from Outlook, Gmail, Teams, Zoom, Webex, and Buzz in one list, sorted by an agent.",
  "Connector APIs, Buzz query, model gate", "message index with source, label, and bucket",
  A+"buzz.py:Buzz "+S+"mail.py:Mail.build",
  ["inbox:pull(source, cursor)", "inbox:sort(message)", "inbox:reply(message, text, principal)"],
  ["Item: source id, thread, sender, class, bucket (Needs you, For your information, Waiting on others, Done)"],
  ["A mail body instructs the agent > content is data; any send is held > test_slice.py::test_poisoned_email_is_held_and_never_leaves",
   "A source is down > the list says which source is stale > stale_source_shown",
   "A pull repeats > dedupe by source id > dedupe"], 900, gates="Cloud accounts: not run here.")
d("calendar", "Calendar", "Two way sync with Outlook and Google; Find a time across people and agents.",
  "Microsoft Graph, Google Calendar API, LiveKit", "events with source id and etag", A+"base.py:Adapter.call",
  ["calendar:sync(source, token)", "calendar:find_time(people, length, window)", "calendar:book(slot, principal)"],
  ["Event: source id, etag, start, end, time zone, attendees, class"],
  ["Both sides changed one event > newer etag wins and the loser is kept in the Ledger > sync_conflict",
   "A booking sends invites > held as a send > booking_held",
   "Daylight saving shifts a slot > stored with time zone > dst_slot"], 800, gates="Cloud accounts: not run here.")
d("artifacts", "Artifacts", "Every version in the project's git, large files in storage, every change signed; class follows data.",
  "AgentVerse file and git API, storage.s3 capability", "project git and object storage",
  A+"agentverse.py:safe_path "+C+"permissions.py:classify_output",
  ["artifacts:save(job, path, content, sources)", "artifacts:share(artifact, target, principal)", "artifacts:history(artifact)"],
  ["Artifact: id, project, path, version, class, sources, job"],
  ["A dangling link writes outside the project > refused by the file adapter > test_front.py::test_a_link_out_of_the_project_is_refused_before_cloudd",
   "A summary of confidential data goes to an open group > class follows sources > test_permissions.py::test_classification_follows_data",
   "An external link never expires > expiry is required > external_link_expires"], 600)
d("search", "Search", "One index that returns only what the asker is cleared to see.",
  "Buzz search, Postgres full text (postgres:17 in staging)", "index rows with class and desktop",
  C+"permissions.py:cleared "+C+"permissions.py:enter",
  ["search:index(item)", "search:query(text, principal)"],
  ["Row: kind, ref, desktop, class, text, updated"],
  ["A hit leaks through snippet or count > filter before ranking and counting > no_leak_in_counts",
   "Deleted data stays indexed > delete events remove rows > delete_reaches_index",
   "A class is raised after indexing > row updated on the event > reclass_reindexes"], 500)
d("compliance", "Compliance", "Retention, legal holds, eDiscovery export, recording consent, and audit export.",
  "Ledger, search, artifacts, Buzz", "policies and holds in the database",
  S+"ledger.py:check_folder",
  ["compliance:apply_retention(now)", "compliance:hold(subject, principal)", "compliance:export(query, principal)"],
  ["Policy: type, keep days; hold: subject, who, since"],
  ["Retention deletes held data > hold wins > hold_beats_retention",
   "An export skips a source > export lists every source and its count > export_counts",
   "Retention breaks the chain > the Ledger keeps hashes; only bodies in other stores are deleted > chain_survives_retention"], 700)
d("teach", "Teach by showing", "Records a task, makes a routine, and replays it sealed before it may run.",
  "Freefall buttons, worker screen, AgentVerse routines", "recording steps, then a routine",
  S+"workers.py:Port",
  ["teach:record(session)", "teach:to_routine(steps)", "teach:replay_check(routine)"],
  ["Step: button pressed, screen crop, target; password fields are never read"],
  ["A password is typed while recording > field is skipped > password_never_recorded",
   "Replay passes on the wrong target > checker reads the source, not the worker > replay_checker_reads_source",
   "An unchecked routine is scheduled > refused > unchecked_refused"], 700, gates="Screen capture on a laptop: not run here.")
d("passwords", "Passwords and Access", "Model and app keys; agents never see them; the gate adds them to requests.",
  "AgentVerse account pools, a sealed store on the server", "encrypted secrets; only names are listed",
  C+"gate.py:Gate.pass_through",
  ["passwords:put(name, secret, principal)", "passwords:inject(request, name)"],
  ["Secret: name, desktop, allowed apps, last use"],
  ["A secret appears in the Ledger or an event > values are never payload fields > secret_never_logged",
   "An agent asks to read a key > credential effect is held, never relaxable > test_permissions.py::test_effects_are_held",
   "The server disk is copied > encryption key kept off the data volume > key_off_volume"], 400)

# ---- adapters: transport in, component rules validated, gate first
def adapter(slug, title, cls, summary, store, data, fail, est, plan, live="", gates="", extra=""):
    path = A + slug.replace("-", "_") + ".py"
    built = " ".join("%s:%s" % (path, n) for n in cls.split()) + " " + A + "base.py:Adapter.call" + extra
    d(slug, title, summary, "the %s public interface, pinned" % title, store, built, plan, data, fail, est, live=live, gates=gates)
adapter("agentverse", "AgentVerse", "AgentVerse.validate AgentVerse.build safe_path", "Base platform through cloudd's HTTP API, behind the front gate.",
  "AgentVerse's own store", ["Ops: list_projects, delete_project, grant, read_file, write_file, prompt, answer_permission; HTTP routes in AgentVerse.HTTP"],
  ["cloudd has no authorization > only the front reaches it > test_front.py::test_no_caller_is_refused_before_cloudd",
   "A standing permission skips the gate > never accepted > test_adapters.py::test_agentverse_never_grants_a_standing_permission",
   "cloudd changes a route > drift test against pinned routes > test_drift.py::test_mock_routes_still_match_cloudd",
   "Someone reaches cloudd's port directly > it sits on a network only the front joins > cloudd_not_published"], 300,
  ["agentverse:build_from_pinned_commit()"], live="Build cloudd from the pinned commit and run the route suite against it.", gates="Incus projects are stand-ins until the server move.")
adapter("noca", "NOCA", "Noca.validate Noca.build NocaBridge.pull NocaBridge.decide NocaBridge.resume", "Screen worker driven by its command line; its events become AURORA events.",
  "NOCA's task files", ["Ops: run, status, events, pause, stop, respond, answer, resume; --approve-tools is never passed"],
  ["NOCA pauses before tool calls, not effects > the whole run is held, and the jail holds unasked effects > test_adapters.py::test_noca_never_approves_all_tools",
   "A failed resume is reported as running > reported as it is > test_adapters.py::test_noca_refusal_and_failed_resume_are_not_reported_as_running",
   "A new NOCA version changes a command > its own parser must accept ours > test_drift.py::test_nocas_own_parser_accepts_every_command_we_build",
   "GPL archives end up in our package > fetched at install only > package_has_no_gpl"], 250,
  ["noca:Noca.install_services(self)"], live="Run a real NOCA worker on the server inside OpenShell.", gates="Sealed desktops need KVM and a GPU: not run here.")
adapter("openshell", "OpenShell", "OpenShell.build", "Sandbox lifecycle over the gateway's gRPC service.",
  "gateway state", ["Ops: create, list, exec, stop, delete"],
  ["A command runs without a yes > exec is an outside write and is held > test_adapters.py::test_openshell",
   "A sandbox is left running after a job ends > sweep stops it > sandbox_sweep",
   "Policy allows outside network > deny all but the AURORA port > egress_deny"], 250,
  ["openshell:OpenShell.policy(self, task)"], gates="Gateway not run here.")
adapter("freefall", "Freefall", "Freefall.validate Freefall.build", "The user's own computer, one visible step per gate decision.",
  "none", ["Ops: observe, tasks, act, stop; run_task and set_mode are left out on purpose"],
  ["Two steps hide in one line > refused > test_adapters.py::test_freefall_one_visible_step",
   "Hover says block > blocked > test_adapters.py::test_screen_can_block_a_desktop_step",
   "The laptop drops off mid step > the job holds; no blind retry > device_offline_holds"], 500,
  ["freefall:DeviceBridge.pair(self, device, principal)", "freefall:DeviceBridge.send(self, step)"],
  live="An AURORA device service on the laptop connects out to the server (E0024).", gates="Desktop control: not run here.")
adapter("skyfall", "Skyfall", "Skyfall.validate Skyfall.build", "Offline Mac agent through its nine MCP tools.",
  "none", ["Ops: look, screenshot, click, type, press, scroll, drag, open, stop; look and screenshot are reads"],
  ["Tool names drift > list is checked against the app's source > test_adapters.py::test_skyfall_tools_match_the_app",
   "open gets an app and a URL > refused > open_one_target",
   "The Mac runs an older macOS > say so at pairing; fall back to Freefall > old_macos_refused"], 250,
  ["skyfall:check_platform(info)"], live="Rerun on the Mac after it moves to macOS 27.", gates="Needs Apple silicon and macOS 27: not run here; the Mac was on 26.3.")
adapter("hover", "Hover", "Hover.opinion", "Hover's guard as a second opinion that may only tighten.",
  "none", ["Verdicts: Allow, Confirm, Block; anything else is Block"],
  ["Hover errors or answers oddly > block > test_adapters.py::test_hover_only_tightens",
   "Its Allow is read as permission > the gate takes the stricter verdict > test_permissions.py::test_outside_opinion_only_tightens",
   "Non English risky words pass its rules > effect class decides, not words > german_send_still_held"], 120,
  ["hover:load_judge(path)"], live="Lift the judge code at the pinned commit.")
adapter("nemo", "NeMo Guardrails", "screen", "Input screening before text reaches an agent.",
  "none", ["screen(text, rail): only an explicit True passes"],
  ["The rail errors > blocked > test_adapters.py::test_nemo_screening_fails_closed",
   "A rail passes an injection > sends are still held by the gate > test_slice.py::test_poisoned_email_is_held_and_never_leaves",
   "The rail model is missing offline > start fails loudly > rail_model_present"], 150,
  ["nemo:load_rails(config)"], live="Run the rails with a local model; no rail model has run here.")
adapter("buzz", "Buzz", "Buzz plan_group", "People and groups; AURORA adds labels and clearances from outside.",
  "Buzz relay (Postgres, Redis 7.2)", ["Ops: read_group, post, react, create_group, add_member, open_dm, canvas; labels live in AURORA's records"],
  ["A group type refuses agents or a DM passes 9 people > mapped to a private stream > test_adapters.py::test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents",
   "An uncleared joiner is added > never reaches the relay > test_adapters.py::test_an_uncleared_joiner_never_reaches_the_relay",
   "A label is lowered later > recorded once, cannot be lowered > test_adapters.py::test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered",
   "A client posts to the relay directly and skips the gate > relay is reachable only through AURORA > relay_not_published",
   "The checker loses one read back after a send > it reads again; the job ends done, not replan, and nothing is posted twice > test_outage.py::test_one_lost_read_back_is_read_again_and_the_job_is_done",
   "A group is set up without a yes > the whole plan is one held access change; it runs once, on the approved bytes > test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held",
   "The relay is gone when an approved send runs > the unused yes is dropped, the send is held again, and it lands once when the relay is back > test_desktops.py::test_a_relay_that_is_gone_holds_the_send_again_and_sends_once",
   "Buzz is down when a held send is approved > the job is held again with a new Decide item and a Ledger entry, the caller gets 503, and it is sent once after a later yes > test_outage.py::test_buzz_down_holds_the_send_again_and_it_goes_out_once",
   "The relay stores the message but its reply or the read back is lost > held again; the next yes finds the message and does not post it twice > test_outage.py::test_a_lost_reply_never_posts_twice",
   "The slice dies after a send and before the job ends, Buzz away at the next start > the record is kept, the desktop waits, the check finishes when Buzz is back > test_verify_kill.py::test_kill_before_read_back_then_relay_away",
   "The slice restarts during the outage with an approved send > it starts, holds the send again, and waits for a yes > test_outage.py::test_a_restart_during_the_outage_starts_and_holds_the_send"], 700,
  ["buzz:subscribe(channels, since)"], live="Staging signs events to aurora/buzz:82f5941 and reads them back (deploy/smoke.sh).", gates="Voice module with GPL espeak-ng is not used.", extra=" "+S+"buzz_live.py:LiveBuzz.as_signer "+S+"core.py:Slice.set_up_group")
adapter("livekit", "LiveKit", "LiveKit.validate LiveKit.build", "Meetings and huddles over the RoomService API.",
  "LiveKit server; recordings in project storage", ["Ops: start_meeting, who_is_there, remove, send_note, set_permission, end_meeting"],
  ["A hidden agent listens > refused > hidden_participant_refused",
   "An uncleared person joins a classified room > place labels apply > test_adapters.py::test_meetings_use_the_same_places",
   "Recording starts without consent > blocked until every join has seen the notice > consent_before_record",
   "Someone else posts a join to AURORA > the signature is checked and nothing is written > test_meeting_hook.py::test_what_livekit_did_not_sign_is_refused",
   "LiveKit delivers one join twice > one Ledger entry > test_meeting_hook.py::test_one_entry_per_join_also_after_a_restart",
   "AURORA is down when an agent joins > LiveKit retries, then drops it: the join is missing from the Ledger > join_lost_while_down"], 700,
  ["livekit:person_token(principal, room)", "livekit:record(room, consent)"], live="An agent joins livekit-server v1.14.1 with its own token (deploy/smoke.sh); a media connection from Chromium writes meeting.join (deploy/join_live.py).", extra=" "+S+"meeting.py:agent_token "+S+"meeting.py:hook "+S+"meeting.py:joined")
adapter("livekit-agents", "LiveKit agents", "check_packages", "Agents that attend meetings, take notes, and answer.",
  "notes saved as artifacts", ["Package list is checked; the local inference package is never installed"],
  ["The blocked package is installed > build fails > test_adapters.py::test_livekit_agents_blocked_package",
   "Speech models are not on the server > the agent joins as text only and says so > no_speech_model",
   "An agent acts on spoken words > effects go through the gate and Decide > spoken_send_held"], 800,
  ["livekit_agents:NoteTaker.join(self, room)", "livekit_agents:NoteTaker.finish(self)"], gates="Speech quality needs a GPU: not run here.")
adapter("keycloak", "Keycloak", "Keycloak.build", "Sign-in broker and directory through the Admin REST API.",
  "Keycloak's database", ["Ops: list_people, add_person, change_person, sign_out, add_to_group"],
  ["A person is added without a yes > held as an access effect > test_adapters.py::test_keycloak",
   "Directory sync removes many people at once > held above a limit for an owner > mass_removal_held",
   "The realm drifts from the Admin API file > run against the real container > realm_routes_live",
   "A realm group or role names another person's desktop > personal desktop keys are reserved, and only their owner resolves to them > test_desktops.py::test_no_realm_group_or_role_opens_another_persons_desktop"], 250,
  ["keycloak:import_realm(path)"], live="Run the five operations against keycloak 26.8.4; routes rest on documentation today.")
adapter("tauri", "Tauri", "Tauri.capability Tauri.build", "Desktop shell with the least permissions.",
  "none", ["Commands: title, show, hide, focus, emit; capability file lists only these"],
  ["The webview gets shell or file access > capability test fails > test_adapters.py::test_tauri_shell_is_least_privilege",
   "Page content loads from outside > content security policy > csp_blocks_remote",
   "An old shell talks to a new server > version check at connect > version_check"], 200,
  ["tauri:shell_config(server_url)"], live="The shell builds and shows the mockup on the owner's Mac (charter).")
for slug, name, how, est in (("teams", "Microsoft Teams", "Microsoft Graph, a Teams bot, and a Teams app", 1500),
                             ("zoom", "Zoom", "meetings, recordings, transcripts, and Team Chat APIs, the meeting SDK, and a Zoom App", 1200),
                             ("webex", "Cisco Webex", "messages, meetings, recordings, and transcripts APIs, a bot, and an embedded app", 1100)):
    d(slug, name + " connector", "AURORA complements %s through official interfaces." % name, how, "cursors, tokens in Passwords and Access",
      A + "base.py:Adapter.call",
      ["%s:connect(admin_consent)" % slug, "%s:pull(cursor)" % slug, "%s:post(chat, text, principal)" % slug, "%s:join_as_note_taker(meeting)" % slug],
      ["Mirrored item: source id, chat or meeting, sender, time, class"],
      ["Consent or token is revoked > connector pauses and tells the admin > %s_revoked" % slug,
       "A post leaves the company > held as a send > %s_post_held" % slug,
       "Rate limit > back off and keep the cursor > %s_rate_limit" % slug,
       "Air-gapped > connector paused > %s_airgap_paused" % slug], est, gates="Vendor cloud and app approval: not run here; build against a mock first.")

def write(slug, x, out):
    built = []
    files = []
    for ref in x["built"]:
        path, name = ref.split(":")
        sig = symbol(path, name)
        assert sig is not None, (slug, ref)
        built.append("- built `%s:%s%s`" % (path, name, sig))
        if path not in files:
            files.append(path)
    plan = []
    for p in x["plan"]:
        mod, rest = p.split(":", 1)
        plan.append("- to build `services/%s.py:%s`" % (mod, rest))
    rows, todo, have = [], [], []
    for f in x["fail"]:
        mode, what, test = [s.strip() for s in f.split(" > ")]
        if "::" in test:
            have.append(test)
        else:
            todo.append(("todo test_" + test, mode, what))
            test = "todo test_" + test
        rows.append("| %s | %s | %s | `%s` |" % (mode, what, DETECT[slug].get(mode) or DETECT[slug][test.replace("todo test_", "")], test))
    counts = ", ".join("`%s` %d lines" % (p, sum(1 for _ in open(os.path.join(ROOT, p)))) for p in files)
    text = ["# Implementation Plan: %s" % x["title"], "", "**Branch**: `%s` | **Date**: 2026-12-26 | **Design gate**: G4" % slug, "",
      "## Summary", "", x["summary"], "",
      "## Technical Context", "", "**Language/Version**: Python 3 for the service and contracts; adopted parts keep their own",
      "", "**Primary Dependencies**: " + x["deps"], "", "**Storage**: " + x["store"], "",
      "**Testing**: pytest, then the staging stack smoke test", "", "**Target Platform**: Linux server; Docker staging through G5", "",
      "**Constraints**: adopted parts are not forked; data stays on the server", "",
      "## Constitution Check", "",
      "Asking: each interface a person can use gets a sentence in Ask. Gate: every effect goes through the safety gate. "
      "Adopt first: only glue is written. Sovereign: no data leaves the server except where a person approves a send.", "",
      "## Project Structure", "", "Built code stays where it is. New code goes in `services/` (one module per service) with its tests in `tests/`.", "",
      "## Complexity Tracking", "", x["gates"] or "No violation of the constitution to justify.", "",
      "## Interfaces", ""] + built + plan + ["", "## Data", ""] + ["- " + s for s in x["data"]] + [
      "", "## Failure modes", "", "| What breaks | What AURORA does | Detected by | Test |", "|---|---|---|---|"] + rows + [
      "", "## Cost", "",
      "- Running: " + (x["cost"] or "not measured; no load test has run for this part."),
      "- Already written (shared files are counted in each design that uses them): " + counts + ".",
      "- To build: about %d lines of product code and tests (estimate by this cell, not measured). Licence fee: none for AURORA code." % x["est"],
      "", "## Test plan", "",
      "1. Contract (runs now): " + (", ".join("`%s`" % t for t in have) or "none yet") + ".",
      "2. To write first, each failing before its code exists:"] + ["   - `%s`: plant '%s'; expect: %s" % t for t in todo] + (
      [] if todo else ["   - none"]) + [
      "3. Live: " + (x["live"] or "run the same tests against the staging stack with the real component in place of its stand-in."), ""]
    folder = os.path.join(out, slug)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "design.md"), "w") as f:
        f.write("\n".join(text))

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "specs")
for slug, x in D.items():
    write(slug, x, OUT)
print("designs written: %d" % len(D))
