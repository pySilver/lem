"""The board server's stop route waits for its merges (the plan fresh-lem-after-each-merge, task
4, decision 8): every stop Lem sends passes this route (`lem serve ensure`, `lem serve restart`,
`lem use`, the server's own hand-over), so while a merge thread of the server runs it refuses the
stop with 409 and the merge's task, and once it accepts a stop the server starts no merge. A stop
in the middle of a merge would leave the merge, and the task's record, half done."""

import threading
from http import HTTPStatus
from typing import TYPE_CHECKING

from lem.board import own
from lem.board.duties.memory import Memory

if TYPE_CHECKING:
    import pytest

    from unit.board.service.given import Board

STOP = "/api/server/stop"
# How long a case waits for the merge thread it ended, in seconds: room for a loaded machine.
LIMIT = 30.0


def test_the_stop_route_refuses_while_a_merge_runs_and_after_a_stop_no_merge_starts(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    memory = Memory()
    monkeypatch.setattr(own, "MEMORY", memory, raising=False)
    kept = memory.of(board.checkout)
    merge_ends = threading.Event()
    merge = threading.Thread(target=merge_ends.wait, args=(LIMIT,))
    assert kept.start_merge("gift-note", merge)
    try:
        refused = board.main().post(STOP)
        assert refused.status_code == HTTPStatus.CONFLICT
        assert "gift-note" in refused.text
        assert board.stops == []
    finally:
        merge_ends.set()
        merge.join(LIMIT)
    accepted = board.main().post(STOP)
    assert accepted.status_code == HTTPStatus.OK
    assert board.stops == ["stop"]
    assert not kept.start_merge("invoice-line", threading.Thread(target=lambda: None))
