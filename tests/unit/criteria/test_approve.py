"""Who approves a task's criteria, and when: the owner's yes of the bytes his page showed, Lem's
in his name on the fast track, the lead's after a clear read, and one without him while the task
runs alone; each a new number, kept word for word with no test line. The criteria of an
interview need their load part."""

from datetime import date
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.app.criteria import approve, persona, show, texts, where
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, reads
from lem.model.task.release import BEFORE
from lem.records.questions import Answer, Question
from lem.records.task import Shape
from lem.records.work import Span
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Make
    from lem.records.approvals import Approval

SMALL = approve.Asked(by="lem")


def owners(path: Path, shown: str | None = None) -> approve.Asked:
    return approve.Asked(by="owner", path=path, shown=shown)


def refused(checkout: Path, asked: approve.Asked) -> Refusal:
    with pytest.raises(Refusal) as caught:
        approve.approved(checkout, world.SLUG, asked)
    return caught.value


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


def test_the_bytes_the_page_showed_are_approved(checkout: Path) -> None:
    world.task(checkout, hold=world.WAITS)
    path = world.sheet(checkout, world.FULL)
    made = approve.approved(
        checkout, world.SLUG, owners(path, digest.shown(path.read_bytes()))
    )
    task = world.read(checkout).task
    assert (made.number, made.by, made.size) == (1, "owner", "full")
    assert task.criteria.approvals == (made,)
    assert task.hold is None
    assert [one.text for one in made.criteria][1].startswith(
        "An order with no gift note"
    )


def test_an_approval_checks_and_writes_while_it_holds_the_criteria_lock(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.task(checkout)
    path = world.sheet(checkout, world.FULL)
    here = where.here_of(checkout, world.SLUG)
    lock = here.folder / where.LOCK
    original = approve.written

    def guarded(state: Path, slug: str, make: Make[Approval]) -> Approval:
        with locks.tried(lock) as second:
            assert second is None
        return original(state, slug, make)

    monkeypatch.setattr(approve, "written", guarded)
    first = approve.approved(checkout, world.SLUG, owners(path))
    assert world.read(checkout).task.criteria.approvals == (first,)
    with locks.tried(lock) as second:
        assert second is not None


def test_a_file_that_changed_after_the_page_is_not_approved(checkout: Path) -> None:
    world.task(checkout, hold=world.WAITS)
    path = world.sheet(checkout, world.FULL)
    shown = digest.shown(path.read_bytes())
    path.write_text(world.FULL.replace("1042", "1043"), encoding="utf-8")
    assert refused(checkout, owners(path, shown)).code == "shown-changed"
    assert world.read(checkout).task.criteria.approvals == ()


def test_each_approval_is_a_new_number_and_names_the_one_it_replaces(
    checkout: Path,
) -> None:
    world.task(checkout)
    path = world.sheet(checkout, world.FULL)
    approve.approved(checkout, world.SLUG, owners(path))
    second = approve.approved(checkout, world.SLUG, owners(path))
    assert (second.number, second.replaces) == (2, 1)


def test_an_approval_is_not_stopped_by_a_fence_only_the_inbox_reads_as_open(
    checkout: Path,
) -> None:
    world.task(checkout)
    sample = "\n   ~~~markdown\n   ```\n   an example\n   ~~~\n"
    path = world.sheet(checkout, world.FULL + sample)
    with pytest.raises(Refusal) as caught:
        texts.inbox_checked(path)
    assert caught.value.code == "open-fence"
    approve.approved(checkout, world.SLUG, owners(path))
    again = approve.approved(checkout, world.SLUG, owners(path))
    assert (again.number, again.replaces) == (2, 1)


def test_the_criteria_he_approves_have_no_test_line(checkout: Path) -> None:
    world.task(checkout)
    path = world.sheet(checkout, world.FULL.replace("row.\n", "row.\n" + world.TESTED))
    assert refused(checkout, owners(path)).code == "test-lines"


def test_his_no_on_record_refuses_his_yes_and_an_approval_without_him(
    checkout: Path,
) -> None:
    said = Answer(option="no", label="No", source="board", at=world.EARLY)
    question = Question(
        id="criterion:gift-note:20260101T090000Z",
        topic="criterion",
        question="Approve the criteria?",
        options=("yes", "no"),
        asked=world.EARLY,
        answer=said,
    )
    world.task(
        checkout, hold=world.WAITS, questions=(question,), night=date(2026, 11, 24)
    )
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, owners(path)).code == "said-no"
    alone = approve.Asked(by="alone", path=path)
    assert refused(checkout, alone).code == "said-no"


