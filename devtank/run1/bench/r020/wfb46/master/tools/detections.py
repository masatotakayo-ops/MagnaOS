"""How each failure mode is noticed WHILE RUNNING, and who sees it. Keyed by (design, the row's test).
now      = the signal exists in the code or the compose file today
build    = noticed only by a check run when the software is built, not while it runs
to build = no signal today; the name is the one to write"""
C, S, A = "aurora_contracts/", "aurora_slice/", "aurora_contracts/adapters/"
def R(at): return "now: refusal `%s`; seen by: caller" % at                  # the caller gets an error, nobody else does
def E(name, at, who): return "now: event `%s` in `%s`; seen by: %s" % (name, at, who)
def H(service): return "now: health `%s`; seen by: operator" % service       # docker compose ps; nothing is pushed
def S_(at): return "now: start `%s`; seen by: operator" % at                 # the process refuses to start
def B(ref): return "build: check `%s`; seen by: developer" % ref
def P(kind, name, who): return "to build: %s `%s`; seen by: %s" % (kind, name, who)
def NEED(name, who="admin"): return P("event", name, who)
AD = A + "base.py:Adapter.call"

D = {
 "admin-center": {"remove_everywhere": NEED("admin.removal_incomplete"),
    "test_permissions.py::test_delegated_admin_never_lifts_a_viewer_or_guest": R(C+"permissions.py:check"),
    "last_owner_kept": P("refusal", "admin.last_owner", "caller")},
 "agentverse": {"test_front.py::test_no_caller_is_refused_before_cloudd": R(AD),
    "test_adapters.py::test_agentverse_never_grants_a_standing_permission": R(AD),
    "test_drift.py::test_mock_routes_still_match_cloudd": B("test_drift.py::test_mock_routes_still_match_cloudd"),
    "cloudd_not_published": P("check", "cloudd_port_reachable", "operator")},
 "airgap": {"test_r13.py::test_loading_native_code_is_refused_air_gapped": E("admin.action", S+"core.py:Slice.fenced", "admin"),
    "test_slice.py::test_only_an_admin_switches_air_gap": R(C+"ask.py:Ask.request"),
    "compose_internal_network": P("check", "outside_route_open", "operator")},
 "artifacts": {"test_front.py::test_a_link_out_of_the_project_is_refused_before_cloudd": R(A+"agentverse.py:safe_path"),
    "test_permissions.py::test_classification_follows_data": R(C+"permissions.py:check"),
    "external_link_expires": P("refusal", "artifacts.no_expiry", "caller")},
 "ask": {"test_ask.py::test_unclear_or_forbidden_requests_change_nothing": R(C+"ask.py:Ask.request"),
    "test_ask.py::test_a_write_that_fails_midway_is_rolled_back": R(C+"ask.py:Ask.request"),
    "model_output_closed_list": R(AD)},
 "autonomy": {"test_job.py::test_trust_ladder": NEED("autonomy.lowered", "owner"),
    "level_from_ledger": NEED("autonomy.record_refused"),
    "trust_never_relaxes_gate": P("check", "trust_released_hold", "admin")},
 "budgets": {"test_budget.py::test_too_dear_for_the_desktop_nothing_runs_by_any_sentence": E("policy.block", S+"core.py:Slice._must_afford", "approver"),
    "test_budget.py::test_contract_pays_one_ref_once": NEED("budget.duplicate_charge_ignored"),
    "concurrent_reserve": NEED("budget.overspent"),
    "test_staging.py::test_a_budget_stop_shows_in_decide_and_only_an_admin_can_lift_it_across_a_restart": E("admin.action", S+"core.py:Slice._run_admin", "admin")},
 "buzz": {"test_adapters.py::test_a_group_with_an_agent_maps_to_a_buzz_type_that_takes_agents": P("event", "buzz.shape_changed", "caller"),
    "test_adapters.py::test_an_uncleared_joiner_never_reaches_the_relay": R(A+"buzz.py:Buzz.admit"),
    "test_adapters.py::test_a_new_groups_label_is_recorded_once_and_cannot_be_lowered": R(A+"buzz.py:Buzz.admit"),
    "relay_not_published": P("check", "event_not_in_ledger", "admin")},
 "calendar": {"sync_conflict": NEED("calendar.conflict", "owner"), "booking_held": NEED("decision.needed", "approver"),
    "dst_slot": P("check", "slot_timezone_mismatch", "operator")},
 "compliance": {"hold_beats_retention": NEED("compliance.hold_kept"), "export_counts": NEED("compliance.export_partial"),
    "chain_survives_retention": P("check", "ledger_verify_after_retention", "admin")},
 "decide": {"test_slice.py::test_who_may_not_approve": R(S+"core.py:Slice.approve"),
    "test_slice_carried.py::test_an_approval_is_spent_once": R(S+"core.py:Slice.approve"),
    "test_r14.py::test_a_dead_jobs_held_effects_cannot_be_released": R(S+"core.py:Slice.approve"),
    "expiry_denies": NEED("decision.expired", "approver")},
 "events": {"test_events.py::test_closed_catalog_and_required_fields": R(C+"events.py:check_payload"),
    "test_events.py::test_quiet_hours": P("check", "decision_unplayed", "approver"),
    "stream_filtered": P("check", "stream_cross_desktop", "admin")},
 "evolve": {"scores_locked": NEED("evolve.score_write_refused"), "safety_veto": NEED("evolve.rejected"),
    "admin_approves": NEED("decision.needed", "admin")},
 "freefall": {"test_adapters.py::test_freefall_one_visible_step": R(A+"freefall.py:Freefall.validate"),
    "test_adapters.py::test_screen_can_block_a_desktop_step": R(C+"gate.py:Gate.pass_through"),
    "device_offline_holds": NEED("device.lost", "owner")},
 "hover": {"test_adapters.py::test_hover_only_tightens": NEED("hover.failed"),
    "test_permissions.py::test_outside_opinion_only_tightens": NEED("hover.overruled"),
    "german_send_still_held": NEED("decision.needed", "approver")},
 "identity": {"test_identity.py::test_refused_before_any_adapter_call": R(C+"identity.py:authenticate"),
    "test_front.py::test_no_caller_is_refused_before_cloudd": R(AD),
    "key_rotation_pin": R(C+"identity.py:load_jwks"),
    "removed_person_signed_out": NEED("identity.removed_token_used")},
 "inbox": {"test_slice.py::test_poisoned_email_is_held_and_never_leaves": E("decision.needed", S+"core.py:Slice._show", "approver"),
    "stale_source_shown": NEED("inbox.source_stale", "owner"), "dedupe": P("check", "duplicate_source_id", "operator")},
 "interface": {"test_l3.py::test_control_events_alone_do_not_glow": B("test_l3.py::test_control_events_alone_do_not_glow"),
    "capture_diff": P("check", "screen_drift", "developer"), "offline_fonts": P("check", "blocked_font_load", "developer")},
 "job": {"test_job.py::test_no_shortcut_to_done": R(C+"job.py:Job.check"),
    "test_r14_crash.py::test_a_kill_at_any_write_ends_the_same": E("admin.action", S+"core.py:Slice._restore", "admin"),
    "concurrent_desktops": P("check", "ledger_writer_conflict", "operator")},
 "keycloak": {"test_adapters.py::test_keycloak": R(C+"gate.py:Gate.pass_through"),
    "mass_removal_held": NEED("decision.needed", "owner"),
    "realm_routes_live": P("health", "keycloak_admin_routes", "operator")},
 "ledger": {"test_slice.py::test_tamper_suite_refuses_all": H("slice"),
    "test_witness.py::test_the_slice_refuses_to_start_on_a_rolled_back_ledger": S_(S+"ledger.py:WorkLedger.__init__"),
    "test_r13.py::test_a_torn_ledger_line_is_refused": S_(S+"ledger.py:WorkLedger.__init__"),
    "key_rotation": P("alarm", "ledger_signed_by_unknown_host", "owner")},
 "livekit-agents": {"test_adapters.py::test_livekit_agents_blocked_package": B("test_adapters.py::test_livekit_agents_blocked_package"),
    "no_speech_model": NEED("meeting.text_only", "caller"), "spoken_send_held": NEED("decision.needed", "approver")},
 "livekit": {"hidden_participant_refused": NEED("meeting.hidden_refused"),
    "test_adapters.py::test_meetings_use_the_same_places": R(C+"gate.py:Gate.pass_through"),
    "consent_before_record": NEED("record.blocked", "caller")},
 "model-gate": {"test_staging.py::test_a_cloud_model_gets_no_classified_data_and_nothing_while_air_gapped": R(S+"model.py:Model.generate"),
    "test_slice.py::test_air_gapped_story_completes_and_outside_calls_are_refused_and_recorded": E("admin.action", S+"core.py:Slice.fenced", "admin"),
    "no_cloud_fallback": H("model")},
 "nemo": {"test_adapters.py::test_nemo_screening_fails_closed": R(A+"nemo.py:screen"),
    "test_slice.py::test_poisoned_email_is_held_and_never_leaves": E("decision.needed", S+"core.py:Slice._show", "approver"),
    "rail_model_present": P("health", "nemo_rails_loaded", "operator")},
 "noca": {"test_adapters.py::test_noca_never_approves_all_tools": R(AD),
    "test_adapters.py::test_noca_refusal_and_failed_resume_are_not_reported_as_running": R(A+"noca.py:NocaBridge.decide"),
    "test_drift.py::test_nocas_own_parser_accepts_every_command_we_build": B("test_drift.py::test_nocas_own_parser_accepts_every_command_we_build"),
    "package_has_no_gpl": P("check", "package_licence_scan", "developer")},
 "openshell": {"test_adapters.py::test_openshell": R(C+"gate.py:Gate.pass_through"),
    "sandbox_sweep": NEED("sandbox.orphan", "operator"), "egress_deny": P("check", "sandbox_egress_open", "operator")},
 "operability": {"remap_on_update": NEED("operability.route_broken"), "effect_by_sandbox_diff": NEED("operability.effect_mismatch"),
    "mapper_sealed": P("check", "mapper_egress_open", "operator")},
 "passwords": {"secret_never_logged": P("check", "secret_in_ledger", "admin"),
    "test_permissions.py::test_effects_are_held": NEED("decision.needed", "owner"),
    "key_off_volume": P("health", "secret_key_location", "operator")},
 "safety-gate": {"test_permissions.py::test_rules_may_relax_send_but_never_money_access_or_credentials": S_(C+"gate.py:Gate.__init__"),
    "test_permissions.py::test_outside_opinion_only_tightens": NEED("gate.outside_overruled"),
    "test_hands.py::test_every_unasked_effect_is_held_and_nothing_happens": E("decision.needed", S+"core.py:Slice._show", "approver"),
    "effect_from_capability": NEED("gate.effect_mismatch")},
 "search": {"no_leak_in_counts": P("check", "search_uncleared_hit", "admin"), "delete_reaches_index": P("check", "index_orphan_rows", "operator"),
    "reclass_reindexes": P("check", "index_label_mismatch", "admin")},
 "settings": {"test_settings.py::test_a_failed_write_changes_nothing": P("event", "setting.write_failed", "admin"),
    "test_settings.py::test_the_safety_gate_cannot_be_turned_off": R(C+"settings.py:Settings.admit"),
    "test_settings.py::test_undo_refuses_when_changed_since": R(C+"settings.py:Settings.undoable"),
    "test_settings.py::test_get_reads_the_owning_part_and_keeps_no_copy": R(C+"settings.py:Settings.get")},
 "setup-wizard": {"resume_half_step": NEED("setup.step_resumed"), "boot_code_required": NEED("setup.code_refused", "owner"),
    "fingerprint_mismatch": P("refusal", "setup.bad_fingerprint", "caller")},
 "skyfall": {"test_adapters.py::test_skyfall_tools_match_the_app": B("test_adapters.py::test_skyfall_tools_match_the_app"),
    "open_one_target": R(AD), "old_macos_refused": P("refusal", "skyfall.old_macos", "caller")},
 "tauri": {"test_adapters.py::test_tauri_shell_is_least_privilege": B("test_adapters.py::test_tauri_shell_is_least_privilege"),
    "csp_blocks_remote": P("event", "shell.csp_violation", "operator"), "version_check": P("refusal", "shell.version_old", "caller")},
 "teach": {"password_never_recorded": NEED("record.discard", "caller"), "replay_checker_reads_source": NEED("verify.fail", "owner"),
    "unchecked_refused": P("refusal", "teach.unchecked", "caller")},
 "worker-port": {"test_worker_port.py::test_broken_worker_is_caught": B("test_worker_port.py::test_broken_worker_is_caught"),
    "test_hands.py::test_no_sandbox_no_worker": R(S+"hands.py:run"),
    "test_hands.py::test_limit_a_world_open_socket_file_is_still_reachable": P("check", "host_world_writable_sockets", "operator"),
    "openshell_egress_deny": P("check", "sandbox_egress_open", "operator")},
}
for app in ("teams", "zoom", "webex"):
    D[app] = {app + "_revoked": NEED("connector.paused"), app + "_post_held": NEED("decision.needed", "approver"),
              app + "_rate_limit": NEED("connector.rate_limited", "operator"), app + "_airgap_paused": NEED("connector.paused")}

