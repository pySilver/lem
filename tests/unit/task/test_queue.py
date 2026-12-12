"""`lem task read`, `lem task may-start` and `lem task start`: the read's shape, its queue behind
another task, his order in his words and its wait, and his "start SLUG now"."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT
from lem.addons.inbox import body, source
from lem.app.criteria import approve, mode
from lem.app.tasks import shape, start
from lem.kernel.errors import Refusal
from lem.model.owner import held
from lem.model.owner.looks import Look, Session
from lem.model.task import behind
from lem.model.task.read import ORDER_WAIT, Queue
from lem.records.holds import OwnerHold, Parked
from lem.records.task import Shape
from lem.store import places, tasks
from unit.task.spaces import last_line, made, read, refusal, result, said, workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.task.read import Wait
    from lem.records.record import Record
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


def test_the_fit_holds_while_the_queue_keeps_its_order_and_its_task(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, "second", status="building")
    made(where, SLUG, status="shaping")
    words = ("--type", "feat", "--why", "a note", "--track", "full", "--then", "lead")
    ordered = ("--after", "first", "--order", "after the footer")
    ran = lem("task", "read", SLUG, *words, *ordered, "--fits", cwd=tmp_path)
    assert ran.code == 0, ran.stdout + ran.stderr
    # no --order: the queue keeps the order it holds, and the fit with it
    again = lem("task", "read", SLUG, *words, "--after", "first", cwd=tmp_path)
    assert again.code == 0, again.stdout + again.stderr
    kept = read(where, SLUG).task
    assert (kept.order, kept.after) == ("after the footer", ("first",))
    assert kept.shape is not None
    assert kept.shape.fits
    more = ("--after", "first", "--after", "second")
    judged = lem("task", "read", SLUG, *words, *more, cwd=tmp_path)
    assert judged.code == 0, judged.stdout + judged.stderr
    found = read(where, SLUG).task.shape
    assert found is not None
    assert not found.fits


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


def test_a_misspelled_type_is_a_wrong_call_that_names_the_types(tmp_path: Path) -> None:
    workspace(tmp_path)
    ran = lem(
        "task", "read", SLUG, "--type", "feet", "--why", "w", "--track", "full",
        cwd=tmp_path,
    )  # fmt: skip
    assert ran.code == 2
    assert "feat" in ran.stderr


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


@pytest.mark.parametrize("wait", ["interview", "criteria"])
def test_a_wait_is_the_owners_hold(tmp_path: Path, wait: Wait) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    shaped(where, Queue(wait=wait))
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert hold.on == wait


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


QUESTION = "I read this as a fix for the fast track: one rule in shop/dates.py. Fast track? (y/n)"


def test_the_read_command_records_a_request_hold_with_its_question(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    guess = ("--type", "fix", "--why", "the total is wrong", "--track", "small")
    bare = lem("task", "read", SLUG, *guess, "--wait", "request", cwd=tmp_path)
    assert refusal(bare)["code"] == "no-question"
    assert "--question" in refusal(bare)["fix"]
    alone = lem("task", "read", SLUG, *guess, "--question", QUESTION, cwd=tmp_path)
    assert refusal(alone)["code"] == "question"
    ran = lem(
        "task",
        "read",
        SLUG,
        *guess,
        "--wait",
        "request",
        "--question",
        QUESTION,
        cwd=tmp_path,
    )
    assert ran.code == 0, ran.stdout + ran.stderr
    hold = read(where, SLUG).task.hold
    assert isinstance(hold, OwnerHold)
    assert (hold.on, hold.line) == (
        "request",
        f"the request waits for the owner: {QUESTION}",
    )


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


def test_someone_elses_fast_criterion_he_approved_leaves_him_nothing(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    fast = ("--type", "fix", "--why", "w", "--track", "small", "--then", "fast")
    others = ("task", "read", SLUG, *fast, "--wait", "criteria", "--someone-else")
    assert "its criterion waits for your yes" in said(lem(*others, cwd=tmp_path))
    sheet = places.task_folder(where.state, SLUG) / "criteria.md"
    sheet.write_text(
        "## Acceptance criteria\n\nSize: small, because one word.\n\n"
        "1. The README says receive, not recieve.\n",
        encoding="utf-8",
    )
    # his yes, as `lem criteria approve` keeps it once his word is proven (the proof is the
    # case of criterion 8 of tests/unit/owner/test_owner_word_decisions_proof.py)
    approve.approved(where.checkout, SLUG, approve.Asked(by="owner", path=sheet))
    assert read(where, SLUG).task.criteria.approvals[-1].by == "owner"
    first = result(lem("task", "show", SLUG, cwd=tmp_path))["first_line"]
    assert "Nothing waits for you." in first
    assert "you did not approve its criterion" not in first


def test_after_names_another_task_of_the_workspace(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    assert code(lambda: shaped(where, Queue(after=("nothing",)))) == "after"
    assert code(lambda: shaped(where, Queue(after=(SLUG,)))) == "after"


def test_the_read_stops_at_the_first_unknown_dependency(tmp_path: Path) -> None:
    class UnreadName(str):
        __slots__ = ()

        def __hash__(self) -> int:
            raise AssertionError(
                "the first unknown dependency already decides the refusal"
            )

    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    with pytest.raises(Refusal, match="first-missing is no other task"):
        shaped(where, Queue(after=("first-missing", UnreadName("also-missing"))))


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


def test_a_second_read_keeps_the_owners_order_when_it_keeps_its_dependencies(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="shaping")
    shaped(where, Queue(after=("first",), order="after first"))
    shaped(where, Queue(after=("first",)))
    assert read(where, SLUG).task.order == "after first"
    assert code(lambda: shaped(where)) == "order"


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


@pytest.mark.parametrize("ended", ["landed", "answered"])
def test_a_read_again_drops_the_task_of_his_order_once_it_ended(
    tmp_path: Path, ended: Status
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status=ended)
    made(where, "second", status="building")
    made(where, SLUG, status="queued", after=("first",), order="after first")
    shaped(where)
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order, task.hold) == (
        "shaping",
        (),
        None,
        None,
    )
    made(where, "other", status="queued", after=("second",), order="after second")
    assert code(lambda: shaped(where, slug="other")) == "order"
    assert read(where, "other").task.status == "queued"
    both = ("first", "second")
    made(where, "both", status="queued", after=both, order="after both")
    assert code(lambda: shaped(where, slug="both")) == "order"
    assert read(where, "both").task.after == both


def test_a_read_past_his_met_order_keeps_no_order_of_his(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="landed")
    made(where, "third", status="building")
    fitted = replace(SHAPE, fits=True)
    ordered = {"status": "queued", "after": ("first",), "order": "after first"}
    made(where, SLUG, shape=fitted, **ordered)
    shaped(where, Queue(after=("third",)))
    task = read(where, SLUG).task
    assert (task.status, task.after, task.order) == ("queued", ("third",), None)
    assert task.shape is not None
    assert not task.shape.fits
    # the lead's own need: a read again with no --after lifts it
    shaped(where)
    assert read(where, SLUG).task.status == "shaping"
    made(where, "other", **ordered)
    shaped(where, Queue(order="after the footer"), slug="other")
    other = read(where, "other").task
    assert (other.after, other.order) == ((), "after the footer")
    assert isinstance(other.hold, OwnerHold)
    assert (other.hold.on, other.hold.line) == ("order", ORDER_WAIT)


@pytest.mark.parametrize("status", ["building", "planned", "ready", "open"])
def test_the_read_is_written_while_the_task_is_shaping_or_queued(
    tmp_path: Path, status: Status
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status=status)
    assert code(lambda: shaped(where)) == "status"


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


def test_a_need_names_the_read_again_and_no_order(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, SLUG, status="queued", after=("first",))
    with pytest.raises(Refusal) as refused:
        start.may(tmp_path, SLUG)
    assert "with no --after" in refused.value.fix


@pytest.mark.parametrize("other", ["landed", "answered"])
def test_a_task_behind_one_that_landed_may_start_and_names_the_running_ones(
    tmp_path: Path, other: Status
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status=other)
    made(where, "busy", status="building")
    made(where, SLUG, status="queued", after=("first",))
    assert start.may(tmp_path, SLUG).running == ("busy",)


def moved_to(where: Workspace, slug: str, status: Status) -> None:
    """The task `slug` in `status` now, as a move of its record."""

    def change(record: Record) -> Record:
        return replace(record, task=replace(record.task, status=status))

    tasks.update(where.state, slug, change, read(where, slug).revision)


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


def test_the_refusal_of_a_task_behind_two_names_each_that_it_waits_for(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="open")
    made(where, "second", status="building")
    made(where, SLUG, status="queued", after=("first", "second"))
    with pytest.raises(Refusal) as both:
        start.may(tmp_path, SLUG)
    assert both.value.why == (
        f"{SLUG} is queued after first, which is open, and second, which is building: "
        "it starts when each of first and second is landed or answered"
    )
    assert "the result of first and second" in both.value.fix
    moved_to(where, "first", "landed")
    with pytest.raises(Refusal) as one:
        start.may(tmp_path, SLUG)
    # the one task it still waits for, with its status, and not the one that landed
    assert one.value.code == "queued"
    assert behind.described(("second", "building")) in one.value.why
    assert "first" not in one.value.why


def test_after_given_twice_queues_the_read_behind_both(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    made(where, "second", status="shaping")
    made(where, SLUG, status="shaping")
    ran = lem(
        "task",
        "read",
        SLUG,
        "--type",
        "feat",
        "--why",
        "a note",
        "--track",
        "full",
        "--after",
        "first",
        "--after",
        "second",
        cwd=tmp_path,
    )
    assert ran.code == 0, ran.stdout + ran.stderr
    task = read(where, SLUG).task
    assert (task.status, task.after) == ("queued", ("first", "second"))
    assert last_line(where, SLUG) == "queued after first and second"
    assert code(lambda: shaped(where, Queue(after=("first", "nothing")))) == "after"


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


def test_his_word_starts_a_queued_task_and_keeps_his_words(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="dropped")
    made(
        where, SLUG, status="queued", after=("first",), order="after first", shape=SHAPE
    )
    moved = start.start(tmp_path, SLUG, "start gift-note now")
    record = read(where, SLUG)
    assert (moved.status, record.task.after, record.task.order) == (
        "shaping",
        (),
        None,
    )
    assert last_line(where, SLUG) == 'the owner\'s word: "start gift-note now"'
    made(where, "fast", status="queued", shape=replace(SHAPE, then="fast"))
    assert start.start(tmp_path, "fast", "go").status == "building"
    assert code(lambda: start.start(tmp_path, SLUG, "again")) == "start"


def test_the_read_says_the_first_line_and_show_gives_its_named_form(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    ran = lem(
        "task", "read", SLUG, "--type", "fix", "--why", "the total is wrong",
        "--track", "small", "--then", "fast", cwd=tmp_path,
    )  # fmt: skip
    line = said(ran)
    assert line.startswith('fix: "fix the login".')
    shape = read(where, SLUG).task.shape
    assert shape is not None and shape.first_line == line
    shown = result(lem("task", "show", SLUG, cwd=tmp_path))
    assert shown["first_line"].startswith(f'{SLUG} · fix: "fix the login".')
    made(where, "night", status="shaping", night=MOMENT.date())
    lem(
        "task", "read", "night", "--type", "fix", "--why", "w", "--track", "small",
        "--then", "fast", cwd=tmp_path,
    )  # fmt: skip
    assert "first_line" not in result(lem("task", "show", "night", cwd=tmp_path))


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


def test_the_one_question_of_a_read_is_a_row_of_his_with_no_first_line_until_he_answers(
    tmp_path: Path,
) -> None:
    """The read's one question is put on record before it is asked (`stages/new.md`, step 1):
    the guess with the hold `request`, so that it is a row of "Waits for you", whose question
    waits in the task's session in a talk (its hold's `place`) and goes to his Inbox otherwise;
    no first line is said until his answer reads it again."""
    where = workspace(tmp_path)
    made(where, SLUG, status="shaping")
    guess = ("--type", "fix", "--why", "the total is wrong", "--track", "small")
    asked = lem(
        "task",
        "read",
        SLUG,
        *guess,
        "--then",
        "fast",
        "--wait",
        "request",
        "--question",
        QUESTION,
        cwd=tmp_path,
    )
    assert asked.code == 0, asked.stdout + asked.stderr
    assert asked.envelope().get("say") is None
    line = f"the request waits for the owner: {QUESTION}"
    waits = result(lem("waiting", cwd=tmp_path))
    assert [(row["task"], row["line"]) for row in waits["held"]] == [(SLUG, line)]
    look = Look(record=read(where, SLUG), session=Session(live=True, since=MOMENT))
    (row,) = held.hold_rows(look)
    found = source.RowFacts(row=row, look=look, claude="first", now=MOMENT)
    assert QUESTION in body.question(found)
    answered = lem("task", "read", SLUG, *guess, "--then", "fast", cwd=tmp_path)
    assert read(where, SLUG).task.hold is None
    assert said(answered).startswith('fix: "fix the login".')
    assert result(lem("waiting", cwd=tmp_path))["held"] == []
