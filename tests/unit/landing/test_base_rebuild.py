"""`base`'s rebase through a stop in built files alone (`app/landing/base_rebuild.py`,
`rebuild_stop.py`, `rebuild_run.py`), over `ModelGit` with real shell commands in the worktree:
the rebuild and its record, a stop that goes to a builder (criteria 2 to 4 of
`docs/plans/2026-11-30-built-file-conflict-runs-its-build.md`), the worktree after the undo of a
failed rebuild, and the time limit of a command. The journey of
`tests/journeys/landing/test_base.py` runs criteria 1 and 6 on real git."""

import dataclasses
import os
import signal
import subprocess
import sys
import time
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import base, frame, rebuild_run
from lem.kernel.errors import Refusal
from lem.model.landing.world import Rules
from lem.ports.git_facts import GitRefused
from lem.records.landing.record import Landing
from lem.records.landing.start import Rebuilt, Resolution
from unit.landing.shell_notice import is_a_stop, without_notice
from unit.landing.worlds import BRANCH, STARTED, task, world

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app import wiring
    from lem.app.landing.frame import Change
    from lem.records.record import Record
    from lem.store.places import Workspace

BUILD = "cat src/card.txt src/form.txt > app.js"
FILES = {
    "README.md": b"the board\n",
    "src/card.txt": b"card\n",
    "src/form.txt": b"form\n",
    "app.js": b"card\nform\n",
}
# The task's form and its build, and a teammate's card and its build on origin's main.
FORM = {"src/form.txt": b"form 2\n", "app.js": b"card\nform 2\n"}
CARD = {"src/card.txt": b"card 2\n", "app.js": b"card 2\nform\n"}
MERGED = b"card 2\nform 2\n"


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Here(frame.Context):
    """A landing's context in a test's folder, whose writes are kept in order."""

    place: Path
    written: list[Record] = dataclasses.field(default_factory=list)

    @property
    def folder(self) -> Path:
        return self.place / "task"

    @property
    def worktree(self) -> Path:
        return self.place / "worktree"

    def write(self, record: Record, change: Change) -> Record:
        made = replace(change(record), revision=record.revision + 1)
        self.written.append(made)
        return made

    @property
    def git(self) -> ModelGit:
        return cast("ModelGit", self.ports.git)

    def last(self) -> Landing:
        """The landing as the last write left it."""
        return self.written[-1].landing or Landing()


def landing(
    folder: Path,
    built: Mapping[str, str],
    ours: Mapping[str, bytes] = FORM,
    theirs: Mapping[str, bytes] = CARD,
) -> Here:
    """A task whose commit of `ours` meets origin's main with a teammate's `theirs`, landing
    with the base's settings naming `built`."""
    git = ModelGit.init(folder / "checkout", dict(FILES))
    where = folder / "worktree"
    git.worktree_add(git.checkout, where, BRANCH, "main")
    for path, body in ours.items():
        (where / path).parent.mkdir(parents=True, exist_ok=True)
        (where / path).write_bytes(body)
    tip = git.commit(where, "the form", tuple(ours))
    assert isinstance(tip, str), tip
    git.outside_commit("main", dict(theirs))
    git.fetch(where)
    onto = git.tip(where, "origin/main")
    assert onto is not None
    rules = Rules(base="main", commands=("true",), built=dict(built))
    (folder / "task").mkdir()
    return Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", None),
        record=task(started=STARTED),
        world=world(base=onto, tip=tip, base_in_tip=False, rules=rules),
        place=folder,
    )


def refused(context: Here) -> Refusal:
    """The refusal of `base`'s rebase, the worktree back at the tip before it."""
    with pytest.raises(Refusal) as raised:
        base.rebased(context)
    git, where = context.git, context.worktree
    assert git.rebase_state(where) is None
    assert git.tip(where, "HEAD") == context.world.tip
    assert git.clean(where)
    return raised.value


def log_of(context: Here) -> str:
    """What the commands of the rebuilds wrote."""
    return (context.folder / rebuild_run.LOG).read_text()


def test_a_stop_in_a_built_file_alone_is_rebuilt_noted_on_the_mark_and_recorded(
    tmp_path: Path,
) -> None:
    context = landing(tmp_path, {"app.js": BUILD})
    moved, after = base.rebased(context)
    rebuilt = (Rebuilt(path="app.js", command=BUILD),)
    assert after.rebuilt == rebuilt
    git, where = context.git, context.worktree
    assert git.show(where, after.tip, "app.js") == MERGED
    assert git.show(where, after.tip, "src/form.txt") == b"form 2\n"
    assert git.rebase_state(where) is None
    assert git.clean(where)
    mark, noted = (one.landing or Landing() for one in context.written)
    assert mark.based is not None
    assert noted.based == replace(mark.based, rebuilt=rebuilt)
    based = base.recorded(moved, after)
    assert based.rebuilt == rebuilt
    kept, tip = context.last(), context.world.tip
    assert kept.rebuilt == rebuilt
    assert tip is not None
    assert kept.resolution == Resolution(
        files=("app.js",), before=tip, after=after.tip, base=context.world.base
    )
    assert log_of(context) == f"$ {BUILD}\nexit 0\n"


