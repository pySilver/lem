"""The board server's run of the front of the merge line, as its front duty takes it at each look
of the merge duty (`board/duties/front.py`, called from `merge.tick`;
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3).

- The duty starts one run (`lem land run SLUG --front`) for the task at the front whose base moved,
  wakes no session for it, and starts no second one while its run lives (criterion 1), nor after
  a restart of the server while a run holds the task's run lock, which refuses a second run
  (criterion 10).
- A stop line of the run wakes the task's session once, also across a restart, and starts no run
  (criteria 3, 4, 5, 6 and 7).
- A run that ended with no stop line, while the task's due step is no longer the server's, gives
  the round back with one stop line and one wake; while the run lock is held, nothing is written.

Each case runs `merge.tick` on the workspace of the merge duty's cases (`test_merge_wakes.Shop`):
origin's base is the fake git's fetched `main`, each wake is an act of the task's session on
record, a restart of the server is a new `Kept`, and the process of a run is a stand-in that the
case keeps alive or ends.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.board.duties import front
from lem.kernel.errors import Refusal
from lem.model.landing import begin, front_stop
from lem.store import front_lock, tasks
from unit.board.duties.test_merge_wakes import Shop
from unit.board.duties.world import PULL
from unit.landing.front_line import (
    EXPORT,
    at,
    authorized,
    checked,
    in_round,
    rebased,
    stopped,
    waiting,
)
from unit.landing.worlds import TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.duties.context import Duty
    from lem.records.record import Record


@dataclass
class Process:
    """A stand-in for the process of `lem land run SLUG --front`, which lives on."""

    returncode: int | None = None

    def poll(self) -> int | None:
        """None while the process lives."""
        return self.returncode


class Runs:
    """Each run of the front the duty starts, by the task's slug, in place of a real process."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.started: list[str] = []
        monkeypatch.setattr(front, "launched", self.launched)

    def launched(self, duty: Duty, slug: str) -> Process:
        """The stand-in process of the run of `slug`, which lives on."""
        del duty
        self.started.append(slug)
        return Process()


def stored(shop: Shop, record: Record) -> None:
    """The task's record on record in the workspace, with the pull request it has."""
    landing = record.landing
    assert landing is not None
    tasks.create(
        shop.here.where.state, replace(record, landing=replace(landing, pull=PULL))
    )


def approved_on_a1() -> Record:
    """`export-notes` open on its tip, its checks passed on another base than origin's now, and
    the owner's approval of its tip standing with the digest of its criteria: its next round on
    the moved base is the server's."""
    return authorized(waiting(EXPORT, at(10)))


def in_the_servers_round(*, carried: bool) -> Record:
    """`export-notes` in the round that the server's start opened at 10:30, rebased at 10:31 and,
    with no carried review, checked at 10:40, so that its due step is the session's read; with
    the review carried, not checked yet, so that its due step is the server's checks."""
    record = rebased(
        in_round(approved_on_a1(), at(10, 30), begin.FRONT), at(10, 31), carried=carried
    )
    return record if carried else checked(record, at(10, 40))


def test_the_duty_starts_one_run_of_the_front_and_wakes_no_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 1: the base moved from `a1` to `b2` under the approved task at the front. One
    look starts one run of the server and wakes no session; the next look, while that run
    lives, starts none and wakes none."""
    shop = Shop(tmp_path)
    shop.base("b2")
    runs = Runs(monkeypatch)
    stored(shop, approved_on_a1())
    assert shop.look() == []
    assert runs.started == [EXPORT]
    assert shop.look() == []
    assert runs.started == [EXPORT]


def test_a_server_started_again_starts_no_second_run_while_the_first_holds_its_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 10: the server starts again while a run of the front that an earlier server
    started holds the task's run lock (here, this process). Its looks start no second run and
    wake nobody, and a second run that starts anyway is refused before it takes any step."""
    shop = Shop(tmp_path)
    shop.base("b2")
    runs = Runs(monkeypatch)
    stored(shop, approved_on_a1())
    state = shop.here.where.state
    with front_lock.held(state, EXPORT, shop.now):
        assert shop.look() == []
        shop.restart()
        assert shop.look() == []
        with pytest.raises(Refusal) as second, front_lock.held(state, EXPORT, shop.now):
            pass
    assert runs.started == []
    assert second.value.code == front_lock.CODE


