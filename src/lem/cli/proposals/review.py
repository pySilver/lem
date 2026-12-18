"""`lem proposals review`: what the repository's review owes the owner's Inbox now.

    lem proposals review

First it reads the owner's picks from the review thread through the Inbox of the command's
checkout, as `lem proposals list` binds it, so the choice never asks a finding he decided by then;
with an Inbox that does not run it reads nothing. It prints one word in `result.due`: `pending`
with the entry that waits to go again, `review` with the chosen findings and their texts (written
into `review/sent.json` as `chosen`), `withdraw`, `count` or `nothing`
(`addons/proposals/review_due.py`), and in `result.picks` and `result.not_taken` each pick its read
saved and each answer it saved as not taken, with why; in `result.answers` each saved answer of
the current review, whoever saved it (`addons/proposals/review_answers.py`). The retro's session
runs it at its step 7, also with no proposal and no reviewer, and acts on the word with `lem
proposals tell`; on the owner's reply to its review it runs it again and sends nothing.
"""

import os

import click
import msgspec

from lem.addons.proposals import review_due
from lem.app.asks import inbox
from lem.cli import place
from lem.kernel import clock
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem proposals review`."""


def run(call: Call) -> review_due.Reviewed:
    """Read the owner's picks, then say what the review owes the owner's Inbox, a due review
    written as chosen."""
    folder = place.folder()
    space = places.workspace(folder)
    bound = inbox.bound(folder, os.environ)
    return review_due.reviewed(
        space.state, space.checkout, clock.now().date(), inbox=bound
    )


COMMAND = click.Command(
    "review",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Read the owner's picks from his Inbox, then say what the repository's review owes "
        "it: a message that waits to go again, a new review with its chosen findings, a "
        "withdrawal of its open questions, the retro's count, or nothing."
    ),
)
