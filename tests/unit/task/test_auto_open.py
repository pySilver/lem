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

from fakes.command import lem
from lem.app.sessions import first_line as other_session
from lem.app.tasks import listing
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.kernel.errors import Refusal
from lem.model.asks import place
from lem.model.owner import alone
from lem.model.task import first_line, first_steps
from lem.records.task import Shape
from lem.store import places
from unit.task.spaces import read, refusal, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task, Then
    from lem.store.places import Workspace

SLUG = "export-notes-in-order"
WORDS = "the export keeps the notes in their order"
INTERVIEW = "an interview here now, then acceptance criteria for your yes"
# The words of the first line of a task that runs without the owner (`model/task/first_without.py`).
AUTONOMOUS = "It runs without you to its pull request, and its merge is yours."
WITHOUT_HIM = (
    "a lead writes acceptance criteria, the personas read them, and nothing asks you."
)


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


def test_the_key_opens_a_task_without_the_owner_and_show_says_it(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    ran = lem("task", "open", SLUG, "--ask", WORDS, "--auto", cwd=where.checkout)
    assert result(ran)["status"] == "shaping"
    task = read(where, SLUG).task
    assert (task.autonomous, task.mode, task.mode_since) == (True, "alone", task.opened)
    assert alone.alone(task).alone
    shown = result(lem("task", "show", SLUG, cwd=where.checkout))
    assert shown["autonomous"] is True
    assert {"alone", "alone_by", "criteria_his"}.isdisjoint(shown)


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


def test_a_nights_open_writes_the_same_way_as_the_key(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    task = opened(where, night="2026-12-07")
    assert (task.autonomous, task.mode, task.mode_since) == (True, "alone", task.opened)
    assert alone.night_path(task)


@pytest.mark.parametrize(
    "flags", [("--auto",), ("--night", "2026-12-07")], ids=["auto", "night"]
)
def test_an_autonomous_open_with_a_stop_at_the_plan_is_refused(
    tmp_path: Path,
    flags: tuple[str, ...],
) -> None:
    where = workspace(tmp_path)
    ran = lem(
        "task",
        "open",
        SLUG,
        "--ask",
        WORDS,
        *flags,
        "--plan-only",
        cwd=where.checkout,
    )
    refused = refusal(ran)
    assert refused["code"] == "auto-plan-only"
    assert flags[0] in refused["fix"]
    assert "--plan-only" in refused["fix"]
    assert not (places.task_folder(where.state, SLUG) / "task.json").exists()


def test_a_retry_asks_the_way_its_open_wrote(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    opened(where, auto=True)
    again = opening.opened(where.checkout, Asked(slug=SLUG, ask=WORDS, auto=True))
    assert again.made is False
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug=SLUG, ask=WORDS))
    assert refused.value.code == "task-way"
    assert f"/lem drop {SLUG}" in refused.value.fix
    assert read(where, SLUG).task.autonomous is True


def test_a_retry_with_the_key_of_a_task_that_runs_with_the_owner_is_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug=SLUG, ask=WORDS, auto=True))
    assert refused.value.code == "task-way"
    assert read(where, SLUG).task.autonomous is False


def test_a_nights_identical_retry_passes(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    opened(where, night="2026-12-07")
    again = opening.opened(
        where.checkout, Asked(slug=SLUG, ask=WORDS, night="2026-12-07")
    )
    assert again.made is False
    assert read(where, SLUG).task.autonomous is True


@pytest.mark.parametrize("then", ["interview", "lead"])
def test_the_standard_track_without_the_owner_names_no_interview_and_no_yes(
    tmp_path: Path, then: Then
) -> None:
    where = workspace(tmp_path)
    task = shaped(opened(where, auto=True), then)
    line = said(task)
    assert f"Standard track: {WITHOUT_HIM}" in line
    assert line.endswith(f"{AUTONOMOUS} Wrong read? /lem be-careful.")
    assert "interview" not in line
    assert "your yes" not in line


def test_the_fast_track_without_the_owner_runs_to_a_pull_request_whose_merge_is_his(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    task = shaped(opened(where, auto=True), "fast", track="small")
    line = said(task)
    assert first_steps.FAST_STEPS in line
    assert AUTONOMOUS in line
    assert "Nothing waits for you." not in line


def test_another_session_says_that_the_task_runs_without_the_owner(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    task = shaped(opened(where, auto=True), "interview")
    line = other_session.line_of(task)
    assert line == (
        f'{SLUG} · feat: "{WORDS}". Standard track: his words. {AUTONOMOUS}'
    )
    with_him = shaped(replace(task, autonomous=False, mode="with-owner"), "interview")
    assert AUTONOMOUS not in other_session.line_of(with_him)


def test_a_task_the_key_opened_holds_no_talk_with_the_owner(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    keyed = opened(where, auto=True)
    assert alone.alone(keyed).alone
    assert not place.talk_on(keyed, "interview")
    with_him = replace(keyed, autonomous=False, mode="with-owner", mode_since=None)
    assert place.talk_on(with_him, "interview")
