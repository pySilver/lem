"""The board's one act, "Open the session": at the Mac a click goes to the task's session, and
opens one first when none carries it (as the task lacked one, or beside the one the guard
stopped); through the tailnet door it only opens the session a task lacks; and only from the
board's own page."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace
from starlette.testclient import TestClient

from fakes.records import MOMENT
from lem.app.sessions import acts, guard_steps, here, log, opening
from lem.board.acts import going, restarting
from lem.kernel import clock
from lem.ports.faults import Unanswered
from lem.records.journal.task import OwnerAct
from lem.store import places, tasks
from unit.board.acts.acts import SLUG, made, opened, read
from unit.board.acts.conftest import ORIGIN

if TYPE_CHECKING:
    import httpx

    from unit.board.acts.conftest import Board

SESSION = f"/tasks/{SLUG}/session"
HOUR = MOMENT + timedelta(hours=1)
LATER = HOUR + timedelta(minutes=10)
NOW = MOMENT + timedelta(hours=2)


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """The board's clicks come two hours after the session opened."""
    monkeypatch.setattr(clock, "now", lambda: NOW)


def opens(board: Board) -> list[str]:
    """Why each session Lem opened for the task opened."""
    found = log.read(places.task_folder(board.state, SLUG))
    return [act.why for act in found if isinstance(act, acts.Open)]


def newest(board: Board) -> str:
    """The session Lem opened last for the task."""
    found = log.newest_open(log.read(places.task_folder(board.state, SLUG)))
    assert found is not None
    return found.session


def said(answer: httpx.Response, status: int = 200) -> str:
    """The line of the click's answer, which must be `status`."""
    assert answer.status_code == status, answer.text
    body = answer.json()
    assert body["done"] is (status == 200)
    return body["said"]


def owner_acts(board: Board) -> list[OwnerAct]:
    """The owner's acts in the task's journal."""
    return [one for one in read(board).journal if isinstance(one, OwnerAct)]


def test_a_click_goes_to_the_live_session_and_opens_nothing(board: Board) -> None:
    made(board, status="building", lead="builder")
    live = opened(board, at=NOW)
    assert said(board.click(SESSION)) == going.SWITCHED
    assert board.terminal.panes[live].selected
    assert opens(board) == ["owner"]
    assert owner_acts(board) == []


def test_a_task_with_no_session_gets_one_that_the_click_goes_to(board: Board) -> None:
    made(board, "earlier-task", status="building", lead="builder")
    opened(board, "earlier-task", MOMENT)
    made(board, status="building", lead="builder")
    line = said(board.click(SESSION))
    assert line.startswith("A session of the task opened in agterm")
    assert line.endswith("agterm shows it.")
    assert opens(board) == ["owner"]
    assert board.terminal.panes[newest(board)].selected
    assert [(one.act, one.via) for one in owner_acts(board)] == [("session", "local")]
    assert said(board.click(SESSION)) == going.SWITCHED
    assert opens(board) == ["owner"]


def test_a_task_whose_session_ended_gets_a_fresh_one_as_dead(board: Board) -> None:
    made(board, status="building", lead="builder")
    gone = opened(board, at=MOMENT)
    board.terminal.end_agent(gone)
    said(board.click(SESSION))
    assert opens(board) == ["owner", "dead"]
    assert board.terminal.panes[newest(board)].selected


def stopped(board: Board) -> str:
    """A task whose session the guard stopped after its status message."""
    made(board, status="building", lead="builder")
    found = opened(board, at=MOMENT)
    bound = here.bound(board.checkout)
    guard_steps.stepped(bound, SLUG, "status", found, HOUR)
    guard_steps.stepped(bound, SLUG, "stopped", found, LATER)
    return found


def test_the_click_opens_beside_the_stopped_session_and_goes_to_the_fresh_one(
    board: Board,
) -> None:
    old = stopped(board)
    line = said(board.click(SESSION))
    assert "beside the one that stopped" in line
    assert (old, f"{SLUG} · replaced") in board.terminal.renamed
    assert opens(board) == ["owner", "stopped"]
    assert board.terminal.panes[newest(board)].selected
    assert not board.terminal.panes[old].selected