def test_each_stop_runs_its_command_once_though_two_of_its_files_share_it(
    tmp_path: Path,
) -> None:
    count = tmp_path / "count"
    command = f"echo ran >> {count} && cat src/card.txt > app.css && {BUILD}"
    context = landing(
        tmp_path,
        {"app.js": command, "app.css": command},
        ours={**FORM, "app.css": b"form 2\n"},
        theirs={**CARD, "app.css": b"card 2\n"},
    )
    git, where = context.git, context.worktree
    (where / "src/form.txt").write_bytes(b"form 3\n")
    (where / "app.js").write_bytes(b"card\nform 3\n")
    (where / "app.css").write_bytes(b"form 3\n")
    later = git.commit(where, "the form again", ("src/form.txt", "app.js", "app.css"))
    assert isinstance(later, str), later
    context = dataclasses.replace(context, world=replace(context.world, tip=later))
    _, after = base.rebased(context)
    assert count.read_text() == "ran\nran\n"
    assert git.show(where, after.tip, "app.js") == b"card 2\nform 3\n"
    assert git.show(where, after.tip, "app.css") == b"card 2\n"
    assert {one.path for one in after.rebuilt} == {"app.js", "app.css"}
    assert len(git.commits(where, context.world.base, after.tip)) == 2


def test_a_second_file_the_settings_name_with_a_command_that_ran_is_taken_with_it(
    tmp_path: Path,
) -> None:
    command = f"{BUILD} && echo map > app.js.map"
    context = landing(tmp_path, {"app.js": command, "app.js.map": command})
    _, after = base.rebased(context)
    assert context.git.show(context.worktree, after.tip, "app.js.map") == b"map\n"
    assert after.rebuilt == (
        Rebuilt(path="app.js", command=command),
        Rebuilt(path="app.js.map", command=command, beside=True),
    )


def test_a_stop_in_a_built_file_and_a_source_goes_to_a_builder_and_runs_no_command(
    tmp_path: Path,
) -> None:
    flag = tmp_path / "ran"
    context = landing(
        tmp_path,
        {"app.js": f"touch {flag} && {BUILD}"},
        ours={"src/card.txt": b"card 3\n", "app.js": b"card 3\nform\n"},
    )
    found = refused(context)
    assert not flag.exists()
    assert found.code == "conflict"
    assert "stopped on these file(s): app.js, src/card.txt; it was undone" in found.why
    assert found.fix.endswith(
        "The builder writes each built file with its command, never by hand: app.js by "
        f"`touch {flag} && {BUILD}`"
    )
    kept = context.last()
    assert kept.based is None
    assert kept.resolution is not None
    assert kept.resolution.files == ("app.js", "src/card.txt")


def test_a_stop_in_a_file_only_the_tasks_branch_names_as_built_goes_to_a_builder(
    tmp_path: Path,
) -> None:
    # the rules come from the base's settings (`tests/unit/landing/test_world_rules.py`); the
    # branch's own line names app.js, and no command runs
    flag = tmp_path / "ran"
    line = f'[built]\n"app.js" = "touch {flag}"\n'.encode()
    context = landing(tmp_path, {}, ours={**FORM, ".lem/settings.toml": line})
    found = refused(context)
    assert not flag.exists()
    assert found.code == "conflict"
    assert "stopped on these file(s): app.js;" in found.why
    assert "never by hand" not in found.fix


@pytest.mark.parametrize(
    ("command", "said"),
    [
        ("echo broken; exit 1", "and it failed (exit 1)"),
        (f"{BUILD}; echo lock >> README.md", "and it changed README.md, which the"),
        (f"{BUILD}; echo report > build-report.txt", "and it changed build-report.txt"),
        (f"{BUILD}; echo formatted >> src/form.txt", "and it changed src/form.txt"),
        ("true", "and it left app.js missing"),
    ],
    ids=["exit-1", "a-tracked-file", "an-untracked-file", "a-staged-source", "no-file"],
)
def test_a_rebuild_that_fails_goes_to_a_builder_with_why_and_the_file_of_its_output(
    tmp_path: Path, command: str, said: str
) -> None:
    context = landing(tmp_path, {"app.js": command})
    found = refused(context)
    log = context.folder / rebuild_run.LOG
    assert found.code == "conflict"
    assert found.why.startswith(
        "the rebase onto origin/main stopped on these file(s): app.js; it was undone. "
        f"Lem ran `{command}` for the built file(s), "
    )
    assert said in found.why
    assert found.why.endswith(f"; its output is in {log}")
    assert log_of(context).startswith(f"$ {command}\n")
    # the worktree is as before the rebase: its files, and no untracked file the command made
    where = context.worktree
    assert context.git.pending(where).untracked == ()
    assert (where / "app.js").read_bytes() == FORM["app.js"]
    assert (where / "README.md").read_bytes() == FILES["README.md"]
    kept = context.last()
    assert kept.based is None
    assert kept.rebuilt == ()
    assert kept.resolution is not None
    assert kept.resolution.files == ("app.js",)


