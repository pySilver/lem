"""No test reaches the workspace of the checkout it runs in, and the store never reads or writes
the state of the Lem before: the two guards of `lem.store.guard`."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.records import MOMENT, noted, record
from fakes.repo import RealRepo
from fakes.trips import tripped
from lem.kernel import fence, files, folders, locks, logs
from lem.kernel.errors import Fault, Refusal
from lem.records.sessions import SessionLine
from lem.store import guard, owner, places, sessions, steps, tasks, workspace

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

ROOT = Path(__file__).resolve().parents[3]
CHECKOUT_STATE = (
    places.common_dir(
        next(
            above / ".git"
            for above in (ROOT, *ROOT.parents)
            if (above / ".git").exists()
        )
    ).parent
    / ".lem"
    / "state"
)


def listing(state: Path) -> list[str]:
    """Every path under `state`, for a look that no write happened."""
    return sorted(str(path.relative_to(state)) for path in state.rglob("*"))


def test_a_test_starts_in_a_folder_of_no_repository_under_its_own_root() -> None:
    root = Path(os.environ[fence.TEST_ROOT]).resolve()
    assert Path.cwd().resolve().is_relative_to(root)
    with pytest.raises(Refusal) as refused:
        places.workspace(Path.cwd())
    assert refused.value.code == "no-repository"
    ran = subprocess.run(
        [sys.executable, "-I", "-c", "import os; print(os.getcwd())"],
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    assert Path(ran.stdout.strip()).resolve().is_relative_to(root)


class StartsElsewhere(unittest.TestCase):
    def test_a_unittest_case_starts_under_the_root_too(self) -> None:
        root = Path(os.environ[fence.TEST_ROOT]).resolve()
        self.assertTrue(Path.cwd().resolve().is_relative_to(root))


def test_the_checkout_this_test_runs_in_is_no_workspace_of_a_test() -> None:
    with pytest.raises(Fault, match="outside its own folder"):
        places.workspace(ROOT)
    tripped(places.common_dir(ROOT / ".git").parent)


def test_a_store_write_outside_the_tests_root_is_a_fault() -> None:
    outside = Path(tempfile.mkdtemp(prefix="lem-outside-", dir="/tmp"))
    try:
        with pytest.raises(Fault, match="outside its own folder"):
            tasks.create(outside, record())
        tripped(outside)
        assert list(outside.iterdir()) == []
    finally:
        shutil.rmtree(outside)


@pytest.fixture
def outside() -> Iterator[Path]:
    """A folder outside the test's own root, which a link may name, removed after the case."""
    folder = Path(tempfile.mkdtemp(prefix="lem-outside-", dir="/tmp"))
    yield folder
    shutil.rmtree(folder)


def kernel_writer(name: str, path: Path) -> None:
    """Write `path` by the kernel's writer `name`."""
    if name == "held":
        with locks.held(path):
            return
    if name == "tried":
        with locks.tried(path):
            return
    writers = {
        "write_whole": files.write_whole,
        "publish": files.publish,
        "append_frame": files.append_frame,
    }
    writers[name](path, b"{}")


@pytest.mark.parametrize(
    "name", ["write_whole", "publish", "append_frame", "held", "tried"]
)
def test_a_kernel_writer_follows_no_link_out_of_the_tests_root(
    tmp_path: Path, outside: Path, name: str
) -> None:
    linked = tmp_path / "linked"
    linked.symlink_to(outside)
    with pytest.raises(Fault, match="outside its own folder"):
        kernel_writer(name, linked / "written")
    tripped(outside / "written")
    assert list(outside.iterdir()) == []


def marked_state(folder: Path) -> Path:
    """A state folder of this Lem, with its marker."""
    state = folder / "state"
    state.mkdir()
    (state / folders.MARKER).write_bytes(folders.FORM)
    return state


def test_a_new_task_follows_no_link_of_the_state_out_of_the_tests_root(
    tmp_path: Path, outside: Path
) -> None:
    state = marked_state(tmp_path)
    (state / "tasks").symlink_to(outside)
    with pytest.raises(Fault, match="outside its own folder"):
        tasks.create(state, record())
    tripped(outside / "fix-the-login")
    assert list(outside.iterdir()) == []


def test_a_step_lock_follows_no_link_of_a_task_out_of_the_tests_root(
    tmp_path: Path, outside: Path
) -> None:
    state = marked_state(tmp_path)
    (state / "tasks").mkdir()
    (state / "tasks" / "fix-the-login").symlink_to(outside)
    with (
        pytest.raises(Fault, match="outside its own folder"),
        steps.step(state, "fix-the-login", "base", MOMENT),
    ):
        pass
    tripped(outside / steps.LOCK)
    assert list(outside.iterdir()) == []


def test_the_shared_locks_follow_no_link_out_of_the_tests_root(
    tmp_path: Path, outside: Path
) -> None:
    state = marked_state(tmp_path)
    (state / "locks").symlink_to(outside)
    with pytest.raises(Fault, match="outside its own folder"):
        places.locks_folder(state)
    tripped(outside)


def test_the_ignore_file_follows_no_link_out_of_the_tests_root(
    tmp_path: Path, outside: Path
) -> None:
    state = marked_state(tmp_path)
    (state / ".gitignore").symlink_to(outside / "ignored")
    with pytest.raises(Fault, match="outside its own folder"):
        guard.writable(state)
    tripped(outside / "ignored")
    assert list(outside.iterdir()) == []


def test_a_command_with_no_folder_runs_in_the_tests_own_and_never_in_the_checkout() -> (
    None
):
    before = listing(CHECKOUT_STATE) if CHECKOUT_STATE.is_dir() else []
    ran = lem("task", "open", "x", "--ask", "a probe")
    assert ran.code != 0
    after = listing(CHECKOUT_STATE) if CHECKOUT_STATE.is_dir() else []
    assert after == before
    with pytest.raises(AssertionError, match="outside the test's own folder"):
        lem("task", "open", "x", "--ask", "a probe", cwd=ROOT)


