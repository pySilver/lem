"""The table test `moves` of the merged list: where `lem task move` may take a task (C073), that
an ended task stays ended (C074) with each copy of the ended set equal to the table's (X021), and
that only `lem land` moves a task into the landing's own statuses (C075).

C076, the store's refusal of a write that reopens an ended task, is the case of
`tests/unit/store/test_ended_write.py`.
"""

import ast
import importlib
import typing
from pathlib import Path

import pytest

import lem
from fakes.records import record
from lem.model.task import table
from lem.records.task import Status

# The columns of the matrix, and the order of `Status`.
STATUSES: tuple[Status, ...] = (
    "queued",
    "shaping",
    "building",
    "planned",
    "ready",
    "landing",
    "open",
    "landed",
    "answered",
    "dropped",
)
# What `lem task move` does with a task in the row's status and no hold, to the column's status,
# with no --start-over: `+` moves it (or, to the status it is in, writes the line alone), `m` is
# the refusal `move`, `e` the refusal `ended`.
MATRIX = """
            queued shaping building planned ready landing open landed answered dropped
queued        +      +       +        m       m     m      m     m       m       +
shaping       +      +       +        m       m     m      m     m       +       +
building      +      +       +        +       +     m      m     m       +       +
planned       m      m       +        +       m     m      m     m       m       +
ready         m      +       +        m       +     m      m     m       m       +
landing       m      +       m        +       m     m      m     m       m       +
open          m      m       m        m       m     m      m     m       m       +
landed        e      e       e        e       e     e      e     e       e       e
answered      e      e       e        e       e     e      e     e       e       e
dropped       e      e       e        e       e     e      e     e       e       e
"""
CODES = {"+": None, "m": "move", "e": "ended"}
WHY = "the landing's refusal named a start over"
# Each copy of the ended set, by its module: a copy that changes alone fails, and a new copy
# fails the sweep until it joins this list.
COPIES = (
    "lem.app.sessions.first_line",
    "lem.app.sessions.phase",
    "lem.app.sessions.seats",
    "lem.board.views.artifacts.before",
    "lem.board.views.checks.tab",
    "lem.board.views.criteria.breakers",
    "lem.board.views.criteria.tab",
    "lem.board.views.criteria.tested",
    "lem.board.views.criteria.unread",
    "lem.board.views.rule",
    "lem.hooks.here",
    "lem.model.decisions.book",
    "lem.model.landing.invariants",
    "lem.model.owner.need",
    "lem.model.owner.waiting",
    "lem.model.task.claim",
    "lem.model.task.holds",
    "lem.model.task.queue",
    "lem.model.task.table",
    "lem.store.old_stop",
    "lem.store.retention.rules",
    "lem.store.tasks",
)
NAME = "ENDED"


def code(now: Status, status: Status, start_over: str | None = None) -> str | None:
    """The code of the refusal of a move of a task in `now`, with no hold, to `status`; None
    when the table takes the move."""
    refused = table.refusal(record(status=now).task, status, start_over)
    return None if refused is None else refused.code


def row_c073() -> None:
    """The move table equals the literal matrix, pair by pair, and the matrix names each
    status once in its rows and once in its columns."""
    header, *lines = (line.split() for line in MATRIX.strip().splitlines())
    expected = {
        (line[0], status): CODES[cell]
        for line in lines
        for status, cell in zip(header, line[1:], strict=True)
    }
    assert header == [line[0] for line in lines] == list(STATUSES)
    found = {
        (now, status): code(now, status) for now in STATUSES for status in STATUSES
    }
    assert found == expected


def row_c074() -> None:
    """Every move out of an ended status is refused as `ended`, with and without a start over."""
    found = {
        (now, status, start_over): code(now, status, start_over)
        for now in STATUSES
        if now in table.ENDED
        for status in STATUSES
        for start_over in (None, WHY)
    }
    assert set(found.values()) == {"ended"}
    assert len(found) == 60


def assigned(path: Path) -> bool:
    """Whether the module at `path` binds the name `ENDED` at its top level."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        else:
            continue
        if any(isinstance(one, ast.Name) and one.id == NAME for one in targets):
            return True
    return False


def statuses(value: object) -> bool:
    """Whether `value` is a set or a tuple of strings, as a copy of the ended set is."""
    if not isinstance(value, (set, frozenset, tuple)):
        return False
    return all(isinstance(one, str) for one in value)


def swept() -> set[str]:
    """Each module of `src/lem` whose top-level `ENDED` is a set or a tuple of strings."""
    root = Path(lem.__file__).parent
    found = set()
    for path in sorted(root.rglob("*.py")):
        if not assigned(path):
            continue
        parts = path.relative_to(root.parent).with_suffix("").parts
        module = importlib.import_module(".".join(parts))
        if statuses(getattr(module, NAME)):
            found.add(module.__name__)
    return found


def row_x021() -> None:
    """Each named copy of the ended set equals the table's as a set; the sweep finds no copy
    the list lacks; and the table's rows and the ended set cover `Status`, each status once."""
    copies = {
        module: set(getattr(importlib.import_module(module), NAME)) for module in COPIES
    }
    assert copies == {module: set(table.ENDED) for module in COPIES}
    assert swept() == set(COPIES)
    covered = [*table.MOVES, *table.ENDED]
    assert sorted(covered) == sorted(typing.get_args(Status.__value__))
    assert set(STATUSES) == set(covered)


def row_c075() -> None:
    """A move into `landing`, `open` or `landed` is refused for every task that has not ended,
    with or without a start over; a start over gives a task with its landing back to `ready`,
    and no other task."""
    into = {
        (now, status, start_over): code(now, status, start_over)
        for now in STATUSES
        if now not in table.ENDED
        for status in ("landing", "open", "landed")
        for start_over in (None, WHY)
    }
    assert set(into.values()) == {"move"}
    assert len(into) == 42
    back = {now: code(now, "ready", WHY) for now in STATUSES if now not in table.ENDED}
    assert back == {
        "queued": "start-over",
        "shaping": "start-over",
        "building": "start-over",
        "planned": "start-over",
        "ready": "start-over",
        "landing": None,
        "open": None,
    }


ROWS = {"C073": row_c073, "C074": row_c074, "X021": row_x021, "C075": row_c075}


@pytest.mark.parametrize("row", ROWS)
def test_moves(row: str) -> None:
    ROWS[row]()