def test_a_command_past_its_time_limit_fails_the_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rebuild_run, "LIMIT", 1.0)
    context = landing(tmp_path, {"app.js": "sleep 60"})
    found = refused(context)
    assert "and stopped it at its time limit of 1 seconds" in found.why
    assert log_of(context) == "$ sleep 60\nstopped at 1 seconds\n"


def running(pid: int) -> bool:
    """Whether the process `pid` runs: the process table names it in a state other than a
    zombie's. A process of the group stopped at its limit may still be a zombie when `ran`
    returns: its parent, the group's shell, ended with it, so the system reaps it later, and
    `os.kill(pid, 0)` succeeds on a zombie (seen on macOS, 2026-11-30: 24 of 480 stops under
    load)."""
    found = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)],
        capture_output=True,
        text=True,
        check=False,
    )
    state = found.stdout.strip()
    return bool(state) and not state.startswith("Z")


def reaped(pid: int) -> bool:
    """Whether the process `pid` is gone within 10 s."""
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError, PermissionError:
            # PermissionError: the number went to a process of another user, so ours is gone.
            return True
        time.sleep(0.05)
    return False


def test_a_command_is_stopped_at_its_limit_with_its_whole_group(tmp_path: Path) -> None:
    child = tmp_path / "child"
    command = f"sleep 60 & echo $! > {child}; wait"
    log = tmp_path / rebuild_run.LOG
    found = rebuild_run.ran(command, tmp_path, log, 1.0)
    assert found.exit is None
    # the background child too: no process of the group runs when `ran` returns
    pid = int(child.read_text())
    assert not running(pid)
    assert reaped(pid)
    assert log.read_text() == f"$ {command}\nstopped at 1 seconds\n"
    ended = rebuild_run.ran("echo out; exit 3", tmp_path, log, 60)
    assert ended.exit == 3
    assert log.read_text().endswith("$ echo out; exit 3\nout\nexit 3\n")


def test_a_command_that_exits_and_leaves_a_child_running_ends_with_its_child(
    tmp_path: Path,
) -> None:
    child = tmp_path / "child"
    command = f"sleep 30 & echo $! > {child}"
    log = tmp_path / rebuild_run.LOG
    found = rebuild_run.ran(command, tmp_path, log, 60)
    assert found.exit == 0
    # the child would write into the worktree after Lem read what the rebuild changed
    pid = int(child.read_text())
    assert not running(pid)
    assert reaped(pid)
    assert log.read_text() == f"$ {command}\nexit 0\n"


# A `lem land base` stand-in: one command of a rebuild in the folder its first argument names.
LANDING = """
import sys
from pathlib import Path
from lem.app.landing import rebuild_run
where = Path(sys.argv[1])
rebuild_run.ran(sys.argv[2], where, where / rebuild_run.LOG, 60)
"""


def written(path: Path) -> str:
    """The text of `path` once a line is in it, within 10 s."""
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if path.exists() and path.read_text().endswith("\n"):
            return path.read_text()
        time.sleep(0.05)
    raise AssertionError(f"nothing written to {path} in 10 s")


@pytest.mark.parametrize(
    "sign", [signal.SIGTERM, signal.SIGINT], ids=["term", "interrupt"]
)
def test_a_stop_of_the_landing_during_a_command_ends_its_group_and_then_the_landing(
    tmp_path: Path, sign: signal.Signals
) -> None:
    child = tmp_path / "child"
    command = f"sleep 30 & echo $! > {child}; wait"
    argv = [sys.executable, "-I", "-B", "-c", LANDING, str(tmp_path), command]
    landing_run = subprocess.Popen(argv, stderr=subprocess.DEVNULL)
    pid = int(written(child))
    landing_run.send_signal(sign)
    # the landing ends as the signal says, and no process of the build is left behind it
    assert landing_run.wait(timeout=30) == -sign
    assert not running(pid)
    assert reaped(pid)
    log = (tmp_path / rebuild_run.LOG).read_text()
    # the shell may reap its `sleep` before the group's term ends it, and then notes that job in
    # the log; the term goes to the group whatever signal the landing got
    assert is_a_stop(log, command=command, child=pid, sign=sign), log


