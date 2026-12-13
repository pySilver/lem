"""`lem prune` over a state folder (`store/retention/run.py:pruned`, the store's part of the run
that the command and the server's hourly run take through `app/retention/run.py`), one row of the table for each rule: a live task keeps its files, an old
ended task keeps its small record with its journal folded, and a second run changes nothing
(C089); a state folder that is a link is refused, and a link to a path outside the state folder
stays with its target (C090); a live task's `experts/` and its dated panel folders stay, while an
old ended task's panel goes (C091); and a task whose record this Lem cannot read, or may not
write, counts as live, so its panel stays. The file times are set by the case, and no case
waits."""

import os
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.kernel.errors import Refusal
from lem.records.journal.task import StateNoted, Summary
from lem.store import guard, tasks
from lem.store.retention.run import pruned

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

LIVE = "export-notes"
ENDED = "gift-note"
# The run's moment and its days: every file of the case is dated MOMENT, 11 days before the
# cutoff, so only the rule of a row keeps one.
NOW = MOMENT + timedelta(days=41)
KEEP = 30
SMALL = ("task.json", "task.lock", "task.md")
DAY = "2026-10-01"


def state_of(tmp_path: Path) -> Path:
    """A state folder of this Lem's form, with no task."""
    found = tmp_path / "checkout" / ".lem" / "state"
    found.mkdir(parents=True)
    (found / ".gitignore").write_text("*\n")
    return found


def aged(path: Path) -> None:
    """Date `path` and everything in it MOMENT, with no link followed."""
    moment = MOMENT.timestamp()
    for at, inner, names in os.walk(path, topdown=False):
        for name in (*inner, *names):
            os.utime(Path(at) / name, (moment, moment), follow_symlinks=False)
    os.utime(path, (moment, moment), follow_symlinks=False)


