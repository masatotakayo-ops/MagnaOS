"""AURORA contracts. Standard library only."""


class ContractError(Exception):
    """A call or a record that breaks a contract."""


def need(ok, why):
    if not ok:
        raise ContractError(why)
