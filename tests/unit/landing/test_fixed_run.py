"""`lem land run SLUG` as a loop (`app/landing/fixed_run.py`): it takes each fixed step its look
gives, under the step's own lock with the rule checked there; a step another took, or that is
not due any more, is looked at again; a refusal stops it with that refusal as the step gave it;
a step that keeps being refused ends it after its bound; before the checks it waits for the
processes a run before it left, and says them when they stay. The look, the steps and the
processes are stand-ins here; the journeys run them (`journeys.test_land_run`)."""

import dataclasses
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import record
from lem.app.landing import checks_left, fixed_look, fixed_run, frame, step
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Refusal
from lem.model.landing.world import Due
from unit.landing.worlds import CHECKED, PREPARED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"
START = Due(step="start", why="start is due", actor="session")
BASE = Due(step="base", why="base is due", actor="session")
CHECKS = Due(step="checks", why="checks are due", actor="session")
READ = Due(step="read", why="the review is due", actor="session")
RED = Refusal("red", "the checks are red: `false` failed", "a builder repairs it")
HELD = Refusal("step-held", "another step runs", "wait")


@dataclass
class Stand:
    """The looks, each `(due, takes)`, the last for good; each step taken, the refusals of each
    step by its name, and the processes a run before left, by look."""

    looks: list[tuple[Due, bool]]
    refusals: dict[str, list[Refusal]] = field(default_factory=dict)
    taken: list[str] = field(default_factory=list)
    left: list[tuple[int, ...]] = field(default_factory=list)
    pauses: list[float] = field(default_factory=list)

    def looked(self) -> tuple[Record, Due, bool]:
        found = self.looks.pop(0) if len(self.looks) > 1 else self.looks[0]
        return record(SLUG, status="landing"), found[0], found[1]

    def landed(
        self, _folder: Path, _slug: str, verb: str, _act: object, check: object
    ) -> Envelope:
        assert check is fixed_run.fixed_now
        self.taken.append(verb)
        queued = self.refusals.get(verb)
        if queued:
            raise queued.pop(0)
        return Envelope(ok=True)

    def leftover(self, _path: Path) -> tuple[int, ...]:
        return self.left.pop(0) if len(self.left) > 1 else (self.left or [()])[0]


def stood(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stand: Stand
) -> dict[str, Any]:
    """What the command prints with the stand-ins of `stand`."""
    where = workspace(tmp_path)
    monkeypatch.setattr(fixed_look.Driver, "looked", stand.looked)
    monkeypatch.setattr(step, "landed", stand.landed)
    monkeypatch.setattr(checks_left, "left", stand.leftover)
    clock = [0.0]

    def sleep(seconds: float) -> None:
        stand.pauses.append(seconds)
        clock[0] += seconds

    pause = fixed_look.Pause(now=lambda: clock[0], sleep=sleep)
    said = fixed_run.run(where.checkout, SLUG, pause)
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return printed


def test_it_takes_each_fixed_step_and_stops_at_the_first_that_is_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand([(START, True), (BASE, True), (CHECKS, True), (READ, False)])
    said = stood(tmp_path, monkeypatch, stand)
    assert stand.taken == ["start", "base", "checks"]
    assert said["result"]["ran"] == ["start", "base", "checks"]
    assert said["result"]["due"]["step"] == "read"
    assert said["next"]["command"] == f"lem land read {SLUG}"


def test_a_refusal_stops_it_with_the_steps_own_code_why_and_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand([(CHECKS, True), (CHECKS, False)], refusals={"checks": [RED]})
    said = stood(tmp_path, monkeypatch, stand)
    assert said["result"]["refused"] == {
        "code": "red",
        "why": RED.why,
        "fix": RED.fix,
    }
    assert said["result"]["ran"] == ["checks"]
    assert "next" not in said


def test_a_step_another_took_is_looked_at_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand(
        [(CHECKS, True), (CHECKS, True), (READ, False)], refusals={"checks": [HELD]}
    )
    said = stood(tmp_path, monkeypatch, stand)
    assert stand.taken == ["checks", "checks"]
    assert said["result"]["ran"] == ["checks"]
    assert said["result"]["due"]["step"] == "read"


def test_a_step_that_keeps_being_refused_ends_it_after_its_bound(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand([(BASE, True)], refusals={"base": [HELD] * 20})
    said = stood(tmp_path, monkeypatch, stand)
    assert len(stand.taken) == fixed_run.LOOKS
    assert said["result"]["ran"] == []
    assert said["result"]["due"]["step"] == "base"


def test_the_checks_wait_for_the_processes_a_run_before_left(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand([(CHECKS, True), (READ, False)], left=[(4242,), (4242,), ()])
    said = stood(tmp_path, monkeypatch, stand)
    assert stand.pauses == [fixed_look.LOOK, fixed_look.LOOK]
    assert stand.taken == ["checks"]
    assert said["result"]["due"]["step"] == "read"


def test_processes_that_stay_are_said_and_no_run_starts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = Stand([(CHECKS, True)], left=[(4242,)])
    said = stood(tmp_path, monkeypatch, stand)
    assert stand.taken == []
    assert said["result"]["left"] == [4242]
    assert sum(stand.pauses) >= fixed_run.LEFT_SECONDS
    assert "next" not in said


def test_the_rule_is_read_again_under_the_steps_lock(tmp_path: Path) -> None:
    """A session's run that ended red after the look and before the lock: the step is
    refused `judged` under the lock, and the command looks again."""
    where = workspace(tmp_path)
    git = ModelGit(checkout=where.checkout)
    red = replace(CHECKED, outcome="red")
    stale = frame.Context(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=where,
        record=task(**{**PREPARED, "checked": red}),
        world=world(),
    )
    with pytest.raises(Refusal) as judged:
        fixed_run.fixed_now(stale)
    assert judged.value.code == "judged"
    fresh = replace_context(stale, task(**{**PREPARED, "checked": None}))
    fixed_run.fixed_now(fresh)


def replace_context(context: frame.Context, found: Record) -> frame.Context:
    """The context with the record `found`."""
    return dataclasses.replace(context, record=found)
