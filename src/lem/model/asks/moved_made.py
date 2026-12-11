"""The moved ask made of the open questions of a talk's session, before its file is stored
(`moved.py`, `moved_text.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
task 2): its questions read from its text, the key of the question each carries
(`moved_from`), its kind, the files it attaches, and the criteria's wait it is bound to when it
carries the criteria's question.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import made, moved, moved_text

if TYPE_CHECKING:
    from lem.records.asks import Ask, CriteriaWait, Kind
    from lem.records.base import Moment
    from lem.records.task import Task


def numbers_of(task: Task, ask: Ask) -> frozenset[int]:
    """The numbers of the open questions of `ask` that a move of the task's session carries."""
    mine = (one for one in moved.carried(task) if one.ask == ask.id)
    numbers = (one.number for one in mine)
    return frozenset(number for number in numbers if number is not None)


def carried_asks(task: Task) -> tuple[Ask, ...]:
    """The asks of the session whose open questions a move carries, in their order."""
    ids = {one.ask for one in moved.carried(task)}
    return tuple(ask for ask in task.asks if ask.id in ids)


def kind_of(task: Task) -> Kind:
    """A line for one question of a line or of a hold, a page otherwise."""
    carried = moved.carried(task)
    kinds = {ask.kind for ask in carried_asks(task)}
    return "line" if len(carried) == 1 and kinds <= {"line"} else "page"


def wait_of(asks: tuple[Ask, ...]) -> CriteriaWait | None:
    """The criteria's wait of the criteria's ask the moved ask carries, or None."""
    waits = [ask.criteria for ask in asks if ask.criteria is not None]
    return waits[-1] if waits else None


def path_of(number: int, now: Moment) -> str:
    """The path in the task's folder of the file of its ask number `number`, written `now`, as
    `made.made` names it."""
    return f"ask/{made.ask_id(number, now)}/question.md"


def made_of(task: Task, text: str, now: Moment, attached: tuple[str, ...]) -> Ask:
    """The moved ask of the open questions of the session of `task`, of the checked `text`,
    written now, before its file is stored."""
    carried = moved.carried(task)
    number = len(task.asks) + 1
    parsed = moved_text.checked(text, path_of(number, now), len(carried))
    asks = carried_asks(task)
    return replace(
        made.made(task.slug, number, parsed, kind_of(task), now),
        moved_from=tuple(one.key for one in carried),
        attachments=attached,
        criteria=wait_of(asks),
    )