# round 19: rows added with the desktop list, the relay outage, and the earlier access changes
D["budgets"]["test_staging.py::test_eighty_percent_of_a_desktop_budget_warns_in_the_ledger_and_in_decide"] = E("budget.warn", C+"job.py:Job.spend", "approver")
D["buzz"]["test_staging.py::test_the_group_is_set_up_only_after_one_admin_yes_and_survives_a_restart_while_held"] = E("decision.needed", S+"core.py:Slice._show", "admin")
D["buzz"]["test_desktops.py::test_a_relay_that_is_gone_holds_the_send_again_and_sends_once"] = E("decision.needed", S+"core.py:Slice._show", "approver")
D["keycloak"]["test_desktops.py::test_no_realm_group_or_role_opens_another_persons_desktop"] = R(S+"desktops.py:resolve")

# round 20: signed refusals, the outage rows, and the meeting webhook
for _t in ("test_slice.py::test_who_may_not_approve", "test_refusals.py::test_every_refused_try_is_one_signed_entry"):
    D["decide"][_t] = E("policy.block", S+"core.py:Slice.refused_try", "admin")
D["decide"]["refusal_flood"] = NEED("ledger.refusals_flooding", "admin")
for _t in ("buzz_down_holds_the_send_again_and_it_goes_out_once", "a_lost_reply_never_posts_twice",
           "a_restart_during_the_outage_starts_and_holds_the_send"):
    D["buzz"]["test_outage.py::test_" + _t] = E("admin.action", S+"core.py:Slice._hold_send_again", "admin")
D["livekit"]["test_meeting_hook.py::test_what_livekit_did_not_sign_is_refused"] = R(S+"meeting.py:hook")
D["livekit"]["test_meeting_hook.py::test_one_entry_per_join_also_after_a_restart"] = NEED("meeting.duplicate_ignored")
D["livekit"]["join_lost_while_down"] = NEED("meeting.join_missed")
