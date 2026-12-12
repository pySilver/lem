"""`lem land answer`: the owner's answer to the stop after review rounds that keep leaving a
must-fix, which the stop's hold names.

    lem land answer SLUG --round N repair|merge|drop [--typed SENTENCE | --reply ID]

Task 4 of `docs/plans/2026-12-07-review-rounds-stop-after-three.md` builds it
(`app/landing/stop_answer.py`). Each answer takes the proof of the owner's word given after the
stop, `--typed` or `--reply` (`cli/owner_word.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.inbox import asked_for
from lem.app.landing import stop_answer
from lem.cli import owner_word, place
from lem.cli.words import choice
from lem.records.landing.record import StopWord
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land answer`."""

    slug: str
    round: int
    answer: StopWord
    typed: str | None = None
    reply: str | None = None


def run(call: Call) -> Envelope:
    """Take the owner's answer to the stop of the round he named, with the check of the
    proof of his word the call carries; with `--reply`, against Lem's question of that
    stop."""
    folder = place.folder()
    put = None
    if call.reply is not None:
        state = places.workspace(folder).state
        put = asked_for.stop_put(state, call.slug, call.round)
    hear = owner_word.hear(folder, (call.typed, call.reply), put)
    said = (call.round, call.answer)
    return stop_answer.run(folder, call.slug, said, hear=hear)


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
        owner_word.typed_option(),
        owner_word.reply_option(),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The owner's answer to the stop after three review rounds in a row with a must-fix: "
        "repair once more, merge with the findings filed, or drop."
    ),
)