def test_lem_approves_the_fast_track_in_his_name_as_the_first_contract_only(
    checkout: Path,
) -> None:
    world.task(checkout)
    world.sheet(checkout, world.SMALL)
    made = approve.approved(checkout, world.SLUG, SMALL)
    assert (made.by, made.size) == ("lem", "small")
    assert refused(checkout, SMALL).code == "approved"


def test_lem_approves_no_standard_track(checkout: Path) -> None:
    world.task(checkout)
    world.sheet(checkout, world.FULL)
    assert refused(checkout, SMALL).code == "not-small"


def test_a_request_someone_else_wrote_waits_for_his_yes_while_he_is_there(
    checkout: Path,
) -> None:
    shape = Shape(type="docs", why="a word", track="small", someone_else=True)
    world.task(checkout, shape=shape)
    path = world.sheet(checkout, world.SMALL)
    assert refused(checkout, SMALL).code == "not-his"
    assert refused(checkout, approve.Asked(by="alone", path=path)).code == "not-his"
    assert approve.approved(checkout, world.SLUG, owners(path)).by == "owner"


def test_a_nights_task_is_approved_without_him_and_never_in_his_name(
    checkout: Path,
) -> None:
    world.task(checkout, night=date(2026, 11, 24))
    path = world.sheet(checkout, world.SMALL)
    assert "the night of 2026-11-24" in refused(checkout, SMALL).why
    assert approve.approved(
        checkout, world.SLUG, approve.Asked(by="alone", path=path)
    ).by == ("alone")


def test_an_approval_without_him_needs_a_task_that_runs_without_him(
    checkout: Path,
) -> None:
    world.task(checkout)
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, approve.Asked(by="alone", path=path)).code == "with-owner"


def test_the_full_approval_replaces_the_small_one_while_it_runs_alone(
    checkout: Path,
) -> None:
    world.task(checkout, night=date(2026, 11, 24))
    path = world.sheet(checkout, world.SMALL)
    approve.approved(checkout, world.SLUG, approve.Asked(by="alone", path=path))
    path.write_text(world.FULL, encoding="utf-8")
    grown = approve.approved(checkout, world.SLUG, approve.Asked(by="alone", path=path))
    assert (grown.number, grown.size, grown.replaces) == (2, "full", 1)
    assert refused(checkout, approve.Asked(by="alone", path=path)).code == "approved"


def read_done(checkout: Path, answered: int, flagged: int = 0) -> None:
    sheet = world.plan(checkout, world.FULL.replace("row.\n", "row.\n" + world.TESTED))
    marked = digest.of_texts("full", approve.texts.sheet_at(sheet, "x").criteria)
    missing = ("Ania, opus: no answer", "Bea, opus: no answer")
    silent = () if answered else tuple(map(reads.silent_of, missing))
    found = reads.Found(
        asked=2,
        answered=answered,
        families=("opus",) if answered else (),
        silent=silent,
        criteria=2,
        flagged=flagged,
        digest=marked,
    )
    persona.noted(checkout, world.SLUG, ("done", "lead"), found)


def test_the_lead_freezes_the_plans_criteria_after_a_clear_read(checkout: Path) -> None:
    world.task(checkout, status="building")
    read_done(checkout, answered=2)
    made = approve.approved(checkout, world.SLUG, approve.Asked(by="read"))
    assert (made.by, made.criteria[0].tests) == ("read", ())
    assert world.read(checkout).task.criteria.criteria[0].tests