def test_the_replacement_opens_even_when_agterm_cannot_rename_the_old_session(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    stopped(board)

    def rename(_session: str, _name: str) -> None:
        raise Unanswered("agtermctl", "the old session disappeared")

    monkeypatch.setattr(board.terminal, "rename", rename)
    line = said(board.click(SESSION))
    assert "opened in agterm" in line
    assert "agtermctl: the old session disappeared" in line
    assert "agterm now names" not in line
    assert opens(board) == ["owner", "stopped"]


def test_a_stopped_session_that_is_gone_takes_the_open_of_a_task_with_none(
    board: Board,
) -> None:
    board.terminal.end_agent(stopped(board))
    said(board.click(SESSION))
    assert opens(board) == ["owner", "dead"]


def test_an_open_task_whose_stopped_session_is_gone_gets_a_fresh_one_as_dead(
    board: Board,
) -> None:
    """The "no session" row of an open task whose merge waits for its gone session: an old stop
    of the guard, from its build, leaves the click to the open of a task with none."""
    gone = stopped(board)
    found = read(board)
    task = replace(found.task, status="open")
    tasks.update(board.state, SLUG, lambda one: replace(one, task=task), found.revision)
    board.terminal.end_agent(gone)
    said(board.click(SESSION))
    assert opens(board) == ["owner", "dead"]


def test_a_stop_that_clears_under_the_lock_goes_to_the_session_that_works_again(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The row said "stopped", but the guard's look under the task's lock finds the session
    works again: the click opens nothing and goes to it."""
    old = stopped(board)
    working = guard_steps.refused(SLUG, "session-1", "working")
    monkeypatch.setattr(guard_steps, "stepped", lambda *_given: working)
    assert said(board.click(SESSION)) == going.SWITCHED
    assert board.terminal.panes[old].selected
    assert opens(board) == ["owner"]
    assert owner_acts(board) == []


def test_an_open_beside_the_stop_that_the_guard_cannot_read_is_refused(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    stopped(board)
    unread = guard_steps.refused(SLUG, "session-1", "unread")
    monkeypatch.setattr(guard_steps, "stepped", lambda *_given: unread)
    line = said(board.click(SESSION), 422)
    assert line.startswith(restarting.NOT_OPENED["unread"])
    assert opens(board) == ["owner"]
    assert owner_acts(board) == []


def no_select(_session: str) -> None:
    """agterm's answer to a select of a session it no longer has."""
    raise Unanswered("agtermctl", "no such session")


def test_a_session_agterm_does_not_select_is_refused_with_what_happened(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    made(board, status="building", lead="builder")
    live = opened(board, at=NOW)
    monkeypatch.setattr(board.terminal, "select", no_select)
    line = said(board.click(SESSION), 422)
    assert line.startswith(f"{going.RUNS} agterm did not switch to it")
    assert going.SWITCHED not in line
    assert live in board.terminal.panes
    assert owner_acts(board) == []


def test_a_session_opened_that_agterm_does_not_select_is_open_and_on_record(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    made(board, "earlier-task", status="building", lead="builder")
    opened(board, "earlier-task", MOMENT)
    made(board, status="building", lead="builder")
    monkeypatch.setattr(board.terminal, "select", no_select)
    line = said(board.click(SESSION), 422)
    assert line.startswith("A session of the task opened in agterm")
    assert "agterm did not switch to it" in line
    assert "agterm shows it" not in line
    assert opens(board) == ["owner"]
    assert [(one.act, one.via) for one in owner_acts(board)] == [("session", "local")]


def test_a_session_that_works_again_after_the_guards_stop_is_selected(
    board: Board,
) -> None:
    """The guard logged a stop; then the same agent took a turn after its status message, and
    the board's row no longer says "stopped": the click goes to that session."""
    old = stopped(board)
    turn = LATER + timedelta(minutes=5)
    worked = acts.Worked(at=turn, session=old, turn=turn)
    log.append(places.task_folder(board.state, SLUG), worked)
    assert said(board.click(SESSION)) == going.SWITCHED
    assert board.terminal.panes[old].selected
    assert opens(board) == ["owner"]
    assert owner_acts(board) == []


def test_an_open_that_another_page_made_first_is_not_put_on_record_as_his(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two pages clicked at once: the task's lock let one open the session, and the other's open
    found it running, so the second click opened nothing and writes no act of his."""
    made(board, status="building", lead="builder")
    live = opened(board, at=MOMENT)
    board.terminal.end_agent(live)
    running = opening.Opened(
        task=SLUG, session=live, name=SLUG, phase="build", already=True
    )
    monkeypatch.setattr(opening, "open_session", lambda *_given: running)
    assert said(board.click(SESSION)) == going.SWITCHED
    assert owner_acts(board) == []


def test_a_task_that_is_not_on_record_is_refused_with_its_repair(board: Board) -> None:
    line = said(board.click("/tasks/no-such-task/session"), 422)
    assert "no-such-task" in line
    assert opens(board) == []


def test_through_the_door_a_task_with_no_session_gets_one_at_the_mac_and_no_switch(
    door: Board,
) -> None:
    made(door, "earlier-task", status="building", lead="builder")
    opened(door, "earlier-task", MOMENT)
    made(door, status="building", lead="builder")
    line = said(door.client.post(f"{door.base}{SESSION}"))
    assert line.startswith("A session of the task opened in agterm")
    assert opens(door) == ["owner"]
    assert not door.terminal.panes[newest(door)].selected
    assert [(one.act, one.via) for one in owner_acts(door)] == [("session", "door")]


def test_through_the_door_a_live_session_is_neither_opened_nor_selected(
    door: Board,
) -> None:
    made(door, status="building", lead="builder")
    live = opened(door, at=NOW)
    assert said(door.client.post(f"{door.base}{SESSION}")) == going.AT_THE_MAC
    assert not door.terminal.panes[live].selected
    assert opens(door) == ["owner"]


@pytest.mark.parametrize(
    "headers",
    [
        {"origin": "https://evil.example"},
        {"origin": "null"},
        {},
        {"origin": ORIGIN, "sec-fetch-site": "cross-site"},
        {"origin": f"{ORIGIN}, {ORIGIN}"},
    ],
)
def test_a_click_from_another_origin_or_none_is_refused_and_opens_nothing(
    board: Board, headers: dict[str, str]
) -> None:
    made(board, status="building", lead="builder")
    answer = board.client.post(f"{board.base}{SESSION}", headers=headers)
    assert "board's own page" in said(answer, 403)
    assert opens(board) == []


def test_a_page_of_another_machine_opens_nothing_through_the_main_address(
    board: Board,
) -> None:
    made(board, status="building", lead="builder")
    other = TestClient(
        board.client.app, base_url=ORIGIN, client=("192.168.1.20", 50000)
    )
    answer = other.post(f"{board.base}{SESSION}", headers={"origin": ORIGIN})
    assert "Only a page on this Mac" in said(answer, 403)
    assert opens(board) == []


def test_a_workspace_or_a_host_not_on_the_list_is_not_found(board: Board) -> None:
    made(board)
    sent = {"origin": ORIGIN, "sec-fetch-site": "same-origin"}
    for base in (f"{board.base}-other", "/another-mac/shop"):
        answer = board.client.post(f"{base}/tasks/{SLUG}/session", headers=sent)
        assert answer.status_code == 404
