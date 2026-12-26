import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.jobs import Job


def test_only_checker_with_evidence_finishes():
    j = Job("sara", "Plant", 10)
    j.move("running", "agent"); j.move("checking", "agent")
    with pytest.raises(ContractError):
        j.move("done", "checker")
    j.evidence.append("log")
    with pytest.raises(ContractError):
        j.move("done", "agent")
    j.move("done", "checker")
    assert j.state == "done" and len(j.trail) == 3


def test_budget_required():
    with pytest.raises(ContractError):
        Job("sara", "Plant", 0)


def test_package_comes_from_this_folder():
    import aurora_contracts
    here = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    assert os.path.realpath(aurora_contracts.__file__).startswith(here + os.sep)
