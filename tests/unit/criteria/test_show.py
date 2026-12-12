"""The criteria as they stand: from the plan, or the fast track's `criteria.md`; against their
approval and each recorded change; kept in the record; their mark; and the personas' read and
its skip when each criterion names only the developer."""

from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from lem.app.criteria import approve, marks, persona, show, skipping, where
from lem.app.landing import pr_read
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import reads
from lem.model.landing import propose_criteria
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from lem.records.holds import OwnerHold
from lem.records.journal.task import CriteriaNoted
from lem.records.work import Span
from lem.store import places, tasks
from unit.criteria import world

if TYPE_CHECKING:
    from collections.abc import Callable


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
    stepped = PLANNED.replace('"None".\n', '"None".\n   1. Order 1043 has no note.\n')
    world.plan(checkout, stepped)
    assert refused(show.shown, checkout, world.SLUG).code == "criteria-differ"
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


def recorded_lines(checkout: Path) -> int:
    """How many Activity lines say the criteria were recorded."""
    journal = world.read(checkout).journal
    return sum(
        1
        for entry in journal
        if isinstance(entry, CriteriaNoted) and entry.event == "recorded"
    )


def test_the_take_writes_a_new_test_line_only_and_refuses_new_words(
    checkout: Path,
) -> None:
    approved(checkout)
    world.plan(checkout, PLANNED)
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


def test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on(
    tmp_path: Path,
) -> None:
    """A record that Lem 0.4.7's own code wrote (`lem criteria skip old-skip asked` of the tag
    v0.4.7, after the interview's span ended), two releases back and more. It reads, its row
    waits for the owner, and `lem criteria approved` shows it; `lem criteria skip`, a write,
    runs on, since no release stops a task (`docs/plans/2026-12-08-a-release-stops-no-task.md`,
    criterion 1)."""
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
    look = Look(record=held, session=Session(live=True, since=began.since))
    rows = waiting.rows((look,), now=began.since + timedelta(hours=1))
    assert [(row.kind, row.key) for row in rows] == [("held", f"held:{slug}")]
    assert lem("criteria", "approved", slug, cwd=checkout).code == 0
    skipped = lem("criteria", "skip", slug, "yes", cwd=checkout)
    assert skipped.code == 0, skipped
    after = world.read(checkout, slug)
    assert (after.release, after.task.criteria.skip) == ("0.4.7", "yes")
    assert after.task.hold == began


def test_a_task_of_the_night_takes_no_skip(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "night")
    world.task(checkout, night=date(2026, 12, 2))
    assert refused(skipping.skipped, checkout, world.SLUG, "yes").code == "skip-night"
    assert skipping.skipped(checkout, world.SLUG, "no").skip == "no"
