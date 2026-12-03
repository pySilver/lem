"""The board server's runner and loops under a failure: a duty's fault is its board's problem
with its traceback in the server's log at most once an hour, and the next tick tries it again;
a refusal has no traceback; a workspace whose ports do not bind costs no other workspace; and a
loop of the server's life whose step fails is every board's problem until a step runs, while
the board keeps serving. A workspace whose folder is gone leaves the list at the next tick, with
a line in the server's log, and comes back at a `lem` command in it."""

import itertools
import logging
import time
from datetime import timedelta
from typing import TYPE_CHECKING

import anyio

from fakes.forge import LocalForge
from fakes.records import MOMENT
from lem.app.sessions import seen
from lem.board import turns, workspaces
from lem.board.duties import context, forge, guard, memory, prune, runner
from lem.board.duties.memory import MEMORY, Kept, Traces
from lem.cli import lazy
from lem.kernel.errors import Fault, Refusal
from lem.ports.faults import Unanswered
from unit.board.duties.test_forge import pulled
from unit.board.duties.world import duty_of, opened
from unit.board.service.given import made
from unit.owner.looked import proposed
from unit.sessions.world import here_of
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here
    from lem.ports.forge_facts import Pull
    from lem.store.places import Workspace

FORGE = "lem.board.duties.forge"
GUARD = "lem.board.duties.guard"
PRUNE = "lem.board.duties.prune"
FAULT = "Lem's files are neither in /gone/lem/data, as in an installed Lem"
TRACED = "the traceback of the fault of"


