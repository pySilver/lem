"""`lem scan review`: what the scan's review in Lem's home folder owes the owner's Inbox now.

    lem scan review

Only the session that holds the scan's claim runs it, in any folder, after the reviewers. First
it reads the owner's picks from the scan's review thread through the Inbox bound to Lem's home
folder (`bound.inbox`), so the choice never asks a finding he decided by then. It prints one word
in `result.due`: `pending` with the entry that waits to go again, `review` with the chosen
findings, each with its label `NAME in REPOSITORY`, its repository's name and checkout, and its
texts (written into `review/sent.json` of Lem's home folder as `chosen`, its number in
`result.entry`), `withdraw` or `nothing` (`addons/scan/home_due.py`); in `result.unread` each
checkout of the list that did not read, with why; and in `result.picks` and `result.not_taken`
each pick its read saved and each answer it saved as not taken, with why; in `result.answers`
each saved answer of the current review, whoever saved it. The scan's agent acts on the word with
`lem scan tell`, but on the owner's reply to its review it sends nothing.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.scan import home_due
from lem.cli.scan import bound
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

# What the owner reads of each word but `review`, whose line names its questions.
PENDING = "A message of the scan's review waits to go again as it was written."
WITHDRAW = (
    "No finding of the scan is open, so the open questions of its review are to be "
    "withdrawn."
)
NOTHING = "The scan's review owes the owner nothing now."


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem scan review`."""


def counted(count: int, noun: str, nouns: str | None = None) -> str:
    """`count` and the noun `noun`, or its plural `nouns` (`noun` with an s by default)."""
    plural = f"{noun}s" if nouns is None else nouns
    word = noun if count == 1 else plural
    return f"{count} {word}"


def said(done: home_due.Reviewed) -> str:
    """The line for the owner: what is due, the findings a new review asks, and the
    repositories that did not read."""
    if done.due == "review":
        labels = "; ".join(one.label for one in done.findings)
        asks = counted(len(done.findings), "question")
        line = f"A new review of the scan is due, with {asks}: {labels}."
    elif done.due == "pending":
        line = PENDING
    elif done.due == "withdraw":
        line = WITHDRAW
    else:
        line = NOTHING
    if done.unread:
        unread = counted(len(done.unread), "repository", "repositories")
        line = f"{line} {unread} of the list did not read."
    return line


def run(call: Call) -> Envelope:
    """Read the owner's picks, then say what the scan's review owes the owner's Inbox, a due
    review written as chosen."""
    caller = bound.terminal().here()
    today = clock.now().date()
    done = home_due.reviewed(bound.home(), caller, today, inbox=bound.inbox())
    return bound.enveloped(done, said(done))


COMMAND = click.Command(
    "review",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Read the owner's picks on the scan's review from his Inbox, then say what that "
        "review in Lem's home folder owes him: a message that waits to go again, a new "
        "review of at most 5 open findings of the repositories Lem knows, a withdrawal of "
        "its open questions, or nothing."
    ),
)
