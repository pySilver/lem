"""The verbs of `lem scan`, each with the leaf module that holds its command.

The scan reads no repository of the folder it runs in, and runs in any folder, one outside git
too: its repositories are those of the machine's list. So it puts no repository on that list
(`cli/listing.py`, `UNLISTED`).
"""

from lem.cli.group import LazyGroup

VERBS = (
    ("begin", "lem.cli.scan.begin"),
    ("end", "lem.cli.scan.end"),
    ("review", "lem.cli.scan.review"),
    ("tell", "lem.cli.scan.tell"),
)

COMMAND = LazyGroup(
    "scan",
    "The one scan of the task sessions of every repository Lem knows on this Mac: its "
    "claim, its findings, and its one review in the owner's Inbox.",
    VERBS,
)
