"""What a page reads of a task's folder (`views/previews.py`): every file of the task it opens;
of any other task, only the fast track's criterion that its row of Waits for you shows, and
nothing else."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from fixtures.board.shown import VIEWER
from lem.board.views import previews
from lem.board.views.world import Seen
from lem.records.holds import OwnerHold
from lem.records.task import Shape

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer

FAST = Shape(type="fix", why="a fix", track="small", someone_else=True)
HELD = OwnerHold(on="criteria", line="approve the criterion", since=MOMENT)


def read(folder: Path, viewer: Viewer) -> Seen:
    """The fast task `asked` that waits for its criterion, as the page of `viewer` reads it."""
    where = folder / "asked"
    (where / "media").mkdir(parents=True)
    for name in ("criteria.md", "task.md", "media/shot.png"):
        (where / name).write_text(f"the {name}", encoding="utf-8")
    seen = Seen(record=record("asked", shape=FAST, hold=HELD))
    return previews.read(seen, viewer, where, folder / "worktree")


def test_a_row_of_waits_for_you_reads_the_criterion_alone(tmp_path: Path) -> None:
    viewer = replace(VIEWER, view="waits")
    seen = read(tmp_path, viewer)
    assert seen.files == ("criteria.md",)
    assert seen.text("criteria.md") == "the criteria.md"


def test_the_tasks_view_reads_nothing_of_a_task_it_does_not_open(
    tmp_path: Path,
) -> None:
    seen = read(tmp_path, VIEWER)
    assert (seen.files, seen.stats, seen.prose) == ((), (), ())


def test_the_panel_of_the_task_lists_its_whole_folder(tmp_path: Path) -> None:
    seen = read(tmp_path, replace(VIEWER, task="asked", tab="overview"))
    assert seen.files == ("criteria.md", "media/shot.png", "task.md")
    assert [stat.size for stat in seen.stats] == [15, 18, 11]
    assert seen.text("task.md") == "the task.md"
