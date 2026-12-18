"""`lem scan tell`: after the reviewers, the verdicts into the report, the one message the scan's
review in Lem's home folder owes the owner's Inbox, then the claim kept, waiting or ended.

    lem scan tell [--explainer PATH]

Only the session that holds the claim runs it, in any folder (`addons/scan/telling.py`). It sends
at most one message in the thread `proposals-scan-review` of the Inbox project of Lem's home
folder: an entry that waits as `pending`, as it is; with `--explainer PATH`, the review that
`lem scan review` chose, its page attached; with no `--explainer`, the withdrawal of the review's
open questions when no finding of the scan is open; else nothing. It refuses a due review with no
page, and a page that does not name each chosen finding by its label, `NAME in REPOSITORY`. Its
result says in `waits` whether the claim waits for the owner's reply, after a review, and in
`ended` whether it ended (`telling.kept`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.scan import telling
from lem.cli.scan import bound
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem scan tell`."""

    explainer: str | None = None


def went_of(told: telling.Telling) -> str:
    """The owner's line on the message the tell sent, or that it sent none."""
    if told.again:
        return (
            "A message of the scan's review that waited went again as it was written; run lem "
            "scan review again."
        )
    if told.went == "review":
        labels = "; ".join(told.asked)
        return f"The scan sent the owner its review: {labels}."
    if told.went == "withdraw":
        return "The scan withdrew the open questions of its review."
    return "The scan's review sent the owner nothing."


def said(told: telling.Telling) -> str:
    """The line for the owner: the message sent, the runs that wait for verdicts, and whether
    the claim ended, stays or waits for the owner's reply."""
    held = len(told.held)
    runs = "1 run waits" if held == 1 else f"{held} runs wait"
    claim = "The scan's claim ended." if told.ended else "The scan's claim stays."
    if told.waits:
        claim = "The scan's claim waits for the owner's reply to its review."
    return f"{went_of(told)} {runs} for the reviewer's verdicts. {claim}"


def run(call: Call) -> Envelope:
    """Send the one message the scan's review owes the owner's Inbox, then keep the claim,
    mark it waiting for the owner's reply, or end it."""
    caller = bound.terminal().here()
    told = telling.told_runs(
        bound.home(), caller, bound.inbox, clock.now(), call.explainer
    )
    return bound.enveloped(told, said(told))


COMMAND = click.Command(
    "tell",
    params=[
        click.Option(
            ["--explainer"],
            type=click.Path(dir_okay=False, resolve_path=True, path_type=str),
            default=None,
            help=(
                "the explainer page of the review that lem scan review chose, which names "
                "each chosen finding by its label"
            ),
        )
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Read the reviewer's verdicts on the scan's proposals into its report, send the owner "
        "the one message the scan's review in Lem's home folder owes him (a message that "
        "waits to go again, the withdrawal of its open questions, or, with --explainer, the "
        "new review with its page). After a review, the scan's claim waits for the owner's "
        "reply, so that lem scan review in this session reads it, and the next lem scan begin "
        "takes it in any session. After a withdrawal, or when nothing went and the claim does "
        "not wait, the claim ends; it stays after a tell that sends the agent back to lem scan "
        "review, to its page or to the tell."
    ),
)
