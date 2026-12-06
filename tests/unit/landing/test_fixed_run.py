"""`lem land run SLUG` as a loop (`app/landing/fixed_run.py`): it takes each fixed step its look
gives, under the step's own lock with the rule checked there; a step another took, or that is
not due any more, is looked at again; a refusal stops it with that refusal, named by its step,
and the step is not one it ran; a fault of the look after it does not lose it; a fault of a
step is the command's fault, exit 3; a step that keeps being refused ends it with that refusal,
which names who holds the step; its line of the checks is the line of its own run only. The
look and the steps are stand-ins here; the journeys run them (`journeys.test_land_run`)."""

import dataclasses
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, cast

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from lem.app.landing import fixed_look, fixed_run, frame, step
from lem.cli import lazy
from lem.kernel.errors import Fault, Refusal
from lem.model.landing.world import Due
from lem.records.journal.landing import CheckEnd
from lem.store import tasks
from unit.landing.worlds import CHECKED, PREPARED, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"
START = Due(step="start", why="start is due", actor="session")
BASE = Due(step="base", why="base is due", actor="session")
CHECKS = Due(step="checks", why="checks are due", actor="session")
READ = Due(step="read", why="the review is due", actor="session")
RED = Refusal("red", "the checks are red: `false` failed", "a builder repairs it")
HELD = Refusal(
    "step-held",
    "another step of fix-the-login runs now, `lem land base` (pid 7)",
    "wait",
)


def ended_red(said: str) -> Callable[[Record], Record]:
    """A change that adds a red end of the checks with the line `said`."""

    def change(one: Record) -> Record:
        end = CheckEnd(at=MOMENT, outcome="red", say=said, tip=TIP)
        return replace(one, journal=(*one.journal, end))

    return change


@dataclass
class Stand:
    """The looks, each `(due, takes)`, the last for good; each step taken, the refusals of each
    step by its name, the line of the end of the checks each step writes, and a failure of the
    looks after the first."""

    where: Any
    looks: list[tuple[Due, bool]]
    refusals: dict[str, list[Exception]] = field(default_factory=dict)
    writes: dict[str, str] = field(default_factory=dict)
    taken: list[str] = field(default_factory=list)
    failing: Exception | None = None
    seen: int = 0
    links: list[str | None] = field(default_factory=list)

    def looked(self) -> fixed_look.Look:
        self.seen += 1
        if self.failing is not None and self.seen > 1:
            raise self.failing
        due, takes = self.looks.pop(0) if len(self.looks) > 1 else self.looks[0]
        found = tasks.read(self.where.state, SLUG)
        return fixed_look.Look(record=found, due=due, takes=takes, held=None)

    @contextmanager
    def held(
        self, _folder: Path, _slug: str, verb: str, check: object
    ) -> Iterator[frame.Context]:
        assert getattr(check, "func", None) is fixed_run.fixed_now
        self.taken.append(verb)
        found = tasks.read(self.where.state, SLUG)
        yield cast("frame.Context", Held(record=found))

    def act(self, verb: str) -> Callable[[frame.Context], object]:
        def acted(_context: frame.Context, link: str | None = None) -> object:
            self.links.append(link)
            said = self.writes.get(verb)
            if said is not None:
                current = tasks.read(self.where.state, SLUG)
                tasks.update(self.where.state, SLUG, ended_red(said), current.revision)
            queued = self.refusals.get(verb)
            if queued:
                raise queued.pop(0)
            return None

        return acted


@dataclass(frozen=True)
class Held:
    """The context a step's act gets under its lock, as far as the command reads it."""

    record: Record


def stand_in(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    looks: list[tuple[Due, bool]],
    refusals: dict[str, list[Exception]] | None = None,
    *,
    writes: dict[str, str] | None = None,
    failing: Exception | None = None,
) -> Stand:
    """A workspace with the task on record and an older pass in its journal, and the
    stand-ins of the looks, the steps' refusals and writes, and a failing look."""
    where = workspace(tmp_path)
    passed = CheckEnd(at=MOMENT, outcome="passed", say="an older pass", tip=TIP)
    tasks.create(
        where.state, replace(record(SLUG, status="landing"), journal=(passed,))
    )
    stand = Stand(
        where=where,
        looks=looks,
        refusals=refusals or {},
        writes=writes or {},
        failing=failing,
    )
    monkeypatch.setattr(fixed_look.Driver, "looked", stand.looked)
    monkeypatch.setattr(step, "held", stand.held)
    acts = {verb: stand.act(verb) for verb in ("start", "base", "checks")}
    monkeypatch.setattr(fixed_run, "ACTS", acts)
    return stand


def stood(stand: Stand, link: str | None = None) -> dict[str, Any]:
    """What the command prints with the stand-ins of `stand`, with the board's address `link`
    of the task's thread."""
    pause = fixed_look.Pause(sleep=lambda _seconds: None)
    said = fixed_run.run(stand.where.checkout, SLUG, pause, link=link)
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return printed


