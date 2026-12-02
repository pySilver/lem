"""The criteria as they stand: from the plan, or the fast track's `criteria.md`; against their
approval and each recorded change; kept in the record; their mark; the personas' read and its
skip when each criterion names only the developer; and the commands that print them."""

from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from lem.app.criteria import approve, branch, marks, persona, show, skipping, where
from lem.app.landing import pr_read
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import reads, skip
from lem.model.landing import propose_criteria
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from lem.records.holds import OwnerHold
from lem.records.journal.task import CriteriaNoted
from lem.records.work import Plan, Span
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record
    from lem.records.task import Task

PLANNED = world.FULL.replace("row.\n", "row.\n" + world.TESTED) + (
    "   - no test: an empty cell is the CSV's own.\n"
)


def refused(call: Callable[..., object], *args: object) -> Refusal:
    with pytest.raises(Refusal) as caught:
        call(*args)
    return caught.value


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found, status="building")
    return found


def approved(checkout: Path, text: str = world.FULL) -> None:
    path = world.sheet(checkout, text)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=path))


def test_the_plans_criteria_against_the_approved_ones(checkout: Path) -> None:
    assert refused(show.shown, checkout, world.SLUG).code == "no-worktree"
    world.worktree(checkout)
    assert refused(show.shown, checkout, world.SLUG).code == "no-plan"
    approved(checkout)
    world.plan(checkout, PLANNED)
    seen = show.shown(checkout, world.SLUG)
    assert (seen.small, seen.size, len(seen.criteria)) == (False, "full", 2)
    assert seen.plan.endswith("docs/plans/2026-11-25-gift-note.md")
    world.plan(checkout, PLANNED.replace("1042", "1043"))
    differs = refused(show.shown, checkout, world.SLUG)
    assert (differs.code, "criterion 1 of" in differs.why) == ("criteria-differ", True)
    world.plan(checkout, world.SMALL)
    assert refused(show.shown, checkout, world.SLUG).code == "track"


def test_a_plan_cannot_add_an_unrecorded_criterion(checkout: Path) -> None:
    approved(checkout)
    world.plan(checkout, PLANNED + "3. The new column is sorted.\n")
    before = world.read(checkout)
    problem = refused(show.recorded, checkout, world.SLUG)
    assert problem.code == "criteria-differ"
    assert "lem decisions criterion" in problem.fix
    assert world.read(checkout) == before


def test_a_plan_never_puts_a_task_on_the_fast_track(checkout: Path) -> None:
    world.plan(checkout, world.SMALL)
    assert refused(show.shown, checkout, world.SLUG).code == "small-plan"


def test_the_fast_tracks_criterion_needs_its_approval_and_is_recorded(
    checkout: Path,
) -> None:
    world.worktree(checkout)
    world.sheet(checkout, world.SMALL)
    assert refused(show.shown, checkout, world.SLUG).code == "unapproved"
    approve.approved(checkout, world.SLUG, approve.Asked(by="lem"))
    world.sheet(checkout, world.SMALL + "   - no test: one word of a text\n")
    seen = show.recorded(checkout, world.SLUG)
    kept = world.read(checkout).task.criteria
    assert seen.small
    assert (kept.digest, kept.criteria[0].no_test) == (
        seen.digest,
        "one word of a text",
    )


def test_the_plan_of_the_task_it_came_from(checkout: Path) -> None:
    world.task(checkout, "gift-note-2", resumed_from=world.SLUG)
    world.worktree(checkout, "gift-note-2")
    folder = world.worktree(checkout, "gift-note-2") / "docs" / "plans"
    folder.mkdir(parents=True)
    (folder / "2026-11-24-gift-note.md").write_text(PLANNED, encoding="utf-8")
    seen = show.shown(checkout, "gift-note-2")
    assert seen.plan.endswith("2026-11-24-gift-note.md")


def named(checkout: Path, path: str) -> None:
    """The record names the plan `path`, as `lem task planned` keeps it."""
    state = checkout / places.STATE

    def planned(found: Record) -> Record:
        task = msgspec.structs.replace(found.task, plan=Plan(path=path))
        return msgspec.structs.replace(found, task=task)

    tasks.update(state, world.SLUG, planned, world.read(checkout).revision)


def test_the_plan_the_record_names_comes_before_a_newer_one(checkout: Path) -> None:
    # Plan talk, question 3: the landing's compare at the tip reads the plan the record names,
    # so `lem criteria record` and the checks' take read that one too.
    approved(checkout)
    world.plan(checkout, PLANNED, day="2026-11-24")
    world.plan(checkout, PLANNED.replace("1042", "1043"), day="2026-11-25")
    assert refused(show.shown, checkout, world.SLUG).code == "criteria-differ"
    named(checkout, "docs/plans/2026-11-24-gift-note.md")
    seen = show.shown(checkout, world.SLUG)
    assert seen.plan.endswith("docs/plans/2026-11-24-gift-note.md")