def traces(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    """The records of the server's log that carry a duty's traceback."""
    return [one for one in caplog.records if TRACED in one.getMessage()]


def test_a_duty_fault_is_its_boards_problem_and_the_next_tick_runs_it_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    calls: list[int] = []

    def tick(_duty: object) -> None:
        calls.append(len(calls))
        if len(calls) <= 2:
            raise Fault(FAULT)

    monkeypatch.setattr(runner, "DUTIES", (GUARD,))
    monkeypatch.setattr(guard, "tick", tick)
    here = here_of(tmp_path)
    kept = Kept()
    caplog.set_level(logging.ERROR)

    runner.ticked(duty_of(here, MOMENT, kept))
    runner.ticked(duty_of(here, MOMENT + timedelta(seconds=20), kept))

    assert kept.problems == {"guard": f"the board's duty guard failed: Fault: {FAULT}"}
    [traced] = traces(caplog)
    assert isinstance(traced.exc_info, tuple)
    assert isinstance(traced.exc_info[1], Fault)
    assert "shop" in traced.getMessage()
    err = capsys.readouterr().err
    assert (
        err.count(f"lem serve: shop: the board's duty guard failed: Fault: {FAULT}")
        == 1
    )

    runner.ticked(duty_of(here, MOMENT + timedelta(seconds=40), kept))

    assert calls == [0, 1, 2]
    assert kept.problems == {}


def test_a_problem_that_holds_is_one_line_in_the_servers_log_and_on_the_board_each_tick(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The input of the backlog item, 2026-11-30: a problem that held filled `serve.log` to
    its cap within one day with one line written again at each tick. Here the duty itself
    raises the same refusal from 09:00 to 12:00, 541 ticks of 20 s, and again at 14:00; the
    forge's own silence is the next case."""
    words = ["gh: the forge does not answer"]

    def tick(_duty: object) -> None:
        if words[0]:
            raise Refusal("forge", words[0], "the owner checks the network")

    monkeypatch.setattr(runner, "DUTIES", (FORGE,))
    monkeypatch.setattr(forge, "tick", tick)
    here = here_of(tmp_path)
    kept = Kept()
    nine = MOMENT.replace(hour=9)
    capsys.readouterr()

    def at(moment: datetime) -> str | None:
        runner.ticked(duty_of(here, moment, kept))
        return kept.problems.get(runner.LOOK_FAILURE)

    problem = (
        "the board's look at GitHub failed: Refusal: gh: the forge does not answer. "
        "the owner checks the network"
    )
    shown = [at(nine + timedelta(seconds=20 * step)) for step in range(541)]
    assert shown == [problem] * 541
    assert capsys.readouterr().err == f"lem serve: shop: {problem}\n"

    words[0] = ""
    assert at(nine.replace(hour=12)) is None
    words[0] = "gh: the forge does not answer"
    assert at(nine.replace(hour=14)) == problem
    assert at(nine.replace(hour=14, second=20)) == problem
    words[0] = "gh: the forge refused the token"
    other = problem.replace("does not answer", "refused the token")
    assert at(nine.replace(hour=14, second=40)) == other
    assert capsys.readouterr().err.splitlines() == [
        f"lem serve: shop: {problem}",
        f"lem serve: shop: {other}",
    ]


def test_a_forge_that_does_not_answer_for_three_hours_is_one_line_in_the_servers_log(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Criterion 1 of the task: the forge does not answer pull request 44 from 09:00 to
    12:00, 540 ticks of 20 s with a look every 3 minutes; the board shows the problem at each
    tick, and `serve.log` gets its line once. It answers at 12:00, is silent again at 14:00,
    and says other words at 14:03."""
    monkeypatch.setattr(runner, "DUTIES", (FORGE,))
    here = here_of(tmp_path)
    opened(here, "gift-note", proposed=proposed())
    found = here.ports.forge
    assert isinstance(found, LocalForge)
    kept = Kept()
    nine = MOMENT.replace(hour=9)
    capsys.readouterr()

    def at(moment: datetime) -> tuple[str, ...]:
        runner.ticked(duty_of(here, moment, kept))
        return tuple(kept.problems.values())

    problem = "the board cannot ask GitHub about the open pull requests: gh: no pull request 44"
    shown = [at(nine + timedelta(seconds=20 * step)) for step in range(540)]
    assert shown == [(problem,)] * 540
    assert capsys.readouterr().err == f"lem serve: shop: {problem}\n"

    pulled(here)
    assert at(nine.replace(hour=12)) == ()
    del found.pulls[44]
    assert at(nine.replace(hour=14)) == (problem,)
    assert at(nine.replace(hour=14, second=20)) == (problem,)

    def down(number: int) -> Pull:
        raise Unanswered("gh", f"HTTP 502 for pull request {number}")

    monkeypatch.setattr(found, "pull", down)
    other = problem.replace("no pull request 44", "HTTP 502 for pull request 44")
    assert at(nine.replace(hour=14, minute=3)) == (other,)
    assert at(nine.replace(hour=14, minute=6)) == (other,)
    assert capsys.readouterr().err.splitlines() == [
        f"lem serve: shop: {problem}",
        f"lem serve: shop: {other}",
    ]


def test_a_duty_fault_whose_words_change_writes_one_traceback_an_hour(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    calls: list[int] = []

    def tick(_duty: object) -> None:
        calls.append(len(calls))
        raise Fault(f"the fault of call {len(calls)}")

    monkeypatch.setattr(runner, "DUTIES", (GUARD,))
    monkeypatch.setattr(guard, "tick", tick)
    here = here_of(tmp_path)
    kept = Kept()
    caplog.set_level(logging.ERROR)
    for step in range(3):
        runner.ticked(duty_of(here, MOMENT + timedelta(seconds=20 * step), kept))
    assert kept.problems["guard"].endswith("Fault: the fault of call 3")
    assert len(traces(caplog)) == 1

    monkeypatch.setattr(memory, "TRACE_EVERY", 0.0)
    runner.ticked(duty_of(here, MOMENT + timedelta(hours=2), kept))

    [_, later] = traces(caplog)
    assert "(2 more failures of it since its last traceback)" in later.getMessage()


def test_a_trace_is_due_once_in_each_hour_with_the_count_of_failures_since() -> None:
    held = Traces()
    assert held.due("guard", 0.0) == 0
    assert held.due("guard", 10.0) is None
    assert held.due("guard", 3599.0) is None
    assert held.due("guard", 3600.0) == 2
    assert held.due("forge", 3600.0) == 0
    assert held.due("guard", 3601.0) is None


def test_a_duty_refusal_is_on_the_board_with_no_traceback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def tick(_duty: object) -> None:
        raise Refusal("no-session", "agterm does not answer", "the owner starts agterm")

    monkeypatch.setattr(runner, "DUTIES", (GUARD,))
    monkeypatch.setattr(guard, "tick", tick)
    kept = Kept()
    caplog.set_level(logging.ERROR)

    runner.ticked(duty_of(here_of(tmp_path), MOMENT, kept))

    assert kept.problems["guard"].endswith(
        "Refusal: agterm does not answer. the owner starts agterm"
    )
    assert traces(caplog) == []


def test_a_duty_that_got_no_list_of_sessions_says_so_and_asks_the_owner_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The input of the server's log, 2026-12-01: the guard and the conflict duty got no list
    from agterm in 30 s, three times, while agterm ran. The board says what agterm said and
    that the duty runs again by itself; it asks no check of agterm and no run of a command."""

    def tick(_duty: object) -> None:
        raise seen.Unlisted("tree gave no answer in 30 s")

    monkeypatch.setattr(runner, "DUTIES", (GUARD,))
    monkeypatch.setattr(guard, "tick", tick)
    kept = Kept()
    caplog.set_level(logging.ERROR)

    runner.ticked(duty_of(here_of(tmp_path), MOMENT, kept))

    assert kept.problems["guard"] == (
        "the board's duty guard got no list of sessions from agterm: tree gave no answer in "
        f"30 s. It runs again by itself every {runner.TICK} s, and nothing waits for the owner"
    )
    for asked in ("agterm runs", "doctor", "runs this again"):
        assert asked not in kept.problems["guard"]
    assert traces(caplog) == []


def test_a_fault_of_the_keeping_is_a_line_and_its_traceback_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def tick(_duty: object) -> None:
        raise ModuleNotFoundError("No module named 'lem.store.survey'")

    monkeypatch.setattr(runner, "DUTIES", (PRUNE,))
    monkeypatch.setattr(prune, "tick", tick)
    here = here_of(tmp_path)
    kept = Kept()
    caplog.set_level(logging.ERROR)

    runner.ticked(duty_of(here, MOMENT, kept))
    runner.ticked(duty_of(here, MOMENT + timedelta(seconds=20), kept))

    assert kept.problems == {}
    assert len(traces(caplog)) == 1
    err = capsys.readouterr().err
    assert err.count("lem prune failed: ModuleNotFoundError: No module named") == 2


def test_a_workspace_whose_ports_do_not_bind_costs_no_other_workspace(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    broken = here_of(tmp_path / "broken")
    shop = here_of(tmp_path / "shop")
    ran: list[str] = []

    def spaces(_home: Path) -> list[tuple[str, Workspace]]:
        return [("broken", broken.where), ("shop", shop.where)]

    def bound(space: Workspace, _environ: object, _home: Path) -> Here:
        if space == broken.where:
            raise Fault(FAULT)
        return shop

    monkeypatch.setattr(runner, "spaces", spaces)
    monkeypatch.setattr(context, "bound", bound)
    monkeypatch.setattr(runner, "ticked", lambda duty: ran.append(duty.name))
    caplog.set_level(logging.ERROR)

    runner.tick(tmp_path / "home", MOMENT)
    runner.tick(tmp_path / "home", MOMENT + timedelta(seconds=20))

    assert ran == ["shop", "shop"]
    problems = MEMORY.problems_of(broken.where.checkout)
    assert problems == (f"the board's duties do not run: Fault: {FAULT}",)
    assert MEMORY.problems_of(shop.where.checkout) == ()
    assert len(traces(caplog)) == 1


def test_a_loop_that_fails_is_every_boards_problem_until_a_step_runs_and_the_board_serves(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    ticks: list[int] = []
    failing = [True]

    def tick(_home: Path) -> None:
        ticks.append(len(ticks))
        if failing[0]:
            raise Fault(FAULT)

    monkeypatch.setattr(runner, "TICK", 0.05)
    monkeypatch.setattr(runner, "tick", tick)
    caplog.set_level(logging.ERROR)
    board = made(tmp_path, None)
    said = "the duties of the board server failed, and runs again every 0.05 s"

    with board.main() as client:
        waited(lambda: len(ticks) >= 3)
        assert client.get("/api/server").status_code == 200
        assert f"{said}: Fault:" in client.get("/studio/shop/").text
        failing[0] = False
        waited(lambda: MEMORY.loop_problem(runner.NAME) is None)
        assert said not in client.get("/studio/shop/").text

    [failed] = [one for one in caplog.records if "the duties" in one.getMessage()]
    assert failed.getMessage() == (
        "lem serve: the duties of the board server failed, and runs again "
        "(0 more failures of it since its last traceback)"
    )
    assert isinstance(failed.exc_info, tuple)
    assert isinstance(failed.exc_info[1], Fault)


def ticked_names(
    home: Path, monkeypatch: pytest.MonkeyPatch, here: Here
) -> Callable[[], list[str]]:
    """One tick of the duties with the list of `home`: the names of the workspaces it ran,
    each bound to `here`'s fake ports and running no duty."""
    ran: list[str] = []
    monkeypatch.setattr(context, "bound", lambda *_args: here)
    monkeypatch.setattr(runner, "ticked", lambda duty: ran.append(duty.name))

    def once() -> list[str]:
        ran.clear()
        runner.tick(home, MOMENT)
        return list(ran)

    return once


def gone_lines(capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The lines of the server's log that say a folder left the board."""
    err = capsys.readouterr().err
    return [one for one in err.splitlines() if "is gone" in one]


def gone_line(folder: Path) -> str:
    """The server's line for the folder `folder` that left the board."""
    return (
        f"lem serve: {folder.name}: the folder {folder} is gone, so it leaves the board; "
        "a lem command in it puts it back on the board"
    )


def test_a_workspace_whose_folder_is_gone_leaves_the_list_at_the_next_tick_and_comes_back(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    home = tmp_path / "config" / "lem"
    root = tmp_path.resolve()
    scratch = workspace(root / "lem-scratch")
    mine = workspace(root / "lem")
    folders = (scratch.checkout, root / "probe-settings", root / "settings-probe")
    for one in (*folders, mine.checkout):
        workspaces.changed(home, str(one), add=True)
    tick = ticked_names(home, monkeypatch, here_of(tmp_path / "shop"))
    capsys.readouterr()

    assert tick() == ["lem-scratch", "lem"]

    assert workspaces.listed(home) == (str(scratch.checkout), str(mine.checkout))
    assert gone_lines(capsys) == [gone_line(one) for one in folders[1:]]
    assert (scratch.lem / "settings.toml").is_file()
    assert (mine.lem / "settings.toml").is_file()

    away = root / "away"
    scratch.checkout.rename(away)
    assert tick() == ["lem"]
    assert workspaces.listed(home) == (str(mine.checkout),)
    assert gone_lines(capsys) == [gone_line(scratch.checkout)]
    assert (away / ".lem" / "settings.toml").is_file()
    assert (mine.lem / "settings.toml").is_file()

    away.rename(scratch.checkout)
    assert lazy.main(["--repo", str(scratch.checkout), "task", "list"]) == 0
    assert workspaces.listed(home) == (str(mine.checkout), str(scratch.checkout))


def test_a_folder_with_no_lem_stays_on_the_list(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home = tmp_path / "home"
    bare = tmp_path.resolve() / "bare"
    bare.mkdir()
    workspaces.changed(home, str(bare), add=True)
    tick = ticked_names(home, monkeypatch, here_of(tmp_path / "shop"))

    assert tick() == []

    assert workspaces.listed(home) == (str(bare),)
    assert gone_lines(capsys) == []


def test_a_list_that_cannot_lose_a_gone_folder_is_a_line_and_the_workspaces_still_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    home = tmp_path / "home"
    mine = workspace(tmp_path.resolve() / "lem")
    for one in (tmp_path.resolve() / "probe-settings", mine.checkout):
        workspaces.changed(home, str(one), add=True)

    def changed(_home: Path, path: str, *, add: bool) -> bool:
        raise Refusal(
            "workspaces-write", f"{path} {add}", "the owner makes it writable"
        )

    tick = ticked_names(home, monkeypatch, here_of(tmp_path / "shop"))
    monkeypatch.setattr(workspaces, "changed", changed)
    capsys.readouterr()

    assert tick() == ["lem"]

    err = capsys.readouterr().err
    assert (
        "lem serve: the duties: the list of workspaces kept its gone folders: " in err
    )
    assert "Refusal:" in err


def waited(done: Callable[[], bool]) -> None:
    """Wait until `done` holds, ten seconds at most."""
    deadline = time.monotonic() + 10
    while not done() and time.monotonic() < deadline:
        time.sleep(0.02)
    assert done()


def test_a_step_that_fails_at_once_waits_its_period_and_logs_one_traceback(
    caplog: pytest.LogCaptureFixture,
) -> None:
    errors: list[Exception | None] = [Fault(FAULT), OSError("the disk is full"), None]
    moments: list[float] = []

    async def served() -> None:
        stopping = anyio.Event()

        def step() -> None:
            moments.append(time.monotonic())
            error = errors.pop(0)
            if error is not None:
                raise error
            anyio.from_thread.run_sync(stopping.set)

        turn = turns.Turn(name="the watcher", every=0.2, step=step)
        with anyio.fail_after(10):
            await turns.kept_up(turn, stopping)

    caplog.set_level(logging.ERROR)
    anyio.run(served)

    assert errors == []
    assert all(later - first >= 0.2 for first, later in itertools.pairwise(moments))
    failed = [
        one.exc_info[1] for one in caplog.records if isinstance(one.exc_info, tuple)
    ]
    assert [type(one) for one in failed] == [Fault]
    assert MEMORY.loop_problem("the watcher") is None
