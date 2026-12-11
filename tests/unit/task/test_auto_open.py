"""`lem task open --auto`: the way a task runs, chosen once at its open and read from its record
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1; criteria 1 and 2):
only the exact key opens a task without the owner, a task opened from other words runs with him
and says so in its first line, a retry asks the way its open wrote, and `--auto` with
`--plan-only` is refused. Each case reaches the change through a name the base commit has
too, so that it starts there and fails: the first line's words are written out here, and the two
facts of `model/owner/way.py` for a task the key or a night opened are in
`tests/unit/owner/test_way.py`."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.tasks import listing
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.kernel.errors import Refusal
from lem.model.owner import alone
from lem.model.task import first_line, first_steps
from lem.records.task import Shape
from unit.task.spaces import read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task, Then
    from lem.store.places import Workspace

SLUG = "export-notes-in-order"
WORDS = "the export keeps the notes in their order"
INTERVIEW = "an interview here now, then acceptance criteria for your yes"
# The words of the first line of a task that runs without the owner (`model/task/first_without.py`).
AUTONOMOUS = "It runs without you to its pull request, and its merge is yours."


def opened(where: Workspace, ask: str = WORDS, **words: object) -> Task:
    """Open the task with `words` over the owner's ask; its record."""
    asked = msgspec.convert({"slug": SLUG, "ask": ask, **words}, Asked)
    opening.opened(where.checkout, asked)
    return read(where, SLUG).task


def shaped(task: Task, then: Then, track: str = "full") -> Task:
    """The task after its read, which names its path."""
    shape = msgspec.convert({"type": "feat", "why": "his words", "track": track}, Shape)
    return replace(task, shape=replace(shape, then=then))


def said(task: Task) -> str:
    """The task's first line in its own session."""
    line = first_line.line_of(task, first_line.Read())
    assert line is not None
    return first_line.composed(line, None)


@pytest.mark.parametrize(
    "ask",
    [
        "go alone on this: the export keeps the notes in their order",
        "the export keeps the notes in their order, autonomous please",
        "document the --auto option in the export guide",
    ],
)
def test_other_words_open_a_task_with_the_owner_that_says_so(
    tmp_path: Path, ask: str
) -> None:
    where = workspace(tmp_path)
    task = opened(where, ask)
    assert (task.autonomous, task.mode, task.mode_since) == (False, "with-owner", None)
    assert not alone.alone(task).alone
    assert listing.shown(where.checkout, SLUG).autonomous is False
    assert INTERVIEW in said(shaped(task, "interview"))


def test_a_retry_with_the_key_of_a_task_that_runs_with_the_owner_is_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug=SLUG, ask=WORDS, auto=True))
    assert refused.value.code == "task-way"
    assert read(where, SLUG).task.autonomous is False


def test_the_fast_track_without_the_owner_runs_to_a_pull_request_whose_merge_is_his(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    task = shaped(opened(where, auto=True), "fast", track="small")
    line = said(task)
    assert first_steps.FAST_STEPS in line
    assert AUTONOMOUS in line
    assert "Nothing waits for you." not in line
