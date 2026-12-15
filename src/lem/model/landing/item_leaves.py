"""Whether the cleanup of a task removes the backlog item it started from, when git does not
track that item in the main checkout
(`docs/plans/2026-12-15-untracked-item-leaves-with-its-task.md`, task 2, criteria 1 to 4).

Only a landed task removes its item, and only when the open kept a copy of its bytes
(`app/tasks/item_at_open.py`), its path still resolves to itself inside the checkout, the file is
there, git does not track it now, no other task that has not ended started from it (by any
spelling of its path), and its bytes are the copy's. A dropped or answered task did not build the
item's work, so it keeps it. Every doubt keeps the file: git cannot give back a file it does not
track.

`decide` gives `Goes`, or `Stays` with the reason worth a line in the task's journal; a task with
no copy, one that did not land, and an item that is gone already get no line.
"""

from posixpath import normpath

from lem.records.base import Frozen

LANDED = "landed"
LINK = "its path leads through a symbolic link, or out of the backlog folder"
TRACKED = "git tracks it in the main checkout"
HELD = "another task that has not ended started from it"
CHANGED = "it changed since the task opened"


class Facts(Frozen, frozen=True, kw_only=True):
    """What the cleanup reads before it acts: the task's `status`; the item's `path` as the
    record names it; the bytes of `item-at-open.md` (`at_open`) and those at the item's path
    (`on_disk`), None when there are none; whether the path is one of the backlog folder that
    resolves to itself and is no link (`itself`); whether git tracks it (`tracked`); and the
    item of each other task that has not ended (`holders`)."""

    status: str
    path: str
    at_open: bytes | None
    on_disk: bytes | None
    itself: bool
    tracked: bool
    holders: tuple[str, ...]


class Goes(Frozen, frozen=True, kw_only=True):
    """The item at `path` goes: its bytes are compared with `body`, the copy's, once more after
    its move aside."""

    path: str
    body: bytes


class Stays(Frozen, frozen=True, kw_only=True):
    """The item at `path` stays, with `why` for the task's journal; None when there is nothing
    worth telling."""

    path: str
    why: str | None = None


def decide(facts: Facts) -> Goes | Stays:
    """Whether the item of a task at its cleanup goes, as the module says."""
    body = facts.at_open
    if body is None or not due(facts):
        return Stays(path=facts.path)
    why = kept_for(facts)
    return (
        Goes(path=facts.path, body=body)
        if why is None
        else Stays(path=facts.path, why=why)
    )


def due(facts: Facts) -> bool:
    """Whether the item is one the cleanup decides on: a landed task's, with a copy, at a path
    that still holds a file, or that is not `itself` (such an item stays, with `LINK`)."""
    if facts.status != LANDED or facts.at_open is None:
        return False
    return not facts.itself or facts.on_disk is not None


def kept_for(facts: Facts) -> str | None:
    """The first reason the item of a due task stays; None when it goes."""
    reasons = (
        (not facts.itself, LINK),
        (facts.tracked, TRACKED),
        (held(facts.path, facts.holders), HELD),
        (facts.on_disk != facts.at_open, CHANGED),
    )
    return next((why for found, why in reasons if found), None)


def held(path: str, holders: tuple[str, ...]) -> bool:
    """Whether one of `holders` names `path`, `./docs/backlog/a.md` as `docs/backlog/a.md`."""
    normal = normpath(path)
    return any(normpath(other) == normal for other in holders)


def said(path: str, why: str | None) -> str:
    """The journal's line on the item at `path`: removed when there is no `why`, else it stays
    for it."""
    if why is None:
        return f"the backlog item {path} is removed"
    return f"the backlog item {path} stays: {why}"
