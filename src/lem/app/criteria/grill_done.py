"""`lem criteria grill SLUG done`: the end of one agent of the grilling (`stages/interview.md`,
step 5), with its answer file (`--file`), or with why it gave no answer (`--why`): an error of
its agent, an exit that is not 0, no answer file, or an answer this command refused. A failure
gives the fallback seat to start in its place when one can (`grill_seats.failed_with`).

The agent is found before its answer is read. The bound is applied first, on the record it
writes (`model/criteria/grilling.cut`): an answer past the bound writes the cut when it is
missing, and is refused, as is every answer after the cut, so that what the owner's page
showed is what the record holds. A refused answer writes nothing else.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import grill_brief, grill_seats, where
from lem.app.decisions.writing import written
from lem.kernel import clock, errors
from lem.model.criteria import grill_form, grilling
from lem.records.base import Frozen
from lem.records.grilling import Grill, Grilling

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.records.record import Record

LATE = "grill-late"
# What came of an agent: its answer file, or why it gave none.
type Answer = tuple[str | None, str | None]


class Done(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The agent as the record keeps it now, and the agent to start in its place with its
    answer file, or None."""

    grill: Grill
    stand_in: grill_brief.Assigned | None = None


def closing_of(
    here: where.Here, found: Grilling, grill: Grill, answer: Answer
) -> tuple[tuple[Grill, ...], grill_seats.Seated | None]:
    """The agent `grill` of `found` ended with `answer`: its obstacles and view, read only
    now that the agent is found, or its failure and the fallback started in its place when one
    can."""
    path, why = answer
    if why is not None:
        said = " ".join(why.split())
        return grill_seats.failed_with(
            here.workspace.checkout, found, grill, said, clock.now()
        )
    text = grill_brief.answer_of(path or "")
    read = grill_form.found_of(text, found.criteria)
    return (
        replace(grill, ended=clock.now(), obstacles=read.obstacles, view=read.view),
    ), None


def late_of(slug: str) -> errors.Refusal:
    """The refusal of an answer that came after the bound."""
    return errors.Refusal(
        LATE,
        f"the bound of {slug}'s grilling passed before this answer, and the owner's page "
        "goes out without it",
        f"lem criteria grilled {slug} gives what his page shows",
    )


def done_of(
    here: where.Here, closing: tuple[Grill, ...], sub: grill_seats.Seated | None
) -> Done:
    """The agent that ended, and the one to start in its place with its answer file."""
    if sub is None:
        return Done(grill=closing[0])
    seated = grill_brief.assigned(here, (sub,))
    return Done(grill=closing[0], stand_in=seated[0])


def end_of(
    here: where.Here, number: int, answer: Answer, record: Record
) -> tuple[Change, Done | errors.Refusal]:
    """The end of the agent `number`, on the record as it is: refused past the bound, with
    the cut written when it was missing."""
    task = grilling.cut(record.task, clock.now())
    if task is not record.task:
        return partial(replace, task=task), late_of(task.slug)
    found, grill = grilling.grill_of(task, number)
    closing, sub = closing_of(here, found, grill, answer)
    task = grilling.closed(task, number, closing)
    return partial(replace, task=task), done_of(here, closing, sub)


def ended(folder: Path, slug: str, number: int, answer: Answer) -> Done:
    """`lem criteria grill SLUG done --seat N --file ANSWER|--why WHY`; `why` is kept on one
    line."""
    here = where.here_of(folder, slug)
    outcome = written(here.workspace.state, slug, partial(end_of, here, number, answer))
    if isinstance(outcome, errors.Refusal):
        raise outcome
    return outcome
