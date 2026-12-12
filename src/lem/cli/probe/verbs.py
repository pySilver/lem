"""The verbs of `lem probe`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("add", "lem.cli.probe.add"),
    ("remove", "lem.cli.probe.remove"),
)

COMMAND = LazyGroup(
    "probe",
    "A task's second copy of the repository: add, remove.",
    VERBS,
)
