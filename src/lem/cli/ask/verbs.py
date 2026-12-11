"""The verbs of `lem ask`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("put", "lem.cli.ask.put"),
    ("show", "lem.cli.ask.show"),
    ("page", "lem.cli.ask.page"),
    ("took", "lem.cli.ask.took"),
    ("close", "lem.cli.ask.close"),
)

COMMAND = LazyGroup(
    "ask",
    "A task's questions to the owner, each written once and put in its one place: the "
    "task's session for a line or the criteria of a talk, or else its Inbox thread.",
    VERBS,
)