def old_state(folder: Path) -> Path:
    """A state folder of Lem 0.3: its event log and a task folder with no task.json."""
    state = folder / ".lem" / "state"
    (state / "tasks" / "old-task").mkdir(parents=True)
    (state / ".gitignore").write_text("*\n")
    (state / "events.jsonl").write_text('{"event": "task.state", "task": "old-task"}\n')
    (state / "tasks" / "old-task" / "state.md").write_text(
        "2026-11-20T10:00Z queued: x\n"
    )
    return state


def snapshot(state: Path) -> dict[str, bytes]:
    """Every file under `state` with its bytes."""
    return {
        str(path.relative_to(state)): path.read_bytes()
        for path in state.rglob("*")
        if path.is_file()
    }


def acts(state: Path) -> list[tuple[str, Callable[[], object]]]:
    """Every read and write of the store, on `state`."""
    folder = state / "tasks" / "old-task"
    line = SessionLine(
        at=MOMENT, source="startup", claude="c", transcript="t", task="old-task"
    )

    def step() -> None:
        with steps.step(state, "old-task", "base", MOMENT):
            pass

    def waited() -> None:
        with steps.waited(state, "old-task", "drop", MOMENT):
            pass

    return [
        ("read", lambda: tasks.read(state, "old-task")),
        ("every", lambda: tasks.every(state)),
        ("create", lambda: tasks.create(state, record("new-task"))),
        ("update", lambda: tasks.update(state, "old-task", noted("x"), expect=1)),
        ("claim", lambda: workspace.claimed(state, lambda _every: record("new-task"))),
        ("step", step),
        ("drop", waited),
        ("append", lambda: sessions.append(folder, line)),
        ("sessions", lambda: sessions.read(folder)),
        ("state", lambda: places.state_of(state.parents[1])),
    ]


def test_the_state_of_the_lem_before_is_neither_read_nor_written(
    tmp_path: Path,
) -> None:
    state = old_state(tmp_path)
    before = snapshot(state)
    for name, act in acts(state):
        with pytest.raises(Refusal) as refused:
            act()
        assert refused.value.code == "old-state", name
        assert "holds the files of Lem 0.3" in refused.value.why
        assert "lem doctor" in refused.value.fix
    assert snapshot(state) == before
    assert sorted(path.name for path in state.rglob("*")) == sorted(
        [".gitignore", "events.jsonl", "tasks", "old-task", "state.md"]
    )


def test_a_workspace_with_the_state_of_the_lem_before_is_refused(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    old_state(repo.checkout)
    with pytest.raises(Refusal) as refused:
        places.workspace(repo.checkout)
    assert refused.value.code == "old-state"


@pytest.mark.parametrize("held", [(), (".gitignore",)], ids=["absent", "empty"])
def test_an_absent_or_empty_state_folder_gets_the_marker_with_the_first_task(
    tmp_path: Path, held: tuple[str, ...]
) -> None:
    state = tmp_path / "state"
    if held:
        state.mkdir()
        (state / ".gitignore").write_text("*\n")
    assert tasks.every(state) == ()
    assert not (state / folders.MARKER).exists()
    tasks.create(state, record())
    assert (state / folders.MARKER).read_bytes() == b'{"form": 1}\n'
    assert (state / ".gitignore").read_text() == "*\n"
    (state / "forge.json").write_text("{}")
    assert [found.task.slug for found in tasks.every(state)] == ["fix-the-login"]
    assert guard.form(state) == "new"


def old_home(folder: Path) -> Path:
    """A home folder of Lem 0.3: the owner's marks, the server's lock and log, its devices."""
    home = folder / "config" / "lem"
    home.mkdir(parents=True)
    (home / "owner.jsonl").write_text('{"event": "owner", "away": true}\n')
    (home / "serve.lock").write_text("")
    (home / "serve.log").write_text("started\n")
    (home / "push.json").write_text('{"devices": []}\n')
    (home / "workspaces.json").write_text('["/a/repo"]\n')
    return home


def test_a_home_of_the_lem_before_takes_no_write(tmp_path: Path) -> None:
    home = old_home(tmp_path)
    environ = {"XDG_CONFIG_HOME": str(home.parent)}
    before = snapshot(home)
    for name, act in (
        ("home", lambda: folders.home_for_writing(environ)),
        ("owner", lambda: owner.change(home, "away", MOMENT, away=True)),
    ):
        with pytest.raises(Refusal) as refused:
            act()
        assert refused.value.code == "old-state", name
        assert "Lem's home folder" in refused.value.why
        assert "lem doctor" in refused.value.fix
    failed = logs.logged(Fault("broke"), ["task", "show"], environ)
    assert failed.log.startswith("standard error: the log could not be written")
    assert snapshot(home) == before
    assert sorted(path.name for path in home.iterdir()) == [
        "owner.jsonl",
        "push.json",
        "serve.lock",
        "serve.log",
        "workspaces.json",
    ]


def test_an_absent_home_gets_the_marker_with_the_first_write_and_then_works(
    tmp_path: Path,
) -> None:
    environ = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    home = folders.home_for_writing(environ)
    assert home == tmp_path / "config" / "lem"
    assert (home / folders.MARKER).read_bytes() == b'{"form": 1}\n'
    (home / "serve.json").write_text("{}")
    assert folders.home_for_writing(environ) == home
    assert owner.change(home, "away", MOMENT, away=True).away
    assert logs.logged(Fault("broke"), ["x"], environ).log == str(home / "lem.log")
