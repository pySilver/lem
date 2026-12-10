"""The read records the owner's answers of the first questions of an interview
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, task 3; criteria 2, 3 and 5):
`--plan-only` sets the stop after the plan and `--build` clears it, a read with neither keeps the
stop the record holds, a task that runs without him is refused the stop, and a read again with no
`--careful` takes the careful topics off."""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from lem.app.tasks import shape as shaping
from lem.kernel.errors import Refusal
from lem.model.task.read import Queue
from lem.records.task import Shape
from unit.task.spaces import made, read, refusal, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "gift-note-in-export"
WORDS = "the export keeps the gift notes in their order"
STANDARD = Shape(type="feat", why="his words", track="full", then="interview")
CAREFUL = Shape(
    type="feat",
    why="his words",
    track="full",
    then="interview",
    careful=("how a customer is charged",),
)


def shaping_task(where: Workspace, **fields: object) -> None:
    """The task in its shape, with `fields` over it."""
    made(where, SLUG, ask=WORDS, status="shaping", **fields)


def shaped(where: Workspace, *, stop: bool | None, shape: Shape = STANDARD) -> Record:
    """The read of the task, with the owner's answer `stop` to the stop after the plan."""
    return shaping.shaped(where.checkout, SLUG, shape, Queue(stop=stop))


@pytest.mark.parametrize(
    ("before", "stop", "after"),
    [
        (False, True, True),
        (True, False, False),
        (True, None, True),
        (False, None, False),
    ],
    ids=[
        "plan-only sets the stop",
        "build clears the stop of his ask",
        "a read with neither keeps his stop",
        "a read with neither keeps the build",
    ],
)
def test_the_read_records_his_answer_to_the_stop_after_the_plan(
    tmp_path: Path, *, before: bool, stop: bool | None, after: bool
) -> None:
    where = workspace(tmp_path)
    shaping_task(where, plan_only=before, plan_only_word=before)
    task = shaped(where, stop=stop).task
    assert task.plan_only is after
    assert read(where, SLUG).task.plan_only is after
    if stop is False:
        assert task.plan_only_word is False


def test_the_first_line_says_the_stop_he_chose(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    shaping_task(where)
    shape = shaped(where, stop=True).task.shape
    assert shape is not None
    assert shape.first_line is not None
    assert "stops for you to read it" in shape.first_line


def test_a_task_that_runs_without_the_owner_is_refused_the_stop(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    shaping_task(where, autonomous=True, mode="alone")
    with pytest.raises(Refusal) as refused:
        shaped(where, stop=True)
    assert refused.value.code == "auto-plan-only"
    assert f"lem decisions log {SLUG} --by lem" in refused.value.fix
    assert read(where, SLUG).task.plan_only is False
    assert shaped(where, stop=None).task.plan_only is False


def test_the_command_takes_plan_only_or_build(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    shaping_task(where, autonomous=True, mode="alone")
    words = ("task", "read", SLUG, "--type", "feat", "--why", "his words")
    track = ("--track", "full", "--then", "interview")
    ran = lem(*words, *track, "--plan-only", cwd=where.checkout)
    assert refusal(ran)["code"] == "auto-plan-only"
    ran = lem(*words, *track, "--build", cwd=where.checkout)
    assert ran.code == 0, ran
    assert read(where, SLUG).task.plan_only is False


def test_a_read_again_with_no_careful_takes_the_careful_topics_off(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    shaping_task(where)
    first = shaped(where, stop=None, shape=CAREFUL).task.shape
    assert first is not None
    assert first.careful == CAREFUL.careful
    again = shaped(where, stop=None).task.shape
    assert again is not None
    assert again.careful == ()
    assert "Careful:" not in (again.first_line or "")
