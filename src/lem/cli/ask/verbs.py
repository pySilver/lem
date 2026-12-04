"""The verbs of `lem ask`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("put", "lem.cli.ask.put"),
    ("show", "lem.cli.ask.show"),
)

COMMAND = LazyGroup(
    "ask",
    "A task's questions to the owner, each written once and sent to its Inbox thread.",
    VERBS,
)