def written(path: Path, text: str) -> Path:
    """Write `text` to `path`, its folders made."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def live(state: Path, slug: str = LIVE) -> Record:
    """Task `slug` in building, with its request, a handoff and a question to its experts."""
    made = tasks.create(state, record(slug, status="building", since=MOMENT))
    folder = state / "tasks" / slug
    written(folder / "task.md", "export the notes\n")
    written(folder / "handoff.md", "the handoff\n")
    written(folder / "experts" / f"{DAY}-101500-which-format" / "brief.md", "brief\n")
    return made


def landed(state: Path, slug: str = ENDED) -> Record:
    """Task `slug`, landed at MOMENT with a journal of three entries, and a file beside its
    small record."""
    journal = (
        StateNoted(at=MOMENT, status="building", line="one builder"),
        StateNoted(at=MOMENT, status="open", line="proposed"),
        StateNoted(at=MOMENT, status="landed", line="the pull request is merged"),
    )
    made = record(slug, status="landed", since=MOMENT)
    found = tasks.create(state, replace(made, journal=journal))
    folder = state / "tasks" / slug
    written(folder / "task.md", "add a gift note\n")
    written(folder / "handoff.md", "the handoff\n")
    return found


def panel(state: Path, name: str) -> Path:
    """The panel folder `panels/NAME`, as `lem cast run-dir` makes it, with one answer."""
    folder = state / "panels" / name
    written(folder / "answers.md", "the panel's answers\n")
    return folder


def tree_of(top: Path) -> dict[str, bytes | str]:
    """Each file and link under `top`, by its path: a file's bytes, a link's target."""
    found: dict[str, bytes | str] = {}
    for at, inner, names in os.walk(top):
        for name in (*inner, *names):
            path = Path(at) / name
            shown = path.relative_to(top).as_posix()
            if path.is_symlink():
                found[shown] = str(path.readlink())
            elif path.is_file():
                found[shown] = path.read_bytes()
    return found


def run(state: Path) -> None:
    """`lem prune` with KEEP days at NOW."""
    aged(state)
    pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)


def row_c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing(
    tmp_path: Path,
) -> None:
    state = state_of(tmp_path)
    live(state)
    landed(state)
    aged(state)
    before = tree_of(state / "tasks" / LIVE)

    first = pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)

    assert tree_of(state / "tasks" / LIVE) == before
    assert sorted(tree_of(state / "tasks" / ENDED)) == sorted(SMALL)
    (summary,) = tasks.read(state, ENDED).journal
    assert isinstance(summary, Summary)
    assert summary.statuses == ("building", "open", "landed")
    assert (first.open, first.old) == (1, 1)
    assert [(one.task, one.files) for one in first.tasks] == [(ENDED, ("handoff.md",))]
    after = tree_of(state)

    second = pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)

    assert tree_of(state) == after
    assert (second.tasks, second.summarized, second.folders) == ((), (), ())


def row_c090_a_state_folder_that_is_a_link_is_refused_and_its_target_stays(
    tmp_path: Path,
) -> None:
    state = state_of(tmp_path)
    landed(state)
    panel(state, f"{DAY}-old-question")
    aged(state)
    before = tree_of(state)
    link = tmp_path / "state-link"
    link.symlink_to(state)

    with pytest.raises(Refusal) as refused:
        pruned(link, KEEP, ".lem/settings.toml", NOW, dry=False)

    assert refused.value.code == "state-link"
    assert tree_of(state) == before


def row_c090_a_link_to_a_path_outside_the_state_folder_stays_with_its_target(
    tmp_path: Path,
) -> None:
    state = state_of(tmp_path)
    landed(state)
    outside = written(tmp_path / "outside" / "notes.md", "the developer's notes\n")
    outer_panel = panel(tmp_path / "outside", f"{DAY}-elsewhere")
    (state / "tasks" / ENDED / "notes.md").symlink_to(outside)
    (state / "panels").mkdir()
    (state / "panels" / f"{DAY}-elsewhere").symlink_to(outer_panel)
    aged(tmp_path)
    before = tree_of(tmp_path / "outside")

    swept = pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)

    assert tree_of(tmp_path / "outside") == before
    assert (state / "tasks" / ENDED / "notes.md").is_symlink()
    assert (state / "panels" / f"{DAY}-elsewhere").is_symlink()
    skipped = {one.path for one in swept.skipped}
    assert {f"tasks/{ENDED}/notes.md", f"panels/{DAY}-elsewhere"} <= skipped


def row_c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes(
    tmp_path: Path,
) -> None:
    state = state_of(tmp_path)
    live(state)
    landed(state)
    panel(state, f"{DAY}-{LIVE}")
    panel(state, f"2026-10-02-{LIVE}-second")
    panel(state, f"{DAY}-{ENDED}")
    aged(state)
    kept = tree_of(state / "tasks" / LIVE)

    run(state)

    assert tree_of(state / "tasks" / LIVE) == kept
    assert sorted(one.name for one in (state / "panels").iterdir()) == [
        f"{DAY}-{LIVE}",
        f"2026-10-02-{LIVE}-second",
    ]


def row_c091_an_ended_task_of_a_newer_release_keeps_its_panel(tmp_path: Path) -> None:
    state = state_of(tmp_path)
    made = record(LIVE, status="landed", since=MOMENT)
    tasks.create(state, replace(made, release="99.0.0"))
    panel(state, f"{DAY}-{LIVE}")

    run(state)

    assert (state / "panels" / f"{DAY}-{LIVE}" / "answers.md").is_file()


def row_c091_a_task_whose_record_does_not_read_keeps_its_panel(tmp_path: Path) -> None:
    state = state_of(tmp_path)
    landed(state, LIVE)
    (state / "tasks" / LIVE / "task.json").write_text("not a record\n")
    panel(state, f"{DAY}-{LIVE}")

    run(state)

    assert (state / "panels" / f"{DAY}-{LIVE}" / "answers.md").is_file()


ROWS: tuple[Callable[[Path], None], ...] = (
    row_c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing,
    row_c090_a_state_folder_that_is_a_link_is_refused_and_its_target_stays,
    row_c090_a_link_to_a_path_outside_the_state_folder_stays_with_its_target,
    row_c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes,
    row_c091_an_ended_task_of_a_newer_release_keeps_its_panel,
    row_c091_a_task_whose_record_does_not_read_keeps_its_panel,
)


@pytest.mark.parametrize(
    "row", ROWS, ids=[one.__name__.removeprefix("row_") for one in ROWS]
)
def test_prune(row: Callable[[Path], None], tmp_path: Path) -> None:
    row(tmp_path)


@pytest.mark.parametrize(
    "link_at", ("tasks", f"tasks/{LIVE}", f"tasks/{LIVE}/task.json")
)
def test_prune_keeps_panels_when_the_task_record_is_behind_a_link(
    link_at: str, tmp_path: Path
) -> None:
    state = state_of(tmp_path)
    guard.writable(state)
    outside = tmp_path / "outside"
    landed(outside, LIVE)
    link = state / link_at
    link.parent.mkdir(parents=True, exist_ok=True)
    link.symlink_to(outside / link_at)
    kept = panel(state, f"{DAY}-{LIVE}")
    unrelated = panel(state, f"{DAY}-another-task")
    expert = written(
        state / "experts" / f"{DAY}-101500-which-format" / "brief.md", "brief\n"
    )
    aged(tmp_path)
    before = tree_of(outside)

    swept = pruned(state, KEEP, ".lem/settings.toml", NOW, dry=False)

    assert (kept / "answers.md").is_file()
    assert unrelated.exists() == (link_at == "tasks")
    assert not expert.exists()
    assert link.is_symlink()
    assert link_at in {one.path for one in swept.skipped}
    assert tree_of(outside) == before
