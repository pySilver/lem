"""`lem scan end`: the run's findings, counted and filed where they come back.

    lem scan end --file FILE

The run is a JSON object (`addons/scan/given.py`, `FORM`), from the file or from standard input.
Only the session that holds the claim ends its run. The code counts the sessions of each finding,
and files one proposal of the kind `scan` for each that comes back, in the repository that owns
its cause; the rest stay in the day's report in Lem's home folder (`addons/scan/ending.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.proposals.given import read_given
from lem.addons.scan import ending
from lem.addons.scan.given import FORM, EndGiven
from lem.cli.scan import bound
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem scan end`."""

    path: str


def said(done: ending.Ended) -> str:
    """The line for the owner: the proposals filed, the findings kept, and the report."""
    count = sum(len(one.names) for one in done.filed)
    return (
        f"The scan filed {count} proposals in {len(done.filed)} repositories and kept "
        f"{len(done.kept)} findings in its report {done.report}."
    )


def run(call: Call) -> Envelope:
    """End the run of this session's scan."""
    done = ending.ended(
        bound.home(),
        bound.terminal().here(),
        lambda: read_given(call.path, EndGiven, FORM),
        clock.now(),
    )
    return bound.enveloped(done, said(done))


COMMAND = click.Command(
    "end",
    params=[
        click.Option(
            ["--file", "path"], required=True, help="the run as JSON, or - for stdin"
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Take the scan's findings, and file one proposal for each that comes back, in the "
        "repository that owns its cause."
    ),
)
