"""`lem serve take SLUG` (`app/landing/server_step.py`): it runs the due start, base or checks
when the rule gives it to the server, through that step's own command, and nothing else; any
other due step it leaves, and prints it as `lem land next` does. The due step and the commands
are stand-ins here; the journeys run them on real git (`journeys.test_server_steps`)."""

from typing import TYPE_CHECKING, Any, Literal

import msgspec
import pytest

from fakes.records import record
from lem.app.landing import next as next_step
from lem.app.landing import server_step
from lem.kernel.envelope import Envelope
from lem.model.landing.world import Due
from lem.store import tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"


def taken(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, due: Due
) -> tuple[list[str], dict[str, Any]]:
    """What `lem serve take` runs for the due step `due`, and what it prints."""
    where = workspace(tmp_path)
    tasks.create(where.state, record(SLUG, status="landing"))
    ran: list[str] = []

    def due_with(
        found: object, current: Record, *, fetch: bool = True
    ) -> tuple[Due, bool]:
        assert fetch is True
        return due, True

    def step(name: str) -> server_step.Run:
        def run(folder: Path, slug: str) -> Envelope:
            ran.append(f"{name} {slug}")
            return Envelope(ok=True)

        return run

    monkeypatch.setattr(next_step, "due_with", due_with)
    monkeypatch.setattr(
        server_step, "RUNS", {name: step(name) for name in ("start", "base", "checks")}
    )
    said = server_step.run(where.checkout, SLUG)
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return ran, printed


@pytest.mark.parametrize("step", ["start", "base", "checks"])
def test_the_servers_start_base_and_checks_run_through_their_own_command(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    step: Literal["start", "base", "checks"],
) -> None:
    due = Due(step=step, why="w", actor="server")
    ran, _ = taken(tmp_path, monkeypatch, due)
    assert ran == [f"{step} {SLUG}"]


@pytest.mark.parametrize(
    "due",
    [
        Due(step="checks", why="the checks of this tip are red", actor="session"),
        Due(step="base", why="a conflict waits", actor="session"),
        Due(step="read", why="the review is due", actor="session"),
        Due(
            step="merge",
            why="the board's server merges it",
            by="merger",
            actor="server",
        ),
        Due(step="clean", why="it landed", actor="server"),
        Due(step="wait", why="behind the front"),
    ],
    ids=[
        "red checks",
        "a conflict",
        "the review",
        "the server's merge",
        "the server's cleanup",
        "a rest",
    ],
)
def test_any_other_step_is_left_as_it_is_and_said(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, due: Due
) -> None:
    ran, printed = taken(tmp_path, monkeypatch, due)
    assert ran == []
    assert printed["ok"] is True
    assert printed["result"]["step"] == due.step