def test_it_takes_each_fixed_step_and_stops_at_the_first_that_is_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    looks = [(START, True), (BASE, True), (CHECKS, True), (READ, False)]
    stand = stand_in(tmp_path, monkeypatch, looks=looks)
    said = stood(stand)
    assert stand.taken == ["start", "base", "checks"]
    assert said["result"]["ran"] == ["start", "base", "checks"]
    assert said["result"]["due"]["step"] == "read"
    assert said["next"]["command"] == f"lem land read {SLUG}"
    assert "say" not in said


def test_a_refusal_stops_it_with_the_steps_own_result_and_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = stand_in(
        tmp_path,
        monkeypatch,
        looks=[(BASE, True), (CHECKS, True), (CHECKS, False)],
        refusals={"checks": [RED]},
        writes={"checks": "fix-the-login: the checks are red"},
    )
    said = stood(stand)
    assert said["result"]["refused"] == {
        "step": "checks",
        "code": "red",
        "why": RED.why,
        "fix": RED.fix,
    }
    assert said["result"]["ran"] == ["base"]
    assert said["say"] == "fix-the-login: the checks are red"
    assert "next" not in said


def test_the_block_of_no_checks_of_start_gives_its_line_as_the_commands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    link = f"http://127.0.0.1:4537/studio/repo/inbox/{SLUG}"
    line = f"{SLUG} waits for a check command. Answer in the Inbox ({link}), ..."
    blocked = Refusal("no-checks", "no command", "add the commands", say=line)
    looks = [(START, True), (START, False)]
    stand = stand_in(tmp_path, monkeypatch, looks=looks, refusals={"start": [blocked]})
    said = stood(stand, link)
    assert stand.links == [link]
    assert said["result"]["refused"]["code"] == "no-checks"
    assert said["say"] == line


def test_a_refusal_before_any_end_of_the_checks_says_no_older_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    no_polish = Refusal("no-polish", "the tip lost the polish pass", "the pass again")
    looks = [(CHECKS, True), (CHECKS, False)]
    stand = stand_in(
        tmp_path, monkeypatch, looks=looks, refusals={"checks": [no_polish]}
    )
    said = stood(stand)
    assert said["result"]["refused"]["code"] == "no-polish"
    assert "say" not in said


def test_the_refusal_survives_a_fault_of_the_look_after_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = stand_in(
        tmp_path,
        monkeypatch,
        looks=[(CHECKS, True)],
        refusals={"checks": [RED]},
        failing=Fault("the forge did not answer"),
    )
    said = stood(stand)
    assert said["result"]["refused"]["code"] == "red"
    assert said["result"]["due"]["step"] == "checks"
    why = said["result"]["due"]["why"]
    assert "the look after the refusal failed: the forge did not answer" in why


def test_a_fault_of_a_step_is_the_commands_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    stand = stand_in(
        tmp_path,
        monkeypatch,
        looks=[(START, True)],
        refusals={"start": [RuntimeError("git broke")]},
    )
    code = lazy.main(["--repo", str(stand.where.checkout), "land", "run", SLUG])
    assert code == 3
    assert '"fault"' in capsys.readouterr().out


def test_a_step_another_took_is_looked_at_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    looks = [(CHECKS, True), (CHECKS, True), (READ, False)]
    stand = stand_in(tmp_path, monkeypatch, looks=looks, refusals={"checks": [HELD]})
    said = stood(stand)
    assert stand.taken == ["checks", "checks"]
    assert said["result"]["ran"] == ["checks"]
    assert said["result"]["due"]["step"] == "read"


def test_a_step_that_keeps_being_refused_ends_it_with_who_holds_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stand = stand_in(
        tmp_path, monkeypatch, looks=[(BASE, True)], refusals={"base": [HELD] * 20}
    )
    said = stood(stand)
    assert len(stand.taken) == fixed_run.LOOKS
    assert stand.seen == fixed_run.LOOKS
    assert said["result"]["ran"] == []
    assert said["result"]["refused"]["code"] == "step-held"
    assert "(pid 7)" in said["result"]["refused"]["why"]
    assert "next" not in said


def test_the_rule_is_read_again_under_the_steps_lock(tmp_path: Path) -> None:
    """A session's run that ended red after the look and before the lock: the step is
    refused `judged` under the lock, and the command looks again."""
    where = workspace(tmp_path)
    git = ModelGit(checkout=where.checkout)
    red = replace(CHECKED, outcome="red")
    held = task(**{**PREPARED, "checked": red})
    stale = frame.Context(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=where,
        record=ended_red("red")(held),
        world=world(),
    )
    with pytest.raises(Refusal) as judged:
        fixed_run.fixed_now(stale, go_on=False)
    assert judged.value.code == "judged"
    fresh = replace_context(stale, task(**{**PREPARED, "checked": None}))
    fixed_run.fixed_now(fresh, go_on=False)


def replace_context(context: frame.Context, found: Record) -> frame.Context:
    """The context with the record `found`."""
    return dataclasses.replace(context, record=found)
