"""C185 of the merged list's area "11 Questions and sessions" (partial): the guard's step looks
again under the task's lock and acts only on the task's newest session
(`app/sessions/guard_steps.py:stepped`, `guard_acts.py:refusal`;
`docs/plans/2026-12-10-suite-questions-and-sessions.md`, task 2).

The case wraps the lock the step takes (`locks.held` of the task's `session.lock`), its look
(`guard_look.looked`) and the terminal's `tell`, and keeps the order of the three. A newer open
of the task, written just after the lock is taken, is one the step's look must see: a look made
before the lock misses it and acts on the old session.
"""

from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING

from fakes.records import MOMENT
from lem.app.sessions import guard_look, guard_steps, opening
from lem.kernel import locks
from unit.sessions.terminal import LookingTerminal, with_caller
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from collections.abc import Generator
    from datetime import datetime
    from io import TextIOWrapper
    from pathlib import Path

    import pytest

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Side

QUIET = MOMENT + timedelta(minutes=45)


@dataclass
class Telling(LookingTerminal):
    """The terminal of the task's sessions, which puts each line told in the case's order of
    events."""

    events: list[str] = field(default_factory=list)

    def tell(self, session: str, line: str, side: Side = "left") -> None:
        super().tell(session, line, side)
        self.events.append("tell")


def watched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, newer: bool
) -> tuple[Here, Telling, str]:
    """A task in its build, its session `session-1` quiet for 45 minutes, and the step's lock
    and look in the order of events; with `newer`, a newer session of the task opens just after
    the lock is taken. Its workspace, its terminal and its first session."""
    terminal = Telling(panes=with_caller().panes)
    here = here_of(tmp_path, terminal)
    made(here, status="building", lead="builder")
    first = opening.open_session(here, SLUG, "new", None, MOMENT).session
    events = terminal.events
    real_look = guard_look.looked

    @contextmanager
    def held(path: Path) -> Generator[TextIOWrapper]:
        with locks.held(path) as stream:
            events.append("taken")
            if newer:
                opening.opened_held(here, SLUG, "owner", first, QUIET)
            yield stream
        events.append("let go")

    def looked(called: Here, slug: str, now: datetime) -> guard_look.Looked:
        events.append("look")
        return real_look(called, slug, now)

    monkeypatch.setattr(guard_steps, "locks", SimpleNamespace(held=held))
    monkeypatch.setattr(guard_look, "looked", looked)
    return here, terminal, first


def test_a_newer_session_opened_under_the_lock_makes_the_step_act_on_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The status message is due for `session-1`, and a newer session opens once the step holds
    the lock: the step's look sees it, the step refuses as `gone`, and nothing is told or opened
    but that newer session."""
    here, terminal, first = watched(tmp_path, monkeypatch, newer=True)
    acted = guard_steps.stepped(here, SLUG, "status", first, QUIET)
    assert (acted.acted, acted.why) == (False, "gone")
    assert terminal.told == []
    assert len(terminal.openings) == 2
    assert terminal.events == ["taken", "look", "let go"]


def test_the_steps_look_and_its_act_come_between_the_take_of_the_lock_and_its_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no newer session, the step tells `session-1` its status message, and its look and
    its `tell` both come while it holds the task's lock."""
    here, terminal, first = watched(tmp_path, monkeypatch, newer=False)
    acted = guard_steps.stepped(here, SLUG, "status", first, QUIET)
    assert acted.acted is True
    assert terminal.told == [(first, f"lem: {SLUG} status")]
    assert terminal.events == ["taken", "look", "tell", "let go"]
