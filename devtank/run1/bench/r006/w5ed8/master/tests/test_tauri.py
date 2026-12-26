import os
import pytest
from aurora_contracts import ContractError
from aurora_contracts.adapters.tauri import may_load


def test_only_the_company_server():
    assert may_load("https://acme.local/app", "acme.local")
    for url in ("http://acme.local/", "https://acme.local.evil.test/", "https://acme.local@evil.test/"):
        with pytest.raises(ContractError):
            may_load(url, "acme.local")
