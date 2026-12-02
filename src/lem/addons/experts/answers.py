"""A task's question to the experts as their record holds it, for the decision a lead logs with
`lem decisions log SLUG --by experts --experts FOLDER`: the question, its options, and each
answer with the model family of the agent the harness started for it. The folder is one of the
task's own (`tasks/SLUG/experts/`), so the record says what was asked and who answered what,
never the lead."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.experts import folders
from lem.addons.experts.records import Record
from lem.model.decisions import experts
from lem.model.decisions.words import spaced
from lem.records.decisions import Answered

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.experts.records import Answer


def briefed(start: Path, named: str, task: str) -> experts.Briefed:
    """The task's question `named`, with each answer on record in the order of its seats."""
    folder = folders.existing(start, named, task)
    drafted = msgspec.json.decode((folder / "record.json").read_bytes(), type=Record)
    answered = tuple(
        family_of(seat.agent, drafted.answers[seat.name])
        for seat in drafted.experts
        if seat.name in drafted.answers
    )
    return experts.Briefed(
        question=drafted.question, options=drafted.options, answered=answered
    )


def family_of(seat: str, answer: Answer) -> Answered:
    """One answer as the decision keeps it: the family of the agent that answered, unknown
    when the record does not say it was the seat's, and the pick with its spaces kept as
    `lem decisions log` keeps `--chose`."""
    pick = spaced(answer.pick) if answer.pick else None
    return Answered(family=experts.family(seat, answer.agent), pick=pick)
