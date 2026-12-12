"""`lem task read`, `lem task may-start` and `lem task start`: the read's shape, its queue behind
another task, his order in his words and its wait, and his "start SLUG now"."""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.records import MOMENT
from lem.app.criteria import mode
from lem.app.tasks import shape, start
from lem.kernel.errors import Refusal
from lem.model.task.read import ORDER_WAIT, Queue
from lem.records.holds import OwnerHold, Parked
from lem.records.task import Shape
from lem.store import places
from unit.task.spaces import made, read, refusal, result, said, workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.task import Status
    from lem.store.places import Workspace

SLUG = "gift-note"
SHAPE = Shape(type="feat", why="a new note", track="full", then="interview")


def shaped(where: Workspace, queue: Queue | None = None, slug: str = SLUG) -> None:
    """The read of `slug` with SHAPE and `queue`."""
    shape.shaped(where.checkout, slug, SHAPE, queue or Queue())


def code(call: Callable[[], object]) -> str:
    """The code of the refusal `call` raises."""
    with pytest.raises(Refusal) as refused:
        call()
    return refused.value.code


def test_the_read_keeps_the_type_the_track_and_what_comes_next(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    ran = lem(
        "task", "read", SLUG, "--type", "fix", "--why", "the total is wrong",
        "--track", "small", "--careful", "money", "--then", "fast", cwd=tmp_path,
    )  # fmt: skip
    assert result(ran)["type"] == "fix"
    found = read(where, SLUG).task.shape
    assert found == Shape(
        type="fix", why="the total is wrong", track="small", careful=("money",),
        then="fast", first_line=said(ran),
    )  # fmt: skip


def test_a_second_read_keeps_who_wrote_the_request_and_judges_care_again(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    first = ("--type", "fix", "--why", "the total is wrong", "--track", "full")
    given = ("--careful", "money", "--someone-else")
    ran = lem(
        "task", "read", SLUG, *first, *given, "--then", "investigation", cwd=tmp_path
    )
    assert ran.code == 0, ran.stdout + ran.stderr
    small = ("--type", "fix", "--why", "one rule", "--track", "small", "--then", "fast")
    again = lem("task", "read", SLUG, *small, cwd=tmp_path)
    assert again.code == 0, again.stdout + again.stderr
    record = read(where, SLUG)
    found = record.task.shape
    assert found is not None
    assert (found.why, found.track, found.then) == ("one rule", "small", "fast")
    assert (found.careful, found.someone_else) == ((), True)
    assert mode.not_his(record) == "someone else wrote its request"
    named = lem("task", "read", SLUG, *small, "--careful", "refunds", cwd=tmp_path)
    assert named.code == 0, named.stdout + named.stderr
    shape_now = read(where, SLUG).task.shape
    assert shape_now is not None
    assert (shape_now.careful, shape_now.someone_else) == (("refunds",), True)
    # the owner corrects the read: he wrote the request himself
    his = lem("task", "read", SLUG, *small, "--owner-wrote", cwd=tmp_path)
    assert his.code == 0, his.stdout + his.stderr
    corrected = read(where, SLUG)
    assert corrected.task.shape is not None
    assert corrected.task.shape.someone_else is False
    assert mode.not_his(corrected) is None


def test_the_first_read_of_a_resumed_request_keeps_who_wrote_it(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    theirs = Shape(
        type="fix", why="a teammate's ticket", track="small", someone_else=True
    )
    made(where, SLUG, status="dropped", shape=theirs)
    made(where, "gift-note-2", status="shaping", resumed_from=SLUG)
    small = ("--type", "fix", "--why", "one rule", "--track", "small", "--then", "fast")
    ran = lem("task", "read", "gift-note-2", *small, cwd=tmp_path)
    assert ran.code == 0, ran.stdout + ran.stderr
    record = read(where, "gift-note-2")
    assert mode.not_his(record) == "someone else wrote its request"


def test_after_queues_the_task_and_his_order_is_kept_in_his_words(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="shaping")
    shaped(where, Queue(after=("first",), order="after the footer"))
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order) == (
        "queued",
        ("first",),
        "after the footer",
    )


def test_an_order_that_names_no_task_waits_for_his_answer(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    shaped(where, Queue(order="after the other one"))
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert (hold.on, hold.line) == ("order", ORDER_WAIT)
    shaped(where)
    assert read(where, SLUG).task.hold is None


def test_a_criteria_wait_refuses_criteria_the_inbox_reads_with_an_open_fence(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    sheet = places.task_folder(where.state, SLUG) / "criteria.md"
    criterion = (
        "## Acceptance criteria\n\nSize: small, because one rule.\n\n1. A rule:\n"
    )
    sheet.write_text(f"{criterion}   ```python\n   x = 1\n", encoding="utf-8")
    with pytest.raises(Refusal) as refused:
        shaped(where, Queue(wait="criteria"))
    assert (refused.value.code, "line 6 (" in refused.value.why) == (
        "open-fence",
        True,
    )
    assert read(where, SLUG).task.hold is None
    sheet.write_text(f"{criterion}   ```python\n   x = 1\n   ```\n", encoding="utf-8")
    shaped(where, Queue(wait="criteria"))
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert hold.on == "criteria"


def test_a_fast_read_that_waits_for_his_yes_to_its_criterion_says_so(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    made(where, "plain", status="shaping")
    fast = ("--type", "fix", "--why", "w", "--track", "small", "--then", "fast")
    waits = said(lem("task", "read", SLUG, *fast, "--wait", "criteria", cwd=tmp_path))
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert hold.line == "the criteria wait for the owner"
    assert "Its criterion waits for your yes before the builder starts." in waits
    assert "Nothing waits for you" not in waits
    # with no wait, only the fast track's one question to him comes before the builder
    assert "One question to you comes before the builder starts" in said(
        lem("task", "read", "plain", *fast, cwd=tmp_path)
    )


@pytest.mark.parametrize(
    ("status", "order", "new_order", "refused"),
    [
        ("building", "after both", None, "order"),
        ("dropped", "after both", "after first", "order"),
        ("dropped", None, None, "after-dropped"),
    ],
)
def test_a_second_read_cannot_remove_a_dependency_that_needs_the_owners_word(
    tmp_path: Path,
    status: Status,
    order: str | None,
    new_order: str | None,
    refused: str,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="landed")
    made(where, "second", status=status)
    made(where, SLUG, status="shaping")
    shaped(where, Queue(after=("first", "second"), order=order))
    prior = read(where, SLUG)
    assert (
        code(lambda: shaped(where, Queue(after=("first",), order=new_order))) == refused
    )
    assert read(where, SLUG) == prior
    assert start.start(tmp_path, SLUG, "start gift-note now").status == "shaping"


def test_a_need_that_went_is_read_again_and_his_order_is_lifted_by_his_word_only(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="queued", after=("first",))
    shaped(where)
    assert read(where, SLUG).task.status == "shaping"
    made(where, "other", status="queued", after=("first",), order="after first")
    assert code(lambda: shaped(where, slug="other")) == "order"


@pytest.mark.parametrize(
    ("other", "refusal"),
    [
        ("building", "queued"),
        ("open", "queued"),
        ("dropped", "after-dropped"),
        (None, "queued"),
    ],
)
def test_a_task_queued_behind_another_waits_for_its_end_or_his_word(
    tmp_path: Path, other: Status | None, refusal: str
) -> None:
    where = workspace(tmp_path)
    if other is not None:
        made(where, "first", status=other)
    made(where, SLUG, status="queued", after=("first",), order="after first")
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert refused.value.code == refusal
    assert f'lem task start {SLUG} --words "HIS WORDS"' in refused.value.fix


@pytest.mark.parametrize(
    ("first", "second", "refusal"),
    [
        ("landed", "building", "queued"),
        ("open", "building", "queued"),
        ("open", "dropped", "after-dropped"),
        ("answered", "landed", None),
    ],
)
def test_a_task_queued_behind_two_waits_for_each_and_a_dropped_one_for_his_word(
    tmp_path: Path, first: Status, second: Status, refusal: str | None
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status=first)
    made(where, "second", status=second)
    made(where, SLUG, status="queued", after=("first", "second"))
    if refusal is None:
        assert start.may(tmp_path, SLUG).slug == SLUG
        return
    assert code(lambda: start.may(tmp_path, SLUG)) == refusal


@pytest.mark.parametrize(
    ("fields", "refusal"),
    [
        ({"status": "landed"}, "ended"),
        ({"status": "open"}, "landing"),
        ({"status": "planned", "hold": Parked(since=MOMENT)}, "parked"),
    ],
)
def test_a_stale_wake_up_starts_no_lead(
    tmp_path: Path, fields: dict[str, object], refusal: str
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, **fields)
    assert code(lambda: start.may(tmp_path, SLUG)) == refusal


def test_a_stale_read_or_word_over_a_parked_task_keeps_the_park(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="queued", after=("first",), hold=Parked(since=MOMENT))
    assert code(lambda: shaped(where)) == "parked"
    assert code(lambda: start.start(tmp_path, SLUG, "start it")) == "parked"
    task = read(where, SLUG).task
    assert (task.status, isinstance(task.hold, Parked)) == ("queued", True)


def test_a_move_does_not_go_around_a_queue(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="queued", after=("first",))
    for status in ("building", "shaping"):
        ran = lem("task", "move", SLUG, status, cwd=tmp_path)
        assert refusal(ran)["code"] == "queued"
    made(where, "landed", status="landed")
    made(where, "next", status="queued", after=("landed",))
    assert result(lem("task", "move", "next", "building", cwd=tmp_path))["status"] == (
        "building"
    )
