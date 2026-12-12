"""The checks and the polish pass on a real repository: a fast-track task of the walking skeleton
(`tests/journeys/test_skeleton.py`) taken to the step `checks`, then paths the step
`land-checks` proves (`landing.md` E and F).

Every `lem` runs in this process through the tree (`lem.cli.lazy.main`), with the skeleton's
ports, but where a stop needs a process of its own: then a runner script binds the same ports
in a child, and the test ends it in a `finally`. The machine has 2 places of each kind, so that
no case waits at the gate (`tests/journeys/conftest.py`).
"""

import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from msgspec.structs import replace

from fakes.repo import run_git
from journeys.test_skeleton import (
    CRITERIA,
    NO_TEST,
    SLUG,
    Killed,
    World,
    lem,
    made,
    upto,
)
from lem.app.landing import (
    checks_criteria,
    checks_gate,
    checks_judge,
    checks_run,
    frame,
    pr_checks,
)
from lem.board.views.activity import tell_checks
from lem.board.views.timeline import drawn as timeline_drawn
from lem.board.views.timeline import frame as timeline_frame
from lem.board.views.timeline.shapes import Held
from lem.kernel import clock, folders
from lem.model.criteria import digest, read
from lem.records.criterion import CriterionTest
from lem.records.journal.landing import CheckEnd
from lem.records.work import Plan
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.records.base import Moment
    from lem.records.landing.checks import CriterionCheck, Outcome
    from lem.records.record import Record
    from lem.records.red import Red

type Envelope = dict[str, Any]
TESTS = Path(__file__).resolve().parents[2]
# How long a case waits for a child to reach a point, in seconds: a child starts Python, git
# and a command on a machine other builders load (unmeasured estimate, with room).
REACH = 60.0


def machine(slots: int) -> Path:
    """This machine's count of places of each kind, in the test's own home, which it gives."""
    home = folders.home_for_writing(os.environ)
    (home / "machine.toml").write_text(f"[load]\nslots = {slots}\n")
    return home


def settings(world: World, commands: str, serial: str = "[]") -> None:
    """The main checkout's checks, as the main checkout's file says them now."""
    path = world.checkout / ".lem" / "settings.toml"
    head = path.read_text().split("[checks]")[0]
    path.write_text(f"{head}[checks]\ncommands = {commands}\nserial = {serial}\n")


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    """The skeleton's task, up to the step `checks`, on a machine with 2 places of each kind
    (`tests/journeys/conftest.py`)."""
    made_world = made(tmp_path, monkeypatch)
    upto(capsys, made_world, "checks")
    return made_world


def checks(capsys: pytest.CaptureFixture[str], world: World, *words: str) -> Envelope:
    """`lem land checks SLUG WORDS` in the main checkout."""
    return lem(capsys, world.checkout, "land", "checks", SLUG, *words)


def due(capsys: pytest.CaptureFixture[str], world: World) -> str:
    """The step `lem land next` names."""
    return str(lem(capsys, world.checkout, "land", "next", SLUG)["result"]["step"])


def record_of(world: World) -> Envelope:
    """The task's record, as its file says it."""
    return world.record()


def committed(world: World, name: str, body: str, message: str = "a change") -> None:
    """A commit of the builder in the task's worktree."""
    path = world.worktree / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body)
    run_git(world.worktree, "add", "--all")
    run_git(world.worktree, "commit", "--quiet", "--message", message)


# Criterion 3 of the plan 2026-11-28-full-run-guard-ignores-other-tasks: a command that prints its
# totals on standard output, then its red line on standard error, and exits 1.
RED_AFTER_TOTALS = (
    "echo 'total: 120 collected, 120 passed, 0 failed'; "
    "echo 'FAIL the run left a lock behind' >&2; exit 1"
)
RED_LINE = "FAIL the run left a lock behind"


