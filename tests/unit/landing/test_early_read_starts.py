"""The early read of the fast track starts with the checks, and the checks' own writes stay whole
while it runs (`docs/plans/2026-12-12-first-read-starts-with-the-checks.md`, task 1; criterion 1).

Criterion 1: once the refusals before the gate passed, the checks' step of a fast task tells the
pane of the newest session that carries the task the line `lem: SLUG early`, before it waits at
the gate, and a refusal of agterm there ends nothing: the run goes on to its end and writes it.
The step runs as `lem land checks` runs it (`checks_step.act`), with the gate, the take and the
judgment of the commands replaced, and the run's begin and end written into the task's record.

Criterion 1, its run to the end: the session writes the record while the checks run (the early
agents' spans, which step 5 shows on the board), so a write of another process that comes after
a write of the checks read the record and before it writes it is kept beside the checks' write,
and the checks' write is no `stale` refusal that ends the run. Each case puts the session's write just before the checks' write takes the task's lock
(`locks.held` of `task.lock`), at each write of the checks' step that today reads the revision
before that lock: the run's begin (`checks_ready.written`), a wait at the gate
(`checks_waits.noted`), the criteria's run (`checks_criteria.red`) and its hold
(`checks_criteria.held`).
"""

import contextlib
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING, NamedTuple
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.terminal import FakeTerminal
from lem.app import wiring
from lem.app.landing import (
    changes,
    checks_criteria,
    checks_ready,
    checks_red_run,
    checks_step,
    checks_take,
    checks_verdict,
    checks_waits,
    frame,
)
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.model.landing import waits_for
from lem.ports.faults import Unanswered
from lem.ports.terminal import Pane
from lem.records.journal.landing import CheckEnd
from lem.records.journal.task import SpanMark
from lem.records.red import Inputs, Red
from lem.store import places, tasks
from unit.landing.worlds import BASE, BASED, CHECKED, MOMENT, STARTED, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    from lem.ports.terminal import Side
    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "fix-the-login"
SESSION = "S-41"
LINE = f"lem: {SLUG} early"
# The session's span of the early read, as `lem task span SLUG builder start --job "the early
# read"` writes it while the checks run.
SPAN = SpanMark(at=MOMENT, name="builder", edge="start", job="the early read")


def landing(tmp_path: Path) -> tuple[Workspace, Record]:
    """A fast task whose landing has started and taken its base, with no run of the checks."""
    space = workspace(tmp_path / "shop")
    stored = tasks.create(space.state, task(started=STARTED, based=BASED))
    return space, stored


# ---- criterion 1: the line to the session, before the gate, and a refusal that ends nothing ----


def unanswered(session: str) -> Exception:
    """agtermctl gave no answer: the fault of the port."""
    return Unanswered("agtermctl", f"no session {session}")


def refused(session: str) -> Exception:
    """agtermctl answered with a refusal (`adapters/agterm_ctl.py:said`)."""
    return Refusal("terminal", f"agterm refused the line to {session}", "run it again")


@dataclass
class Pane41(FakeTerminal):
    """agterm with the task's session `SESSION`: each line it is told, in `events`, and what
    agterm raises after it, when `refusal` gives one."""

    events: list[str] = field(default_factory=list)
    refusal: Callable[[str], Exception] | None = None

    def tell(self, session: str, line: str, side: Side = "left") -> None:
        self.events.append(f"told {session}: {line}")
        if self.refusal is not None:
            raise self.refusal(session)
        super().tell(session, line, side)


@dataclass
class Gate:
    """The gate of the machine, passed at once."""

    events: list[str]

    def freed(self) -> None:
        """The run's place, given back."""


