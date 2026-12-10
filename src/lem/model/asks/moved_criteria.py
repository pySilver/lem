"""The questions of a moved ask that the criteria's wait answers (`moved.py`;
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2, case e of question 1 of the
plan talk).

A moved ask that carries the question of a criteria's ask is bound to the criteria's wait, as that
ask is, so that the wait's answer, from any place, settles it; but it may carry questions of the
interview beside it. Only its question that carries the criteria's goes by the criteria's rule,
read with the kind of the criteria's ask it carries; the others wait for answers of their own.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import moved

if TYPE_CHECKING:
    from lem.records.asks import Ask, Kind
    from lem.records.task import Task


def criteria_numbers(task: Task, ask: Ask) -> frozenset[int]:
    """The numbers of the questions of `ask` that the criteria's wait answers: each of a
    criteria's ask; of a moved ask, each that carries the question of a criteria's ask."""
    if not ask.moved_from:
        return frozenset(one.number for one in ask.questions)
    bound = frozenset(map(bound_id, task.asks)) - {None}
    carried = (number for number, owner in moved.owners(ask) if owner in bound)
    return frozenset(carried)


def bound_id(ask: Ask) -> str | None:
    """The id of `ask` when it is a criteria's ask that no move made, else None."""
    if ask.criteria is None or ask.moved_from:
        return None
    return ask.id


def apart(task: Task, ask: Ask) -> frozenset[int]:
    """The numbers of the questions of `ask` that the criteria's wait does not answer: those of
    a moved ask that carry another question; none of a criteria's ask."""
    every = frozenset(one.number for one in ask.questions)
    return every - criteria_numbers(task, ask)


def carried_kind(task: Task, ask: Ask, numbers: frozenset[int]) -> Kind:
    """The kind of the criteria's ask that the questions `numbers` of the moved ask `ask`
    carry; the moved ask's own kind when it carries none."""
    ids = {owner for number, owner in moved.owners(ask) if number in numbers}
    kinds = (one.kind for one in task.asks if one.id in ids)
    return next(kinds, ask.kind)


def criteria_view(task: Task, ask: Ask) -> Ask:
    """`ask` as the criteria's rule reads it: of a moved ask, its question that carries the
    criteria's, with the kind of the criteria's ask it carries; any other ask as it is."""
    if not ask.moved_from:
        return ask
    numbers = criteria_numbers(task, ask)
    shown = tuple(one for one in ask.questions if one.number in numbers)
    return replace(ask, questions=shown, kind=carried_kind(task, ask, numbers))
