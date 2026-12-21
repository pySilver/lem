"""The verbs of `lem seat`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("run", "lem.cli.seat.run"),
    ("show", "lem.cli.seat.show"),
    ("failed", "lem.cli.seat.failed"),
    ("again", "lem.cli.seat.again"),
    ("prompt", "lem.cli.seat.prompt"),
)

COMMAND = LazyGroup(
    "seat",
    "The seat a task's role takes, the fallback that stands in, the way back, and the hold "
    "while the reviewer's agent waits at a prompt only the owner answers.",
    VERBS,
)