def recorded_lines(checkout: Path) -> int:
    """How many Activity lines say the criteria were recorded."""
    journal = world.read(checkout).journal
    return sum(
        1
        for entry in journal
        if isinstance(entry, CriteriaNoted) and entry.event == "recorded"
    )


def nothing_changed(*_: object) -> frozenset[str]:
    """The branch's change of a worktree that is no repository: no file, so that `record`
    keeps the criteria as it reads them."""
    return frozenset()


def test_the_take_writes_a_new_test_line_only_and_refuses_new_words(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    approved(checkout)
    world.plan(checkout, PLANNED)
    monkeypatch.setattr(branch, "changed", nothing_changed)
    show.recorded(checkout, world.SLUG)
    here = where.Here(workspace=places.workspace(checkout), slug=world.SLUG)
    before = world.read(checkout)
    assert show.taken(here, before) is before
    assert world.read(checkout) == before
    moved = PLANNED.replace("tests.test_export.GiftNote", "tests.test_notes.GiftNote")
    world.plan(checkout, moved.replace("tests/test_export.py", "tests/test_notes.py"))
    took = show.taken(here, before)
    assert took == world.read(checkout)
    assert took.revision == before.revision + 1
    [test] = took.task.criteria.criteria[0].tests
    assert test.files == ("tests/test_notes.py",)
    assert recorded_lines(checkout) == 2
    world.plan(checkout, PLANNED.replace("for Ania", "for Ania, in order"))
    differs = refused(show.taken, here, took)
    assert differs.code == "criteria-differ"
    assert world.read(checkout) == took


def test_the_mark_of_a_file_and_of_the_criteria_as_they_stand(checkout: Path) -> None:
    path = world.sheet(checkout, world.FULL)
    of_file = marks.marked(checkout, world.SLUG, path)
    world.plan(checkout, PLANNED)
    assert marks.marked(checkout, world.SLUG, None).digest == of_file.digest
    assert marks.approved(checkout, world.SLUG).approved is None
    approved(checkout)
    found = marks.approved(checkout, world.SLUG).approved
    assert found is not None
    assert found.digest == of_file.digest


def test_the_reads_start_and_end_and_a_wrong_form_is_refused(checkout: Path) -> None:
    persona.noted(checkout, world.SLUG, ("start", "lem"), None)
    found = reads.Found(
        asked=3,
        answered=2,
        families=("opus",),
        silent=(reads.silent_of("Olek, opus: no answer in 10 minutes"),),
        criteria=2,
        flagged=1,
        digest="a" * 12,
    )
    done = persona.noted(checkout, world.SLUG, ("done", "lem"), found)
    assert done.ended is not None
    assert (done.started <= done.ended, done.flagged) == (True, 1)
    assert len(world.read(checkout).task.criteria.reads) == 1
    for wrong in (
        msgspec.structs.replace(found, asked=1),
        msgspec.structs.replace(found, answered=4),
        msgspec.structs.replace(found, families=()),
        msgspec.structs.replace(found, digest="d1"),
        msgspec.structs.replace(found, answered=0),
    ):
        assert refused(
            persona.noted, checkout, world.SLUG, ("done", "lem"), wrong
        ).code == ("criteria-read")
    silent = persona.noted(checkout, world.SLUG, ("silent", "lead"), None)
    assert (silent.by, silent.answered) == ("lead", 0)


@pytest.mark.parametrize("wrong", ["family", "flag", "missed", "duplicate"])
def test_a_read_cannot_claim_a_family_or_findings_it_did_not_get(
    checkout: Path, wrong: str
) -> None:
    name = reads.silent_of("Ania, opus: no answer")
    other = reads.silent_of("Olek, opus: no answer")
    nobody = reads.Found(
        asked=2,
        answered=0,
        criteria=1,
        flagged=0,
        digest="a" * 12,
        silent=(name, other),
    )
    variants = {
        "family": msgspec.structs.replace(nobody, families=("opus",)),
        "flag": msgspec.structs.replace(nobody, flagged=1),
        "missed": msgspec.structs.replace(nobody, silent=(name,)),
        "duplicate": msgspec.structs.replace(
            nobody, answered=2, families=("opus", "opus"), silent=()
        ),
    }
    before = world.read(checkout)
    problem = refused(
        persona.noted, checkout, world.SLUG, ("done", "lead"), variants[wrong]
    )
    assert problem.code == "criteria-read"
    assert world.read(checkout) == before


@pytest.mark.parametrize("skip_first", (False, True), ids=("word-late", "yes-late"))
def test_a_lead_that_starts_before_the_skip_and_its_approval_needs_a_read(
    checkout: Path, monkeypatch: pytest.MonkeyPatch, *, skip_first: bool
) -> None:
    path = world.plan(checkout, PLANNED)
    now = world.EARLY
    monkeypatch.setattr(clock, "now", lambda: now)
    if skip_first:
        skipping.skipped(checkout, world.SLUG, "yes")
    now += timedelta(minutes=1)
    state = checkout / places.STATE
    before = world.read(checkout)
    lead = Span(name="lead", start=now)
    tasks.update(
        state,
        world.SLUG,
        lambda record: msgspec.structs.replace(
            record, task=msgspec.structs.replace(record.task, spans=(lead,))
        ),
        before.revision,
    )
    now += timedelta(minutes=1)
    if not skip_first:
        late_word = refused(skipping.skipped, checkout, world.SLUG, "yes")
        assert late_word.code == "skip-late"
        assert skipping.skipped(checkout, world.SLUG, "no").skip == "no"
    now += timedelta(minutes=1)
    sheet = world.sheet(checkout, world.FULL)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=sheet))
    late = world.read(checkout)
    assert late.task.criteria.skip_approval is None
    problem = propose_criteria.unread(late)
    assert problem
    assert problem.code == ("skip-late" if skip_first else "no-read")

    persona.noted(checkout, world.SLUG, ("start", "lead"), None)
    mark = marks.marked(checkout, world.SLUG, path).digest
    read = reads.Found(
        asked=2, answered=2, families=("opus",), criteria=2, flagged=0, digest=mark
    )
    persona.noted(checkout, world.SLUG, ("done", "lead"), read)
    assert propose_criteria.unread(world.read(checkout)) is None


