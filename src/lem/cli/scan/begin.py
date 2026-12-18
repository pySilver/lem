"""`lem scan begin`: take the claim of the one scan of this Mac, and print what the run reads.

    lem scan begin

It runs in the agterm session of the scan, in any folder. While another scan's session runs, it
is refused with `running`, since when and in which session, and writes nothing; a scan whose
session ended, or that waits for the owner's reply to its review, is taken over, and its filings
that did not go are made first. Then it prints, for
each checkout of the machine's list, its `since` and `until` and the transcripts of its task
sessions changed since then, each checkout it cannot read, the held findings, and the causes the
scan filed or the reviewer refuted (`addons/scan/beginning.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.scan import beginning, claims
from lem.cli.scan import bound
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope
    from lem.records.scan_claim import Claim


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem scan begin`."""


def said(claim: Claim) -> str:
    """The line for the owner: what the run reads, and the scan it took over."""
    count = len(claim.checkouts)
    line = f"The scan of {clock.minute(claim.at)} reads {count} repositories"
    if claim.gone:
        line = f"{line}; {len(claim.gone)} on the list cannot be read"
    took = claim.took_over
    if took is None:
        return f"{line}."
    at = clock.minute(took.at)
    if took.waits is not None:
        return (
            f"{line}. It took over the scan of {at} of the session {took.session}, which "
            "waited for the owner's reply to its review."
        )
    if claims.mine(took.session, claim.session):
        return f"{line}. It took over the scan of {at} that the owner stopped in this session."
    return f"{line}. It took over the scan of {at} of the session {took.session}, which had ended."


def run(call: Call) -> Envelope:
    """Take the claim, and say what the run reads."""
    claim = beginning.begun(bound.home(), bound.terminal(), clock.now())
    return bound.enveloped(claim, said(claim))


COMMAND = click.Command(
    "begin",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Take the claim of the one scan of this Mac, and print the task sessions of each "
        "repository Lem knows that the run reads."
    ),
)