# Each stop line of the run and the reason of the wake its session gets: a conflict as the
# conflict duty sends it, whose count of wakes since the proposal then finds it, any other with
# the reason `refused`.
STOPS = {
    "a conflict": (front_stop.CONFLICT, "conflict"),
    "a changed tree": (front_stop.TREE, "refused"),
    "a red run": (front_stop.RED, "refused"),
    "a step the server does not take": (front_stop.STEP, "refused"),
    "a step refused": (front_stop.REFUSED, "refused"),
    "a proposal that does not keep the authority": (front_stop.JUDGED, "refused"),
}


@pytest.mark.parametrize("row", STOPS)
def test_a_stop_of_the_run_wakes_the_session_once_and_starts_no_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """Criteria 3 to 7: the server's run stopped in its round at 10:45 for the proposed tip. One
    wake for that stop, none at the next look nor after a restart, and no run starts."""
    line, why = STOPS[row]
    shop = Shop(tmp_path)
    shop.base("b2")
    runs = Runs(monkeypatch)
    stored(shop, stopped(in_the_servers_round(carried=False), line, TIP, at(10, 45)))
    once = [(why, TIP)]
    assert aims(shop.look()) == once
    assert aims(shop.look()) == once
    shop.restart()
    assert aims(shop.look()) == once
    assert runs.started == []


def test_a_refused_start_of_the_open_task_wakes_its_session_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 7, a step that refuses: the server's `start` of `export-notes`, open at the
    front on the moved base `b2`, was refused at 10:45 (a file nobody committed in its
    worktree), and its stop line gives the start to the session. The front duty and the merge
    duty both owe that session its wake in one look; it gets one, for the proposed tip and
    `b2`, and no second one at the next look nor after a restart."""
    shop = Shop(tmp_path)
    shop.base("b2")
    runs = Runs(monkeypatch)
    stored(shop, stopped(approved_on_a1(), front_stop.REFUSED, TIP, at(10, 45)))
    once = [(front.WHY, TIP, shop.sha("b2"))]
    assert shop.look() == once
    assert shop.look() == once
    shop.restart()
    assert shop.look() == once
    assert runs.started == []


def aims(
    woken: list[tuple[str, str | None, str | None]],
) -> list[tuple[str, str | None]]:
    """The reason and the tip of each wake on record."""
    return [(why, head) for why, head, _ in woken]


def test_a_run_that_ended_with_no_stop_line_gives_its_round_back_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run of the server ended with no stop line (killed, or dead while the server was down),
    and the task's due step is now its session's read. While its run lock is held, nothing is
    written and nobody is woken. Once it is free, one look writes one stop line for the proposed
    tip, and the session gets one wake for it, also after a restart."""
    shop = Shop(tmp_path)
    shop.base("b2")
    Runs(monkeypatch)
    stored(shop, in_the_servers_round(carried=False))
    state = shop.here.where.state
    with front_lock.held(state, EXPORT, shop.now):
        assert shop.look() == []
    assert front_stop.newest(shop.record(), front_stop.STOPS) is None
    once = [(front.WHY, TIP, None)]
    shop.look()
    shop.restart()
    assert shop.look() == once
    assert shop.look() == once
    line = front_stop.newest(shop.record(), front_stop.STOPS)
    assert line is not None
    assert (line.line, line.head) == (front_stop.REFUSED, TIP)
    lines = [
        one for one in shop.record().journal if getattr(one, "line", None) == line.line
    ]
    assert len(lines) == 1


def test_a_run_that_ended_while_its_step_is_the_servers_gives_nothing_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The run ended with no stop line, but the task's due step, its checks, is still the
    server's: no stop line and no wake; the next run takes the step."""
    shop = Shop(tmp_path)
    shop.base("b2")
    runs = Runs(monkeypatch)
    stored(shop, in_the_servers_round(carried=True))
    assert shop.look() == []
    assert front_stop.newest(shop.record(), front_stop.STOPS) is None
    assert runs.started == [EXPORT]
