from dataclasses import dataclass
from . import need

OWNERS = ("aurora", "keycloak", "agentverse")


@dataclass(frozen=True)
class Setting:
    key: str
    default: object
    held_by: str = "aurora"
    lockable: bool = True

    def __post_init__(self):
        need(self.held_by in OWNERS, f"unknown holder {self.held_by}")


def resolve(setting, person=None, desktop=None, policy=None):
    """A locked policy wins, then the person, then the desktop, then the default."""
    value = next((v for v in (policy, person, desktop) if v is not None), setting.default)
    need(policy is None or setting.lockable, f"{setting.key} cannot be locked")
    need(type(value) is type(setting.default), f"{setting.key}: wrong type")
    return value
