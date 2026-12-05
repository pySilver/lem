"""The verbs of `lem owner`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("busy", "lem.cli.owner.busy"),
    ("back", "lem.cli.owner.back"),
)

COMMAND = LazyGroup(
    "owner",
    "The owner's word on every task of this machine: busy, and back.",
    VERBS,
)
