"""`lem scan tell`: after the reviewers, the verdicts into the report, the owner's one message for
each run whose proposals all have a verdict, and the end of the claim.

    lem scan tell

Only the session that holds the claim runs it (`addons/scan/telling.py`).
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


def said(told: telling.Telling) -> str:
    """The line for the owner: the messages sent, and the runs that wait for verdicts."""
    return (
        f"The scan sent the owner {len(told.sent)} messages; {len(told.held)} runs wait for "
        "the reviewer's verdicts. The scan's claim ended."
    )


def run(call: Call) -> Envelope:
    """Tell the scan's runs that may go, and end the claim."""
    told = telling.told_runs(
        bound.home(), bound.terminal().here(), bound.inbox, clock.now()
    )
    return bound.enveloped(told, said(told))


COMMAND = click.Command(
    "tell",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Read the reviewer's verdicts on the scan's proposals into its report, send the owner "
        "one message for each run they decide, and end the scan's claim."
    ),
)
