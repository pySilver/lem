"""The whole wipe of an old ended task stopped half way (criterion 3 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 2): the folder leaves
`tasks/` in one rename, so a run stopped after the rename, or after the removal of the log lines,
leaves no task that reads as damaged, and the next run finishes the folder from its name; a line
of a new task of the same slug, written after the rename, stays. A reader that lists `tasks/`
before the rename and reads after it finds no task there, never a damaged one. The run is
`app/retention/run.py:pruned`; a stop is a log that cannot be read, or a delete that raises."""

import shutil
from contextlib import suppress
from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.retention.run import pruned
from lem.records.counted import Settled
from lem.store import count, survey, task_file, tasks
from unit.store.test_prune import (
    KEEP,
    NOW,
    OLD,
    aged,
    landed,
    logged,
    logged_tasks,
    state_of,
    written,
)

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.records.record import Record

LIVE = "export-notes"
MERGE_LINE = "merge-line.jsonl"
# A line of a new task of the slug, which opened after the rename of the old one.
LATER = NOW + timedelta(seconds=1)


def readers_see(state: Path) -> tuple[list[str], list[str], tuple[str, ...]]:
    """What the readers of `tasks/` find: the slugs `tasks.every` gives, and the slugs of the
    board's survey that read and that do not."""
    every = [one.task.slug for one in tasks.every(state)]
    found = survey.records(state)
    return every, [one.task.slug for one in found.readable], found.unread


def moved_out(state: Path) -> list[str]:
    """The names of the folders that a run left in `gone/`."""
    folder = state / "gone"
    return sorted(one.name for one in folder.iterdir()) if folder.is_dir() else []


def old_task(state: Path) -> None:
    """The live task, and `old-fix` landed long ago with a line in `settled.jsonl`, all dated
    long before the run."""
    tasks.create(state, record(LIVE, status="building"))
    landed(state, OLD)
    written(state / "tasks" / OLD / "criteria.md", "the criteria\n")
    logged(state, OLD)


def run(state: Path) -> None:
    """`lem prune` with KEEP days at NOW."""
    pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)


def test_a_run_stopped_after_the_rename_leaves_no_damaged_task_and_the_next_one_finishes(
    tmp_path: Path,
) -> None:
    state = state_of(tmp_path)
    old_task(state)
    (state / MERGE_LINE).unlink()
    (state / MERGE_LINE).mkdir()
    aged(state)

    with suppress(IsADirectoryError):
        run(state)

    assert not (state / "tasks" / OLD).exists()
    assert readers_see(state) == ([LIVE], [LIVE], ())
    (stopped,) = moved_out(state)
    assert stopped.startswith(f"{OLD}@")
    (state / MERGE_LINE).rmdir()
    logged(state, OLD)
    newer = Settled(at=LATER, task=OLD, by="lead", what="w", chose="c", why="y")
    count.appended(state, (newer,))

    run(state)

    assert moved_out(state) == []
    assert logged_tasks(state) == {"settled.jsonl": [OLD], MERGE_LINE: []}
    assert readers_see(state) == ([LIVE], [LIVE], ())


def test_a_run_stopped_after_the_logs_leaves_no_damaged_task_and_the_next_one_finishes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = state_of(tmp_path)
    old_task(state)
    aged(state)

    def stopped(*_: object, **__: object) -> None:
        raise OSError("the delete stopped")

    with monkeypatch.context() as patched:
        patched.setattr(shutil, "rmtree", stopped)
        with suppress(OSError):
            run(state)

    assert not (state / "tasks" / OLD).exists()
    assert readers_see(state) == ([LIVE], [LIVE], ())
    assert logged_tasks(state) == {"settled.jsonl": [], MERGE_LINE: []}
    (left,) = moved_out(state)
    assert left.startswith(f"{OLD}@")

    run(state)

    assert moved_out(state) == []
    assert readers_see(state) == ([LIVE], [LIVE], ())


def test_a_folder_renamed_out_between_the_list_and_the_read_is_no_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = state_of(tmp_path)
    old_task(state)
    real = task_file.paths
    stamps = iter(("20261111T000000Z", "20261111T000001Z"))

    def listed_then_moved(at: Path) -> list[Path]:
        found = real(at)
        folder = at / "tasks" / OLD
        if folder.is_dir():
            (at / "gone").mkdir(exist_ok=True)
            folder.rename(at / "gone" / f"{OLD}@{next(stamps)}")
        return found

    monkeypatch.setattr(task_file, "paths", listed_then_moved)

    every: tuple[Record, ...] = tasks.every(state)

    assert [one.task.slug for one in every] == [LIVE]
    monkeypatch.setattr(task_file, "paths", real)
    tasks.create(state, record(OLD, status="landed"))
    monkeypatch.setattr(task_file, "paths", listed_then_moved)
    found = survey.records(state)
    assert ([one.task.slug for one in found.readable], found.unread) == ([LIVE], ())