@pytest.mark.parametrize("first", ["read", "owner"])
def test_a_read_freezes_only_the_first_contract(checkout: Path, first: str) -> None:
    world.task(checkout, status="building")
    read_done(checkout, answered=2)
    if first == "read":
        approve.approved(checkout, world.SLUG, approve.Asked(by="read"))
    else:
        path = world.sheet(checkout, world.FULL)
        approve.approved(checkout, world.SLUG, owners(path))
    before = world.read(checkout).task.criteria.approvals
    request = approve.Asked(by="read")
    assert refused(checkout, request).code == "approved"
    changed = world.plan(checkout, world.FULL.replace("1042", "1043"))
    marked = digest.of_texts("full", approve.texts.sheet_at(changed, "x").criteria)
    persona.noted(
        checkout,
        world.SLUG,
        ("done", "lead"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=2,
            flagged=0,
            digest=marked,
        ),
    )
    assert refused(checkout, request).code == "criteria-differ"
    assert world.read(checkout).task.criteria.approvals == before


def test_a_read_nobody_answered_is_started_once_more_then_the_build_goes_on(
    checkout: Path,
) -> None:
    world.task(checkout, status="building")
    read_done(checkout, answered=0)
    assert refused(checkout, approve.Asked(by="read")).code == "unanswered"
    read_done(checkout, answered=0)
    assert approve.approved(checkout, world.SLUG, approve.Asked(by="read")).by == "read"


def test_a_doubt_or_a_read_of_other_criteria_waits_for_the_owner(
    checkout: Path,
) -> None:
    world.task(checkout, status="building")
    assert refused(checkout, approve.Asked(by="read")).code == "no-worktree"
    world.plan(checkout, world.FULL)
    assert refused(checkout, approve.Asked(by="read")).code == "not-read"
    read_done(checkout, answered=2, flagged=1)
    assert refused(checkout, approve.Asked(by="read")).code == "doubt"


def test_the_yes_waits_while_a_change_stopped_before_its_file(checkout: Path) -> None:
    question = Question(
        id="criterion:gift-note:20260101T090000Z",
        topic="criterion",
        question="Approve the criteria?",
        options=("yes", "no"),
        digest="0" * 16,
        asked=world.EARLY,
    )
    world.task(checkout, hold=world.WAITS, questions=(question,))
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, owners(path)).code == "changed-meanwhile"
    state = checkout / places.STATE
    record = tasks.read(state, world.SLUG)
    tasks.update(
        state,
        world.SLUG,
        lambda found: replace(found, task=replace(found.task, questions=())),
        record.revision,
    )
    assert approve.approved(checkout, world.SLUG, owners(path)).number == 1


INTERVIEW = Shape(type="feat", why="a new column", track="full", then="interview")
NO_LOAD = (
    "\n## The load\n\nNo load: one column of a file that a person exports by hand.\n"
)


@pytest.mark.parametrize(
    "load", ["", "\n## The load\n\nNo load:\n"], ids=["none", "bare"]
)
def test_the_criteria_of_an_interview_with_no_load_are_not_approved(
    checkout: Path, load: str
) -> None:
    world.task(checkout, shape=INTERVIEW)
    path = world.sheet(checkout, world.FULL + load)
    assert refused(checkout, owners(path)).code == "no-load"
    assert world.read(checkout).task.criteria.approvals == ()


@pytest.mark.parametrize("load", [world.LOAD, NO_LOAD], ids=["numbers", "no load"])
def test_a_load_or_no_load_with_its_reason_is_approved(
    checkout: Path, load: str
) -> None:
    world.task(checkout, shape=INTERVIEW)
    path = world.sheet(checkout, world.FULL + load)
    assert approve.approved(checkout, world.SLUG, owners(path)).by == "owner"


def test_an_interview_span_or_an_approval_without_him_is_checked_too(
    checkout: Path,
) -> None:
    span = Span(name="interview", start=world.EARLY)
    world.task(checkout, spans=(span,), night=date(2026, 11, 24))
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, approve.Asked(by="alone", path=path)).code == "no-load"


def test_a_task_of_the_release_before_is_checked_too(checkout: Path) -> None:
    made = record(world.SLUG, status="shaping", shape=INTERVIEW)
    tasks.create(checkout / places.STATE, replace(made, release=BEFORE))
    path = world.sheet(checkout, world.FULL)
    assert refused(checkout, owners(path)).code == "no-load"


