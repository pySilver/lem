"""`lem land file`: file the review's findings into the backlog.

    lem land file SLUG [--again] [--same RN.M=PATH]... [--new RN.M]...
        [--fixed RN.M=COMMIT]... [--seen RN.M --why REASON]...

The step `land-review` builds it (`app/landing/filing_step.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import filing_step
from lem.cli import place
from lem.model.landing.filing_flags import Flags

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land file`."""

    slug: str
    again: bool = False
    same: tuple[str, ...] = ()
    new: tuple[str, ...] = ()
    fixed: tuple[str, ...] = ()
    seen: tuple[str, ...] = ()
    why: tuple[str, ...] = ()


def run(call: Call) -> Envelope:
    """Give each defect outside the change, and each should over the bar, its place; or
    record a finding whose item left the tip as fixed in this change or set aside."""
    flags = Flags(
        again=call.again,
        same=call.same,
        new=call.new,
        fixed=call.fixed,
        seen=call.seen,
        why=call.why,
    )
    return filing_step.run(place.folder(), call.slug, flags)


COMMAND = click.Command(
    "file",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--again"],
            is_flag=True,
            help="place once more each finding whose filed item is gone from the tip: its item "
            "is written again, but one under the bar only when another finding calls the same "
            "defect over the bar, or when Jev reads it over the bar and its run cites a record of "
            "real use",
        ),
        click.Option(
            ["--same"],
            multiple=True,
            help="the defect is the one the backlog item PATH holds",
        ),
        click.Option(
            ["--new"], multiple=True, help="the defect is a defect of its own"
        ),
        click.Option(
            ["--fixed"],
            multiple=True,
            help="the commit COMMIT of this branch fixed the defect of the finding RN.M, "
            "whose item the branch removed: RN.M=COMMIT",
        ),
        click.Option(
            ["--seen"],
            multiple=True,
            help="the owner set aside the finding RN.M, whose item the branch removed, as "
            "under the bar; give his reason with --why",
        ),
        click.Option(
            ["--why"],
            multiple=True,
            help="the owner's reason for the --seen before it, one for each --seen",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="File the review's findings into the backlog, or record a finding whose item the "
    "branch removed as fixed in this change or set aside by the owner.",
)
