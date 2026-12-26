
def test_release_needs_clearance_for_what_the_job_waits_on(ledger):
    from aurora_contracts.job import Job, BadMove
    j = Job("j9", "mo", "plant", "p", ("bot",), ("e",), 1.0, 5, ledger)
    j.start("bot")
    j.hold("bot", "send the pay list", "send", labels=("Personnel: confidential",))
    with pytest.raises(BadMove):
        j.release(perm.Principal("boss", "Owner"))
    j.release(perm.Principal("boss", "Owner", grants=frozenset({"Personnel: confidential"})))
    assert j.state == "running"
