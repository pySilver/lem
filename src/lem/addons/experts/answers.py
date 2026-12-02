"""The answers on record of one question to the experts, each with the model family of its seat
(its agent), for the decision a lead logs with `lem decisions log --by experts --experts FOLDER`:
the experts' record says who answered what, never the lead."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.experts import folders
from lem.addons.experts.records import Record
from lem.model.decisions.words import spaced
from lem.records.decisions import Answered

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.experts.records import Answer


def answered(start: Path, named: str) -> tuple[Answered, ...]:
    """Each answer on record for the question `named`, in the order of its seats."""
    folder = folders.existing(start, named)
    drafted = msgspec.json.decode((folder / "record.json").read_bytes(), type=Record)
    return tuple(
        family_of(seat.agent, drafted.answers[seat.name])
        for seat in drafted.experts
        if seat.name in drafted.answers
    )


def family_of(agent: str, answer: Answer) -> Answered:
    """One answer as the decision keeps it: the family, and the pick with its spaces kept as
    `lem decisions log` keeps `--chose`."""
    pick = spaced(answer.pick) if answer.pick else None
    return Answered(family=agent, pick=pick)
