"""The table test `moves` of the merged list: where `lem task move` may take a task (C073), the
literal matrix of the table of statuses, its refusals of a move out of an ended status and into the
landing's own statuses among its cells.

C076, the store's refusal of a write that reopens an ended task, is the case of
`tests/unit/store/test_ended_write.py`.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.records import record
from lem.model.task import table

if TYPE_CHECKING:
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


ROWS = {"C073": row_c073}


@pytest.mark.parametrize("row", ROWS)
def test_moves(row: str) -> None:
    ROWS[row]()