def checks_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, terminal: Pane41
) -> tuple[Workspace, frame.Context]:
    """The checks' step of the fast task, its session `SESSION` on record, with the take and
    the gate passed at once and the commands judged red."""
    space, stored = landing(tmp_path)
    folder = places.task_folder(space.state, SLUG)
    opened = Open(at=MOMENT, session=SESSION, name=SLUG, phase="land", why="start")
    log.append(folder, opened)
    terminal.panes[SESSION] = Pane(id=SESSION, name=SLUG)
    ports = wiring.Ports(
        git=Mock(),
        forge=Mock(),
        terminal=terminal,
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    monkeypatch.setattr(wiring, "bound", lambda _place: ports)

    def gated(_held: frame.Context) -> Gate:
        terminal.events.append("gate")
        return Gate(terminal.events)

    run = replace(CHECKED, outcome="red")
    monkeypatch.setattr(checks_take, "ready", lambda context: context)
    monkeypatch.setattr(checks_ready, "gated", gated)
    monkeypatch.setattr(
        checks_verdict, "judged", lambda _held, _began: checks_verdict.Verdict(run=run)
    )
    context = frame.Context(
        ports=ports, workspace=space, record=stored, world=world(), run="r-1"
    )
    return space, context


@pytest.mark.parametrize(
    "refusal",
    [None, unanswered, refused],
    ids=["told", "agterm-gives-no-answer", "agterm-refuses"],
)
def test_the_checks_of_a_fast_task_tell_its_session_to_read_early_and_run_to_their_end(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    refusal: Callable[[str], Exception] | None,
) -> None:
    terminal = Pane41(refusal=refusal)
    space, context = checks_of(tmp_path, monkeypatch, terminal)
    ran = checks_step.act(context)
    assert terminal.events == [f"told {SESSION}: {LINE}", "gate"]
    assert ran.outcome == "red"
    journal = tasks.read(space.state, SLUG).journal
    ends = [one.outcome for one in journal if isinstance(one, CheckEnd)]
    assert ends == ["red"]


# ---- criterion 1: a write of the session between the checks' read and their write ----


@contextlib.contextmanager
def session_writes_first(
    monkeypatch: pytest.MonkeyPatch, state: Path
) -> Generator[None]:
    """The session's span of the early read, written once, just before the first write that
    takes the task's lock after this."""
    held = locks.held
    fired: list[bool] = []

    @contextlib.contextmanager
    def first(path: Path) -> Generator[object]:
        if path.name == tasks.LOCK and not fired:
            fired.append(True)
            before = tasks.read(state, SLUG)
            tasks.update(
                state, SLUG, partial(changes.noted, entry=SPAN), before.revision
            )
        with held(path) as stream:
            yield stream

    monkeypatch.setattr(locks, "held", first)
    yield
    monkeypatch.setattr(locks, "held", held)


class Writer(NamedTuple):
    """A write of the checks' step, and whether a record holds what it wrote."""

    write: Callable[[Workspace, Record, pytest.MonkeyPatch], None]
    kept: Callable[[Record], bool]


WAIT = checks_waits.serial_of(SLUG, "wait", MOMENT.timestamp(), 1.0, "r-1")
RED = Red(ok=True, at=MOMENT, digest="d1", inputs=Inputs(tip=TIP, base=BASE))


def began(space: Workspace, stored: Record, _patch: pytest.MonkeyPatch) -> None:
    """The run's begin, as `checks_step.placed` writes it."""
    context = frame.Context(
        ports=Mock(), workspace=space, record=stored, world=world(), run="r-1"
    )
    checks_ready.written(context, partial(checks_ready.began, at=MOMENT))


def waited(space: Workspace, _stored: Record, _patch: pytest.MonkeyPatch) -> None:
    """A wait of the run for the serial lock, as the gate and the lender write it."""
    checks_waits.noted(space.state, SLUG, WAIT)


def criteria_ran(space: Workspace, stored: Record, patch: pytest.MonkeyPatch) -> None:
    """The criteria's run with no test, as the checks' preflight writes it."""
    made = Mock(tests=(), red=lambda *_: RED)
    patch.setattr(checks_criteria, "prepared", lambda *_: made)
    checks_criteria.red(space, stored, MOMENT)


def git_held(space: Workspace, _stored: Record, _patch: pytest.MonkeyPatch) -> None:
    """The hold for the owner's step after a git of the criteria's run failed."""
    failure = checks_red_run.GitFailed("criteria", "git said no", "put it right")
    checks_criteria.held(space, SLUG, failure)


def begun(record: Record) -> bool:
    return any(
        isinstance(one, SpanMark) and one.name == "checks" and one.edge == "start"
        for one in record.journal
    )


WRITERS = [
    pytest.param(Writer(began, begun), id="the-run-s-begin"),
    pytest.param(
        Writer(waited, lambda record: WAIT in record.journal), id="a-wait-at-the-gate"
    ),
    pytest.param(
        Writer(criteria_ran, lambda record: record.task.criteria.red == RED),
        id="the-criteria-s-run",
    ),
    pytest.param(
        Writer(git_held, lambda record: waits_for.step_of(record.task) is not None),
        id="the-criteria-s-hold",
    ),
]


@pytest.mark.parametrize("writer", WRITERS)
def test_a_write_of_the_session_during_the_checks_is_kept_beside_the_checks_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, writer: Writer
) -> None:
    space, stored = landing(tmp_path)
    code: str | None = None
    with session_writes_first(monkeypatch, space.state):
        try:
            writer.write(space, stored, monkeypatch)
        except Refusal as refusal:
            code = refusal.code
    after = tasks.read(space.state, SLUG)
    assert (code, SPAN in after.journal, writer.kept(after)) == (None, True, True)
