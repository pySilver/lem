"""The record of the wait for the plan limit as the rule of its tries changes it
(`model/owner/limit_tries.py`): the next try, a try, a pane that leaves, and the line a try
sends. The first try comes EVERY after the oldest 429 of the wait, and each next one EVERY after
the newest try.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Protocol

from msgspec.structs import replace

from lem.store.plan_limit import Wait, Waiting

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.base import Moment

# The time between two tries, and from the oldest 429 to the first: the owner's criterion 3
# (2026-12-11).
EVERY_MINUTES = 15
EVERY = timedelta(minutes=EVERY_MINUTES)
# The line a try sends as mail, in the form of Lem's other wake lines.
LINE = "lem: {task} limit"
type Key = tuple[str, str, str]


class Paned(Protocol):
    """A pane of a task's session in a workspace."""

    @property
    def checkout(self) -> str: ...
    @property
    def task(self) -> str: ...
    @property
    def session(self) -> str: ...


def key_of(pane: Paned) -> Key:
    """A pane by its checkout, its task, and its session in capitals."""
    return pane.checkout, pane.task, pane.session.upper()


def next_of(panes: tuple[Waiting, ...], tried: Moment | None) -> Moment | None:
    """The next try: EVERY after the newest try, else after the oldest 429; None with no
    pane."""
    first = min((pane.limit for pane in panes), default=None)
    start = tried or first
    return start + EVERY if panes and start is not None else None


def waited(panes: tuple[Waiting, ...], tried: Moment | None, now: Moment) -> Wait:
    """The record of the waiting panes `panes`, written at `now`; no wait with no pane."""
    if not panes:
        return Wait(at=now)
    return Wait(at=now, panes=panes, tried=tried, next=next_of(panes, tried))


def tried(wait: Wait, pane: Waiting, now: Moment) -> Wait:
    """The record with the try of `pane` at `now`: its own newest try and the wait's."""
    marked = tuple(
        replace(one, tried=now) if key_of(one) == key_of(pane) else one
        for one in wait.panes
    )
    return waited(marked, now, now)


def left(wait: Wait, pane: Waiting, now: Moment) -> Wait:
    """The record without `pane`, whose line ended its wait."""
    gone = key_of(pane)
    kept = tuple(one for one in wait.panes if key_of(one) != gone)
    return waited(kept, wait.tried, now)


def line_of(pane: Waiting) -> str:
    """The wake line of the pane's task."""
    return LINE.format(task=pane.task)


def oldest(panes: Iterable[Waiting]) -> Waiting | None:
    """The pane whose own newest try, or else its 429, is oldest."""
    return min(panes, key=age, default=None)


def age(pane: Waiting) -> tuple[Moment, Key]:
    """A pane's place in the order of the tries: its newest try, else its 429."""
    return pane.tried or pane.limit, key_of(pane)