@pytest.mark.parametrize(
    ("args", "code", "why"),
    [
        (("--asked", "-1"), 2, "Invalid value"),
        (("--asked", "two"), 2, "Invalid value"),
        (("--split", "false"), 2, "unexpected extra argument"),
        (("--by", "owner"), 2, "Invalid value"),
        (("--unknown", "x"), 2, "No such option"),
        (("--silent", "the buyer, opus: "), 1, "PERSONA, FAMILY: WHY"),
    ],
    ids=["negative", "text", "split", "by", "unknown", "silent"],
)
def test_a_bad_read_call_writes_no_read(
    checkout: Path, args: tuple[str, str], code: int, why: str
) -> None:
    supplied = ("--asked", "2") if args[0] != "--asked" else ()
    who = ("--by", "lead") if args[0] != "--by" else ()
    before = world.read(checkout)
    ran = lem(
        "criteria",
        "read",
        world.SLUG,
        "done",
        *who,
        *supplied,
        "--answered",
        "2",
        "--family",
        "opus",
        "--criteria",
        "1",
        "--flagged",
        "0",
        "--digest",
        "a" * 12,
        *args,
        cwd=checkout,
    )
    assert ran.code == code
    assert why in ran.stderr + ran.stdout
    assert world.read(checkout) == before


def test_the_skip_holds_nothing_and_its_no_takes_it_back(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "skip")
    world.task(checkout, hold=world.INTERVIEW)
    kept = skipping.skipped(checkout, world.SLUG, "yes")
    record = world.read(checkout)
    assert kept.skip == "yes"
    assert kept.skip_at is not None
    assert record.task.hold == world.INTERVIEW
    assert record.journal[-1] == CriteriaNoted(at=kept.skip_at, event="skip-yes")
    back = skipping.skipped(checkout, world.SLUG, "no")
    assert (back.skip, back.skip_at, back.skip_approval) == ("no", None, None)
    assert world.read(checkout).journal == record.journal


def test_no_read_when_each_criterion_names_only_the_developer_lands_on_his_approval(
    checkout: Path,
) -> None:
    skipping.skipped(checkout, world.SLUG, "yes")
    approved(checkout)
    record = world.read(checkout)
    assert record.task.hold is None
    assert record.task.criteria.reads == ()
    assert record.task.criteria.skip_approval == 1
    assert propose_criteria.unread(record) is None
    day = record.task.criteria.approvals[0].at.date().isoformat()
    assert pr_read.read_line(record) == (
        "- the personas did not read these criteria, because each names only the "
        f"developer; the owner approved them on {day}"
    )


def test_his_read_them_takes_the_skip_back_and_the_read_runs(checkout: Path) -> None:
    skipping.skipped(checkout, world.SLUG, "yes")
    skipping.skipped(checkout, world.SLUG, "no")
    path = world.sheet(checkout, world.FULL)
    persona.noted(checkout, world.SLUG, ("start", "lem"), None)
    assert propose_criteria.unread(world.read(checkout)) is not None
    mark = marks.marked(checkout, world.SLUG, path).digest
    read = reads.Found(
        asked=2, answered=2, families=("opus",), criteria=2, flagged=0, digest=mark
    )
    persona.noted(checkout, world.SLUG, ("done", "lem"), read)
    approved(checkout)
    record = world.read(checkout)
    assert (record.task.criteria.skip, record.task.criteria.skip_approval) == (
        "no",
        None,
    )
    assert propose_criteria.unread(record) is None
    assert pr_read.read_line(record).startswith(
        "- the criteria were read by 2 of 2 personas asked, one model family (opus)"
    )


