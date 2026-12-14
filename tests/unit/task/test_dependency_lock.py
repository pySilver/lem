"""The writers of a dependency under the workspace lock (task 3 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, criterion 3): `lem task read`
with `--after` and the red-base hold read the task they name and write the record that names it
under the workspace lock, which the hourly prune holds over its last check of a live step and the
rename of an old task's folder. So either the prune moved the named task out first, and the
writer is refused, or the writer wrote first, and the rule of a live step on the records it wrote
keeps the named task. A recording fake of the lock (`locks.held`, the workspace's lock alone), of
the read of the named task and of the record's write gives the order of the two sides."""

from contextlib import contextmanager
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from lem.app.tasks import red_base, shape
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.model.task.read import Queue
from lem.records.task import Shape
from lem.store import task_file, tasks
from lem.store import workspace as claim
from unit.task.spaces import made, read, refusal, workspace

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable
    from io import TextIOWrapper
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace
    from lem.store.tasks import Change

OLD = "old-fix"
WAITING = "next-step"
REPAIR = "fix-base"
HELD = "slow-page"
SHAPE = Shape(type="fix", why="the total is wrong", track="small")
ENTER = f"enter {claim.LOCK}"
EXIT = f"exit {claim.LOCK}"


def lock_recorded(monkeypatch: pytest.MonkeyPatch, seen: list[str]) -> None:
    """Each take and release of the workspace lock goes into `seen`."""
    real = locks.held

    @contextmanager
    def held(path: Path) -> Generator[TextIOWrapper]:
        ours = path.name == claim.LOCK
        if ours:
            seen.append(ENTER)
        with real(path) as stream:
            yield stream
        if ours:
            seen.append(EXIT)

    monkeypatch.setattr(locks, "held", held)


def write_recorded(monkeypatch: pytest.MonkeyPatch, seen: list[str]) -> None:
    """Each write of a task's record goes into `seen`."""
    real = tasks.update

    def update(state: Path, slug: str, change: Change, expect: int) -> Record:
        seen.append(f"write {slug}")
        return real(state, slug, change, expect)

    monkeypatch.setattr(tasks, "update", update)


def named_recorded(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The order of the lock, of each read of a task by its name (`task_file.named`, the
    read's check) and of each write."""
    seen: list[str] = []
    real = task_file.named

    def named(state: Path, slugs: Iterable[str]) -> tuple[Record, ...]:
        listed = tuple(slugs)
        seen.extend(f"read {slug}" for slug in listed)
        return real(state, listed)

    monkeypatch.setattr(task_file, "named", named)
    lock_recorded(monkeypatch, seen)
    write_recorded(monkeypatch, seen)
    return seen


def read_recorded(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The order of the lock, of each read of one task (`tasks.read`, the hold's read of the
    repair) and of each write."""
    seen: list[str] = []
    real = tasks.read

    def read_one(state: Path, slug: str) -> Record:
        seen.append(f"read {slug}")
        return real(state, slug)

    monkeypatch.setattr(tasks, "read", read_one)
    lock_recorded(monkeypatch, seen)
    write_recorded(monkeypatch, seen)
    return seen


def order_of(seen: list[str], named: str, written: str) -> list[str]:
    """The lock's takes, the reads of `named` and the writes of `written` in `seen`, each
    repeat in a row once."""
    kept = {ENTER, EXIT, f"read {named}", f"write {written}"}
    found: list[str] = []
    for one in seen:
        if one in kept and (not found or found[-1] != one):
            found.append(one)
    return found


def needs(where: Workspace, slug: str) -> str | None:
    """Why a live step needs the old task `slug` on the records as they are now (task 1's
    rule, with no worktree)."""
    from lem.model.retention import needed

    return needed.why(read(where, slug), tasks.every(where.state), worktree=None)


def gone(where: Workspace, slug: str) -> None:
    """The folder of `slug` moved out of `tasks/`, as the prune's rename moves it."""
    folder = where.state / "tasks" / slug
    folder.rename(where.state / f"{slug}-moved-out")


def test_a_read_after_a_task_holds_the_workspace_lock_over_its_read_and_its_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = workspace(tmp_path)
    made(where, WAITING, status="shaping")
    made(where, OLD, status="landed")
    gone(where, OLD)
    words = ("--type", "fix", "--why", "the total is wrong", "--track", "small")
    ran = lem("task", "read", WAITING, *words, "--after", OLD, cwd=tmp_path)
    assert refusal(ran)["code"] == "after"
    assert read(where, WAITING).task.after == ()
    made(where, OLD, status="landed")
    seen = named_recorded(monkeypatch)

    shape.shaped(where.checkout, WAITING, SHAPE, Queue(after=(OLD,)))

    assert order_of(seen, OLD, WAITING) == [
        ENTER,
        f"read {OLD}",
        f"write {WAITING}",
        EXIT,
    ]
    monkeypatch.undo()
    why = needs(where, OLD)
    assert why is not None
    assert WAITING in why


def test_a_red_base_hold_holds_the_workspace_lock_over_its_read_and_its_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    where = workspace(tmp_path)
    made(where, HELD, status="landing")
    made(where, REPAIR, status="landed")
    gone(where, REPAIR)
    with pytest.raises(Refusal) as refused:
        red_base.run(where.checkout, HELD, REPAIR)
    assert refused.value.code == "no-task"
    assert read(where, HELD).task.hold is None
    made(where, REPAIR, status="landed")
    seen = read_recorded(monkeypatch)

    red_base.run(where.checkout, HELD, REPAIR)

    assert order_of(seen, REPAIR, HELD) == [
        ENTER,
        f"read {REPAIR}",
        f"write {HELD}",
        EXIT,
    ]
    monkeypatch.undo()
    why = needs(where, REPAIR)
    assert why is not None
    assert HELD in why
