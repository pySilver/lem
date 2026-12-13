"""`lem proposals review`: what the repository's review owes the owner's Inbox now.

    lem proposals review

It prints one word in `result.due`: `pending` with the entry that waits to go again, `review`
with the chosen findings and their texts (written into `review/sent.json` as `chosen`),
`withdraw`, `count` or `nothing` (`addons/proposals/review_due.py`). The retro's session runs it
at its step 7, also with no proposal and no reviewer, and acts on the word with `lem proposals
tell`.
"""

import click
import msgspec

from lem.addons.proposals import review_due
from lem.cli import place
from lem.kernel import clock
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem proposals review`."""


def run(call: Call) -> review_due.Reviewed:
    """Say what the review owes the owner's Inbox, a due review written as chosen."""
    space = places.workspace(place.folder())
    return review_due.reviewed(space.state, space.checkout, clock.now().date())


COMMAND = click.Command(
    "review",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Say what the repository's review owes the owner's Inbox: a message that waits to go "
        "again, a new review with its chosen findings, a withdrawal of its open questions, the "
        "retro's count, or nothing."
    ),
)