def test_a_task_held_on_the_question_of_lem_0_4_7_reads_shows_and_ends(
    tmp_path: Path,
) -> None:
    """A record that Lem 0.4.7's own code wrote (`lem criteria skip old-skip asked` of the tag
    v0.4.7, after the interview's span ended); Lem 0.4.8 writes the same form, as
    `git diff v0.4.7 v0.4.8 -- src/lem/records/` changes no hold, criteria or journal event
    of it. It reads, its row waits for the owner, the new rule's skip gives the interview's wait
    back, and his approval ends it."""
    checkout = world.workspace(tmp_path / "old")
    slug = "old-skip"
    folder = places.task_folder(checkout / places.STATE, slug)
    folder.mkdir(parents=True)
    old = Path(__file__).parent.parent / "owner" / "old" / "task-of-lem-0.4.7-skip.json"
    (folder / tasks.RECORD).write_bytes(old.read_bytes())
    held = world.read(checkout, slug)
    began = held.task.hold
    assert isinstance(began, OwnerHold)
    assert (held.release, began.on, held.task.criteria.skip) == (
        "0.4.7",
        "skip-read",
        "asked",
    )
    look = Look(record=held, session=Session(live=True, since=began.since, id="s"))
    rows = waiting.rows((look,), now=began.since + timedelta(hours=1))
    assert [(row.kind, row.key) for row in rows] == [("held", f"held:{slug}")]
    assert lem("criteria", "skip", slug, "yes", cwd=checkout).code == 0
    assert world.read(checkout, slug).task.hold == OwnerHold(
        on="interview", line=skip.INTERVIEW, since=began.since
    )
    path = world.sheet(checkout, world.FULL + world.LOAD, slug)
    approve.approved(checkout, slug, approve.Asked(by="owner", path=path))
    ended = world.read(checkout, slug)
    assert ended.task.criteria.skip_approval == 1
    assert propose_criteria.unread(ended) is None


def test_a_repeat_of_the_skip_keeps_its_approval(checkout: Path) -> None:
    skipping.skipped(checkout, world.SLUG, "yes")
    approved(checkout)
    record = world.read(checkout)
    skipping.skipped(checkout, world.SLUG, "yes")
    again = world.read(checkout)
    assert again.task.criteria == record.task.criteria
    assert again.journal == record.journal
    assert propose_criteria.unread(again) is None


def test_a_task_of_the_night_takes_no_skip(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "night")
    world.task(checkout, night=date(2026, 12, 2))
    assert refused(skipping.skipped, checkout, world.SLUG, "yes").code == "skip-night"
    assert skipping.skipped(checkout, world.SLUG, "no").skip == "no"


@pytest.mark.parametrize("word", ["yes", "no"])
def test_a_wait_on_the_question_of_lem_0_4_8_gives_the_interview_back(
    tmp_path: Path, word: skip.Word
) -> None:
    checkout = world.workspace(tmp_path / "skip")
    asked = "the owner decides whether the personas read the criteria"
    world.task(checkout, hold=OwnerHold(on="skip-read", line=asked, since=world.EARLY))
    kept = skipping.skipped(checkout, world.SLUG, word)
    task: Task = world.read(checkout).task
    assert (kept.skip, task.hold) == (word, world.INTERVIEW)


def test_the_commands_print_their_outcome_and_refuse_with_exit_1(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "cmd")
    world.task(checkout)
    world.sheet(checkout, world.SMALL)
    ran = lem("criteria", "approve", world.SLUG, "--small", cwd=checkout)
    assert (ran.code, ran.envelope()["ok"]) == (0, True)
    again = lem("criteria", "approve", world.SLUG, "--small", cwd=checkout)
    refusal = again.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert (again.code, refusal["code"]) == (1, "approved")
    wrong = lem(
        "criteria", "approve", world.SLUG, "--read", "--file", "x", cwd=checkout
    )
    assert wrong.code == 2
    changed = lem(
        "criteria", "change", world.SLUG, "--pairs", "--words", "x", cwd=checkout
    )
    assert changed.code == 2
    listed = lem("decisions", "list", world.SLUG, cwd=checkout)
    assert (listed.code, listed.result()) == (0, [])
    pending = lem("decisions", "pending", cwd=checkout)
    assert pending.result() == {"waiting": [], "parked": [], "ended": []}
