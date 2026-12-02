"""`lem criteria skip`: the skip of the personas' read of the criteria, or the skip taken back.

    lem criteria skip SLUG yes|no

`yes` skips the read, `no` takes the skip back, and the read runs (`stages/interview.md`,
step 5).
"""

from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.app.criteria import skipping
from lem.cli import place
from lem.cli.words import choice

if TYPE_CHECKING:
    from lem.records.criteria import Criteria

type Answer = Literal["yes", "no"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria skip`."""

    slug: str
    answer: Answer


def run(call: Call) -> Criteria:
    """Write the skip of the personas' read, or take it back."""
    return skipping.skipped(place.folder(), call.slug, call.answer)


COMMAND = click.Command(
    "skip",
    params=[
        click.Argument(["slug"]),
        click.Argument(["answer"], type=choice(Answer)),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The skip of the personas' read of the criteria: yes, or no to take it back.",
)
