"""`lem land answer`: the owner's answer to the stop after review rounds that keep leaving a
must-fix, which the stop's hold names.

    lem land answer SLUG --round N repair|merge|drop

Task 4 of `docs/plans/2026-12-07-review-rounds-stop-after-three.md` builds it
(`app/landing/stop_answer.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import stop_answer
from lem.cli import place
from lem.cli.words import choice
from lem.records.landing.record import StopWord

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land answer`."""

    slug: str
    round: int
    answer: StopWord


def run(call: Call) -> Envelope:
    """Take the owner's answer to the stop of the round he named."""
    return stop_answer.run(place.folder(), call.slug, call.round, call.answer)


COMMAND = click.Command(
    "answer",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--round"],
            type=click.IntRange(min=1),
            required=True,
            help="the review round the stop names, which the owner answers",
        ),
        click.Argument(["answer"], type=choice(StopWord)),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The owner's answer to the stop after three review rounds in a row with a must-fix: "
        "repair once more, merge with the findings filed, or drop."
    ),
)