def test_a_complete_request_and_the_fast_track_are_not_checked(
    checkout: Path, tmp_path: Path
) -> None:
    lead = Shape(type="feat", why="a ticket", track="full", then="lead")
    world.task(checkout, shape=lead)
    path = world.sheet(checkout, world.FULL)
    assert approve.approved(checkout, world.SLUG, owners(path)).by == "owner"
    fast = world.workspace(tmp_path / "fast")
    small = Shape(type="docs", why="a word", track="small", then="fast")
    world.task(fast, shape=small, spans=(Span(name="interview", start=world.EARLY),))
    path = world.sheet(fast, world.SMALL)
    assert approve.approved(fast, world.SLUG, owners(path)).size == "small"


def test_the_approval_keeps_the_load_and_show_gives_it_not_the_file(
    checkout: Path,
) -> None:
    world.task(checkout, shape=INTERVIEW)
    path = world.sheet(checkout, world.FULL + world.LOAD)
    made = approve.approved(checkout, world.SLUG, owners(path))
    assert made.load == world.LOAD.split("\n\n", 1)[1].strip()
    path.write_text(
        world.FULL + world.LOAD.replace("40,000", "90,000"), encoding="utf-8"
    )
    world.plan(checkout, world.FULL)
    assert show.shown(checkout, world.SLUG).load == made.load


def test_a_plan_with_a_copy_of_the_load_is_refused(checkout: Path) -> None:
    world.task(checkout, shape=INTERVIEW)
    path = world.sheet(checkout, world.FULL + world.LOAD)
    approve.approved(checkout, world.SLUG, owners(path))
    world.plan(checkout, world.FULL + world.LOAD)
    with pytest.raises(Refusal) as caught:
        show.shown(checkout, world.SLUG)
    assert caught.value.code == "plan-load"
    assert "## How it holds the load" in caught.value.fix


def test_a_plan_of_the_release_before_with_a_copy_of_the_load_is_refused_too(
    checkout: Path,
) -> None:
    made = record(world.SLUG, status="shaping", shape=INTERVIEW)
    tasks.create(checkout / places.STATE, replace(made, release=BEFORE))
    path = world.sheet(checkout, world.FULL + world.LOAD)
    approve.approved(checkout, world.SLUG, owners(path))
    world.plan(checkout, world.FULL + world.LOAD)
    with pytest.raises(Refusal) as caught:
        show.shown(checkout, world.SLUG)
    assert caught.value.code == "plan-load"


def test_a_plan_with_a_copy_of_no_load_is_not_asked_how_it_holds_it(
    checkout: Path,
) -> None:
    world.task(checkout, shape=INTERVIEW)
    approve.approved(
        checkout, world.SLUG, owners(world.sheet(checkout, world.FULL + NO_LOAD))
    )
    world.plan(checkout, world.FULL + NO_LOAD)
    with pytest.raises(Refusal) as caught:
        show.shown(checkout, world.SLUG)
    assert caught.value.code == "plan-load"
    assert "How it holds" not in caught.value.fix


def test_a_load_before_the_criteria_is_refused_at_any_approval(
    checkout: Path, tmp_path: Path
) -> None:
    world.task(checkout)
    path = world.sheet(checkout, world.LOAD + "\n" + world.FULL)
    said = refused(checkout, owners(path))
    assert said.code == "load-place"
    assert "move `## The load` to the end" in said.fix
    night = world.workspace(tmp_path / "night")
    world.task(night, night=date(2026, 11, 24))
    path = world.sheet(night, world.LOAD + "\n" + world.FULL)
    alone = approve.Asked(by="alone", path=path)
    assert refused(night, alone).code == "load-place"


def test_a_file_a_change_pinned_is_sent_through_the_change_command(
    checkout: Path,
) -> None:
    question = Question(
        id="criterion:gift-note:20260101T090000Z",
        topic="criterion",
        question="Approve the criteria?",
        options=("yes", "no"),
        digest=digest.shown(world.FULL.encode()),
        asked=world.EARLY,
    )
    world.task(checkout, shape=INTERVIEW, hold=world.WAITS, questions=(question,))
    path = world.sheet(checkout, world.FULL)
    said = refused(checkout, owners(path))
    assert said.code == "no-load"
    assert f"lem criteria change {world.SLUG} --file FILE" in said.fix
