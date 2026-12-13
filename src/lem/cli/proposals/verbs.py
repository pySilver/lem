"""The verbs of `lem proposals`, each with the leaf module that holds its command."""

from lem.cli.group import LazyGroup

VERBS = (
    ("list", "lem.cli.proposals.list"),
    ("add", "lem.cli.proposals.add"),
    ("verdict", "lem.cli.proposals.verdict"),
    ("drop", "lem.cli.proposals.drop"),
    ("review", "lem.cli.proposals.review"),
    ("tell", "lem.cli.proposals.tell"),
)

COMMAND = LazyGroup(
    "proposals",
    "The night's, the retro's and the scan's proposals, the reviewer's verdicts, "
    "the owner's drop.",
    VERBS,
)
