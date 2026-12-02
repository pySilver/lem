"""`lem criteria grill SLUG done`: the end of one agent of the grilling (`stages/interview.md`,
step 5), with its answer file (`--file`), or with why it gave no answer (`--why`): an error of
its agent, an exit that is not 0, no answer file, an answer this command refused, or the close
at the bound. A failure opens no other agent; with `--stand-in`, for an error the agent
reported while time was left, it gives the fallback seat to start in its place, or refuses
(`grill_seats.standing_for`).

The agent is found before its answer is read. No clock judges an answer: one that came in time
and is recorded late is taken; an agent that is closed, ended or failed, takes no second answer,
so that what the owner's page showed is what the record holds. A refused answer writes nothing.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import grill_brief, grill_seats, where
from lem.app.decisions.writing import written
from lem.kernel import clock
from lem.model.criteria import grill_form, grilling
from lem.records.base import Frozen
from lem.records.grilling import Grill, Grilling

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.records.record import Record

# What came of an agent: its answer file, or why it gave none, and whether the session asks
# for the fallback in its place.
type Answer = tuple[str | None, str | None, bool]


class Done(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The agent as the record keeps it now, and the agent to start in its place with its
    answer file, or None."""

    grill: Grill
    stand_in: grill_brief.Assigned | None = None


def closing_of(
    here: where.Here, found: Grilling, grill: Grill, answer: Answer
) -> tuple[tuple[Grill, ...], grill_seats.Seated | None]:
    """The agent `grill` of `found` ended with `answer`: its obstacles and view, read only
    now that the agent is found, or its failure, with the fallback in its place only when the
    session asks for it."""
    path, why, wanted = answer
    if why is None:
        return (read_of(found, grill, path or ""),), None
    said = " ".join(why.split())
    gone = replace(grill, ended=clock.now(), failed=said)
    if not wanted:
        return (gone,), None
    return grill_seats.standing_for(here.workspace.checkout, found, gone)


def read_of(found: Grilling, grill: Grill, path: str) -> Grill:
    """The agent `grill` ended with the answer file `path`, read into its obstacles and
    view."""
    read = grill_form.found_of(grill_brief.answer_of(path), found.criteria)
    return replace(grill, ended=clock.now(), obstacles=read.obstacles, view=read.view)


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
) -> tuple[Change, Done]:
    """The end of the open agent `number`, on the record as it is."""
    found, grill = grilling.grill_of(record.task, number)
    closing, sub = closing_of(here, found, grill, answer)
    task = grilling.closed(record.task, number, closing)
    return partial(replace, task=task), done_of(here, closing, sub)


def ended(folder: Path, slug: str, number: int, answer: Answer) -> Done:
    """`lem criteria grill SLUG done --seat N --file ANSWER|--why WHY`; `why` is kept on one
    line."""
    here = where.acting_of(folder, slug)
    return written(here.workspace.state, slug, partial(end_of, here, number, answer))