def test_a_red_line_after_the_totals_reaches_the_record_the_refusal_status_and_the_lines(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    settings(world, f'["{RED_AFTER_TOTALS}"]')
    refused = checks(capsys, world)["refusal"]
    found = record_of(world)
    [outcome] = found["landing"]["checked"]["outcomes"]
    assert outcome["last"] == RED_LINE
    output = world.task_folder / outcome["output"]
    assert output.read_text().splitlines() == [
        "total: 120 collected, 120 passed, 0 failed",
        RED_LINE,
    ]
    assert refused["code"] == "red"
    assert refused["why"] == (
        f'the checks are red on 1 command(s): {RED_AFTER_TOTALS}, whose last line is "'
        f'{RED_LINE}" (its output: {output})'
    )
    [command] = found["journal"][-1]["commands"]
    assert (command["last"], command["output"]) == (RED_LINE, outcome["output"])
    ended = checks(capsys, world, "--status")["result"]["ended"]
    assert ended["failed"] == [
        {
            "name": RED_AFTER_TOTALS,
            "passed": False,
            "last": RED_LINE,
            "output": outcome["output"],
        }
    ]
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    assert pr_checks.commands(record.landing.checked if record.landing else None) == (
        f"- check, `{RED_AFTER_TOTALS}`: {RED_LINE}",
    )
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    [told, _] = tell_checks.ended(end)
    assert (told.head, told.sub) == ("Check failed", RED_LINE)


def test_the_checks_remove_what_their_commands_leave(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    exclude = world.checkout / ".git" / "info" / "exclude"
    exclude.write_text("__pycache__/\n.venv/\n")
    stale = world.worktree / "pkg" / "__pycache__"
    stale.mkdir(parents=True)
    (stale / "x.pyc").write_bytes(b"\0")
    (world.worktree / ".venv" / "__pycache__").mkdir(parents=True)
    settings(world, '["mkdir -p out/deep && touch out/deep/left.txt left.txt"]')
    assert checks(capsys, world)["ok"] is True
    removed = record_of(world)["landing"]["checked"]["removed"]
    assert removed["bytecode"] == ["pkg/__pycache__/"]
    assert removed["untracked"] == ["left.txt", "out/deep/left.txt"]
    assert (world.worktree / ".venv" / "__pycache__").is_dir()
    assert run_git(world.worktree, "status", "--porcelain") == ""


@pytest.mark.parametrize(
    ("command", "said"),
    [
        ("echo more >> README.md", "changed what git tracks"),
        (
            "git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x",
            "made a commit",
        ),
    ],
    ids=["a tracked file", "a commit"],
)
def test_a_command_that_changes_the_tree_it_judges_is_refused(
    world: World, capsys: pytest.CaptureFixture[str], command: str, said: str
) -> None:
    settings(world, f'["{command}"]')
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "tracked-change"
    assert said in refused["why"]
    assert record_of(world)["landing"]["checked"]["outcome"] == "refused"


# A run whose command runs, stopped by `--stop` from another process, as a session or the
# board does.

RUNNER = """
import sys
from pathlib import Path
sys.path[:0] = [sys.argv[1]]
from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.cli import lazy
from lem.ports.place import Place
folder, checkout = Path(sys.argv[2]), Path(sys.argv[3])
repo = RealRepo(origin=folder / "origin.git", checkout=checkout, teammate=folder / "teammate", branch="main")
place = Place(checkout=checkout, home=folder / "home", environ=git_env())
ports = wiring.Ports(git=git_cli.bind(place), forge=LocalForge(remote=repo), terminal=FakeTerminal(), harness=FakeHarness(), tracker=FakeTracker(), judge=FakeJudge())
wiring.bound = lambda place: ports
sys.exit(lazy.main(["--repo", str(checkout), "land", "checks", sys.argv[4]]))
"""


def started_at(pid: int) -> str | None:
    """When the process `pid` started, as the process table says it; None when it is gone."""
    ran = subprocess.run(
        ["ps", "-o", "lstart=", "-p", str(pid)],
        capture_output=True,
        text=True,
        check=False,
    )
    return ran.stdout.strip() or None


@dataclass
class Children:
    """The children a case starts and the commands they start, each known by its pid and its
    start, and each ended when the case ends, also when an assertion failed after its start: a
    child gets the stop it would get from `--stop`, then a kill; a command's group a kill."""

    procs: list[subprocess.Popen[str]] = field(default_factory=list)
    groups: dict[int, str] = field(default_factory=dict)

    def own(self, pid_file: Path) -> int:
        """The command whose pid `pid_file` names, owned from now on."""
        pid = int(pid_file.read_text())
        started = started_at(pid)
        if started is not None:
            self.groups[pid] = started
        return pid

    def end_all(self) -> None:
        for proc in self.procs:
            if proc.poll() is None:
                proc.send_signal(signal.SIGTERM)
                try:
                    proc.wait(timeout=REACH)
                except subprocess.TimeoutExpired:
                    proc.kill()
            proc.communicate(timeout=REACH)
        for pid, started in self.groups.items():
            if started_at(pid) == started:
                os.killpg(pid, signal.SIGKILL)

    def left(self) -> list[int]:
        return [
            pid for pid, started in self.groups.items() if started_at(pid) == started
        ]


@pytest.fixture
def child(world: World) -> Iterator[Children]:
    """The children a case starts, each ended when the case ends."""
    held = Children()
    yield held
    held.end_all()
    assert held.left() == []


def running(world: World, started: Children) -> subprocess.Popen[str]:
    """`lem land checks SLUG` in a child of its own, with the skeleton's ports."""
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        RUNNER,
        str(TESTS),
        str(world.repo.checkout.parent),
        str(world.checkout),
        SLUG,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    started.procs.append(proc)
    return proc


def reached(look: object, what: str) -> None:
    """Wait until `look()` is true."""
    deadline = time.monotonic() + REACH
    while time.monotonic() < deadline:
        if callable(look) and look():
            return
        time.sleep(0.2)
    raise AssertionError(f"the child did not reach {what} in {REACH:g} s")


def test_a_stop_ends_the_command_that_runs_with_what_it_started_and_keeps_the_run_stopped(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    pid_file = world.folder / "command.pid"
    line = f"echo the test hangs here; echo $$ > {pid_file}; sleep 60"
    settings(world, f"[\"sh -c '{line}'\"]")
    proc = running(world, child)
    reached(lambda: pid_file.is_file() and pid_file.read_text().strip(), "its command")
    child.own(pid_file)
    status = checks(capsys, world, "--status")["result"]
    assert status["running"] is True
    assert status["seconds"] is not None
    assert "waits" not in status
    assert checks(capsys, world, "--stop")["result"]["stopped"] is True
    out, _ = proc.communicate(timeout=REACH)
    assert proc.returncode == 1
    assert "the checks were stopped" in out
    with pytest.raises(ProcessLookupError):
        os.kill(int(pid_file.read_text()), 0)
    found = record_of(world)
    assert found["landing"]["checked"]["outcome"] == "stopped"
    [stopped] = found["landing"]["checked"]["outcomes"]
    assert stopped["passed"] is False
    assert (
        world.task_folder / stopped["output"]
    ).read_text() == "the test hangs here\n"
    assert found["journal"][-1]["outcome"] == "stopped"
    assert due(capsys, world) == "checks"
    assert checks(capsys, world, "--stop")["result"]["stopped"] is False


# `lem serial` alone.


def serial(world: World, *words: str, wait: bool = True) -> subprocess.Popen[str]:
    """`lem serial -- WORDS` as a process of its own, as a project's suite starts it."""
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-m",
        "lem",
        "--repo",
        str(world.checkout),
        "serial",
        "--",
        *words,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    if wait:
        proc.communicate(timeout=REACH)
    return proc


# The polish pass of the standard track, on the same task made a task of that track.

PLAN = "docs/plans/receive.md"


def standard(world: World, tests: str = NO_TEST) -> None:
    """The task takes the standard track, with its recorded criteria in the plan the record
    names, and the owner's approval of them on that track, as a standard-track task's record
    holds them."""
    plan = CRITERIA.replace("Size: small", "Size: full") + tests
    committed(world, PLAN, plan + "\n## Tasks\n\n1. Say receive.\n", "docs: the plan")
    sheet = read.sheet_of(plan, PLAN)

    def full(found: Record) -> Record:
        shape = found.task.shape and replace(found.task.shape, track="full")
        small = found.task.criteria.approvals[-1]
        approval = replace(
            small,
            number=small.number + 1,
            by="owner",
            size="full",
            digest=digest.of_texts("full", small.criteria),
            replaces=small.number,
        )
        criteria = replace(
            found.task.criteria,
            size=sheet.size,
            why=sheet.why,
            digest=sheet.digest,
            criteria=sheet.criteria,
            approvals=(*found.task.criteria.approvals, approval),
        )
        task = replace(found.task, shape=shape, plan=Plan(path=PLAN), criteria=criteria)
        return replace(found, task=task)

    state = world.checkout / ".lem" / "state"
    tasks.update(state, SLUG, full, tasks.read(state, SLUG).revision)


def polish(capsys: pytest.CaptureFixture[str], world: World, *words: str) -> Envelope:
    return lem(capsys, world.checkout, "land", "polish", SLUG, *words)


def test_the_polish_pass_keeps_its_start_and_its_run_which_the_checks_take(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert polish(capsys, world)["refusal"]["code"] == "not-due"
    standard(world)
    assert polish(capsys, world, "--done")["refusal"]["code"] == "not-started"
    assert due(capsys, world) == "polish"
    brief = polish(capsys, world)["result"]
    tip = run_git(world.worktree, "rev-parse", "HEAD")
    assert (brief["done"], brief["before"], brief["frozen"]) == (False, tip, [PLAN])
    assert brief["commits"][-1].endswith("docs: the plan")
    assert polish(capsys, world)["result"]["before"] == tip
    assert due(capsys, world) == "polish"
    committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    (world.worktree / "stray.txt").write_text("nobody committed me\n")
    dirty = polish(capsys, world, "--done")["refusal"]
    assert dirty["code"] == "not-due"
    assert "changes nobody committed" in dirty["why"]
    (world.worktree / "stray.txt").unlink()
    done = polish(capsys, world, "--done")
    assert done["ok"] is True, done
    kept = record_of(world)["landing"]["polished"]
    assert (kept["before"], kept["commits"]) == (tip, 1)
    assert "run" in kept
    assert due(capsys, world) == "checks"
    ran: list[object] = []
    monkeypatch.setattr(checks_criteria, "red", lambda *given: ran.append(given))
    assert checks(capsys, world)["ok"] is True
    assert ran == []
    assert polish(capsys, world, "--done")["refusal"]["code"] == "not-due"


def live_checks(world: World) -> list[str]:
    """The heads of the Timeline's live stretches of the checks, from the record as it is."""
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    drawn = timeline_frame.frame_of(record, clock.now())
    return [
        one.head
        for one in timeline_drawn.drawn(record, drawn)
        if isinstance(one, Held) and one.live and one.lane == "checks"
    ]


@pytest.mark.parametrize("committed_pass", [False, True], ids=["no-commit", "commit"])
def test_the_check_end_says_if_the_criteria_tests_came_from_an_earlier_run(
    world: World,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    *,
    committed_pass: bool,
) -> None:
    committed(world, "tests/receive.sh", "grep -q receive README.md\n", "test: receive")
    standard(world, "   - test: `sh tests/receive.sh` in `tests/receive.sh`\n")
    assert polish(capsys, world)["ok"]
    if committed_pass:
        committed(world, "NOTES.md", "a note the pass corrected\n", "docs: a note")
    done = polish(capsys, world, "--done")
    assert done["ok"], done
    seen: list[list[str]] = []
    tested, judged, ran = (
        checks_criteria.red,
        checks_judge.criteria_of,
        checks_run.every,
    )

    def testing(workspace: places.Workspace, record: Record, now: Moment) -> Red:
        seen.append(live_checks(world))
        return tested(workspace, record, now)

    def looked(found: Red | None, taken: str | None) -> tuple[CriterionCheck, ...]:
        seen.append(live_checks(world))
        return judged(found, taken)

    def running(context: frame.Context) -> tuple[Outcome, ...]:
        seen.append(live_checks(world))
        return ran(context)

    monkeypatch.setattr(checks_criteria, "red", testing)
    monkeypatch.setattr(checks_judge, "criteria_of", looked)
    monkeypatch.setattr(checks_run, "every", running)
    checked = checks(capsys, world)
    assert checked["ok"], checked
    # the Timeline says that the tests of the criteria run while they run, before the first
    # command, and no more once their result is on record or the run took the one on record;
    # the judgment after the commands takes the preflight's check as it was
    if committed_pass:
        assert seen == [["The checks"], ["The checks"], ["The checks"]]
    else:
        assert seen == [
            ["The tests of the criteria run"],
            ["The checks"],
            ["The checks"],
            ["The checks"],
        ]
    assert live_checks(world) == []
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    end = record.journal[-1]
    assert isinstance(end, CheckEnd)
    assert end.seconds is not None and end.seconds >= 0
    assert record.landing and record.landing.checked
    [criterion] = record.landing.checked.criteria
    assert criterion.red_on_base and criterion.green_on_tip
    if committed_pass:
        assert end.taken == criterion.taken_at == end.tip
        assert "taken from the earlier run" in tell_checks.took(end)
    else:
        assert end.taken is None and criterion.taken_at is None
        assert "taken from the earlier run" not in tell_checks.took(end)


def test_a_pass_that_changed_the_plan_or_rewrote_the_branch_is_refused(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    standard(world)
    start = polish(capsys, world)["result"]["before"]
    committed(world, PLAN, "# receive\n\nanother plan\n", "docs: the plan, changed")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "frozen"
    assert PLAN in refused["why"]
    run_git(world.worktree, "reset", "--quiet", "--hard", f"{start}~1")
    assert polish(capsys, world, "--done")["refusal"]["code"] == "rewritten"


def test_a_pass_after_which_the_criteria_do_not_hold_is_refused(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    standard(world, "   - test: `sh tests/check.sh` in `tests/check.sh`\n")
    polish(capsys, world)
    committed(world, "README.md", "The README says recieve.\n", "docs: undo")
    refused = polish(capsys, world, "--done")["refusal"]
    assert refused["code"] == "criteria"
    assert refused["why"].startswith("after the polish pass the tests of the criteria")
    assert "polished" in record_of(world)["landing"]
    assert "after" not in record_of(world)["landing"]["polished"]


# The review of 2026-11-25 (`/tmp/lem-rebuild/reviews/land-checks/findings.md`): each case
# failed on the code before its change.


def criteria_tests(
    world: World, *tests: CriterionTest, no_test: str | None = None
) -> None:
    """The task's one criterion held by `tests`, or by none and `no_test`, in `criteria.md`,
    which the checks take into the record before their first command."""
    lines = [
        f"   - test: `{test.command}` in {', '.join(f'`{name}`' for name in test.files)}\n"
        for test in tests
    ]
    if no_test is not None:
        lines.append(f"   - no test: {no_test}\n")
    (world.task_folder / "criteria.md").write_text(CRITERIA + "".join(lines))


def recorded_tests(world: World, *tests: CriterionTest) -> None:
    """The task's one criterion held by `tests` in its record, as another command writes it
    while the checks run."""

    def tested(found: Record) -> Record:
        criteria = found.task.criteria
        criterion = replace(criteria.criteria[0], tests=tests)
        changed = replace(criteria, criteria=(criterion,))
        return replace(found, task=replace(found.task, criteria=changed))

    state = world.checkout / ".lem" / "state"
    tasks.update(state, SLUG, tested, tasks.read(state, SLUG).revision)


def test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    test = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
    criteria_tests(world, test)
    changed = replace(test, command="sh tests/check.sh --other")

    def owner_changes_it(gate: object) -> bool:
        recorded_tests(world, changed)
        return False

    monkeypatch.setattr(checks_gate.Gate, "passed", owner_changes_it)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "contract-moved"
    found = record_of(world)
    assert "red" not in found["task"]["criteria"]
    assert found["landing"]["checked"]["outcome"] == "refused"
    assert due(capsys, world) == "checks"


def test_a_run_cut_off_after_its_first_command_leaves_no_old_pass_in_force(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert checks(capsys, world)["ok"] is True
    before = (world.checkout / ".lem" / "settings.toml").read_text()
    settings(world, '["test -f README.md", "true"]')
    ran = checks_run.every

    def cut(context: frame.Context) -> object:
        ran(context)
        raise Killed("after the first command")

    monkeypatch.setattr(checks_run, "every", cut)
    with pytest.raises(Killed):
        checks(capsys, world)
    capsys.readouterr()
    (world.checkout / ".lem" / "settings.toml").write_text(before)
    assert due(capsys, world) == "checks"


def test_the_serial_commands_stop_at_their_first_failure(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = world.folder / "late"
    settings(world, '["true"]', f'["false", "touch {marker}"]')
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "red"
    assert not marker.exists()
    outcomes = record_of(world)["landing"]["checked"]["outcomes"]
    assert [one["command"] for one in outcomes] == ["true", "false"]


def test_a_criterion_with_no_test_and_no_reason_is_refused_before_the_first_command(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = world.folder / "ran"
    settings(world, f'["touch {marker}"]')
    criteria_tests(world)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "criteria"
    assert "names no test" in refused["why"]
    assert not marker.exists()


def test_a_stop_during_the_criteria_tests_keeps_the_run_stopped(
    world: World, capsys: pytest.CaptureFixture[str], child: Children
) -> None:
    pid_file = world.folder / "criterion.pid"
    script = f"echo $$ > {pid_file}; sleep 60\n"
    committed(world, "tests/check.sh", script, "test: a slow one")
    test = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
    criteria_tests(world, test)
    proc = running(world, child)
    reached(
        lambda: pid_file.is_file() and pid_file.read_text().strip(),
        "the criterion's test",
    )
    child.own(pid_file)
    assert checks(capsys, world, "--stop")["result"]["stopped"] is True
    out, _ = proc.communicate(timeout=REACH)
    assert proc.returncode == 1
    assert '"code":"stopped"' in out
    found = record_of(world)
    assert found["landing"]["checked"]["outcome"] == "stopped"
    assert found["journal"][-1]["outcome"] == "stopped"
    assert not list(world.worktree.parent.glob(f"{SLUG}.red-*"))


def test_a_file_untracked_before_the_checks_is_not_removed_and_start_refuses_it(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    (world.worktree / "mine.txt").write_text("the builder's own\n")
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "not-due"
    assert "changes nobody committed" in refused["why"]
    assert (world.worktree / "mine.txt").is_file()