# The stand-in on a busy machine: the command's shell runs while `lem land base` is not yet back
# from its start, for 3 s.
SLOW_START = """
import time
from lem.kernel import procs
real = procs.start_group
def slow(*args, **kwargs):
    proc = real(*args, **kwargs)
    time.sleep(3)
    return proc
procs.start_group = slow
"""


def test_a_stop_while_the_command_starts_ends_its_group_once_it_is_known(
    tmp_path: Path,
) -> None:
    child = tmp_path / "child"
    command = f"sleep 30 & echo $! > {child}; wait"
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        SLOW_START + LANDING,
        str(tmp_path),
        command,
    ]
    landing_run = subprocess.Popen(argv, stderr=subprocess.DEVNULL)
    pid = int(written(child))
    landing_run.send_signal(signal.SIGTERM)
    # a raise inside the start would leave the group running, with nobody to stop it
    assert landing_run.wait(timeout=30) == -signal.SIGTERM
    assert not running(pid)
    assert reaped(pid)
    log = (tmp_path / rebuild_run.LOG).read_text()
    # the shell may reap its `sleep` before the term ends it, and then notes that job in the log
    kept = without_notice(log, child=pid, sign=signal.SIGTERM)
    assert kept == f"$ {command}\nstopped by signal {signal.SIGTERM.value}\n"


# The job notice of the red run of the case above, in the landing check of the task
# fewer-lem-commands (2026-12-05, macOS), with the signal named as this system names it.
NOTICE = (
    f"/bin/sh: line 1: 84160 {signal.strsignal(signal.SIGTERM)}          sleep 30\n"
)
STOPPED = "$ sleep 30 & echo $! > child; wait\nstopped by signal 15\n"


def test_the_shells_job_notice_of_the_stopped_sleep_is_taken_out_of_the_log() -> None:
    log = STOPPED.replace("\n", f"\n{NOTICE}", 1)
    assert without_notice(log, child=84160, sign=signal.SIGTERM) == STOPPED
    assert without_notice(STOPPED, child=84160, sign=signal.SIGTERM) == STOPPED


@pytest.mark.parametrize(
    "log",
    [
        # the notice of another process
        STOPPED.replace("\n", f"\n{NOTICE.replace('84160', '84161')}", 1),
        # the notice of another signal
        STOPPED.replace(
            "\n",
            f"\n{NOTICE.replace(str(signal.strsignal(signal.SIGTERM)), 'Killed: 9')}",
            1,
        ),
        # the notice after the stop's line
        f"{STOPPED}{NOTICE}",
        # another line of the shell
        STOPPED.replace("\n", "\n/bin/sh: line 1: wait: no such job\n", 1),
    ],
    ids=["another-process", "another-signal", "after-the-stop", "another-line"],
)
def test_each_other_line_stays_in_the_log(log: str) -> None:
    assert without_notice(log, child=84160, sign=signal.SIGTERM) == log


def test_a_go_on_git_refuses_keeps_nothing_and_drops_the_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = landing(tmp_path, {"app.js": BUILD})
    said = "a hook of git said no"
    monkeypatch.setattr(context.git, "go_on", lambda _: GitRefused(said=said))
    found = refused(context)
    assert found.code == "git-refused"
    assert found.why.endswith(f"git said: {said}")
    kept = context.last()
    assert (kept.based, kept.resolution, kept.rebuilt) == (None, None, ())


def test_a_stop_after_the_rebase_ended_takes_its_rebuilds_from_the_mark(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = landing(tmp_path, {"app.js": BUILD})
    _, after = base.rebased(context)
    # the process stops before the record: the next run reads the mark with its rebuild
    noted = context.written[-1]
    mark = (noted.landing or Landing()).based
    assert mark is not None
    monkeypatch.setattr(base.base_after, "recovered", lambda _: mark.tip)
    moved = world(base=context.world.base, tip=after.tip)
    again = dataclasses.replace(context, record=noted, world=moved)
    found = base.stayed(again)
    assert (found.before, found.rebuilt) == (mark.tip, after.rebuilt)
    based = base.recorded(again, found)
    assert based.rebuilt == after.rebuilt
    kept = context.last()
    assert kept.rebuilt == after.rebuilt
    assert kept.resolution is not None
    assert (kept.resolution.files, kept.resolution.after) == (("app.js",), after.tip)
    # with no rebase cut before its record, the mark of a recorded rebase names no rebuild
    monkeypatch.setattr(base.base_after, "recovered", lambda _: None)
    assert (
        base.stayed(dataclasses.replace(again, record=context.written[-1])).rebuilt
        == ()
    )
