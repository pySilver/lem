"""The pull request of a task that runs without the owner (criteria 3 and 4 of
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 2).

The task `export-notes-in-order` that the key `--auto` opened, and a night's task, new or of Lem
0.4.26, reach their pull request through `lem land propose` (`app/landing/propose.py:act`, with
the facts only git shows given as the gates read them): the pull request carries the label
`autonomous`, its text opens with the line that it ran without the owner from its start and that
the merge is his, with green or not green directly below it, and the push's write writes his
merge mark, so that who merges is the owner. The merge rule refuses the merge agent's merge of a
task that runs without him, mark or not. A task that runs with him gets none of it.
"""

import dataclasses
from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import body
from lem.addons.inbox.source import RowFacts
from lem.app.landing import (
    frame,
    merge_notes,
    propose_onto,
    propose_push,
    propose_seen,
)
from lem.app.landing import propose as land_propose
from lem.app.landing.propose_picture import Picture
from lem.model.landing import merge, propose
from lem.model.landing.propose_facts import Facts
from lem.model.owner import waiting
from lem.model.owner.looks import Look, MergeBasis
from lem.model.task import merge_mark
from lem.records.decisions import Taken
from lem.store import tasks
from unit.landing.merges import BY_MERGER, facing, opened
from unit.landing.worlds import (
    BRANCH,
    MOMENT,
    PREPARED,
    SEEN,
    TIP,
    task,
    world,
)
from unit.owner import looked
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record

SLUG = "export-notes-in-order"
LINE = "Autonomous: it ran without the owner from its start; the merge is the owner's."
TITLE = "feat: the export keeps the notes in their order"
NIGHT = date(2026, 12, 7)
VERDICTS = ("**Green.**", "**Not green.**")


def way(record: Record, **fields: object) -> Record:
    """`record` as the task `export-notes-in-order`, with the task's `fields` over it."""
    return replace(record, task=replace(record.task, slug=SLUG, **fields))


def keyed(record: Record) -> Record:
    """`record` as the open of `/lem new ... --auto` writes it (`app/tasks/opening.py`)."""
    opened_at = record.task.opened
    return way(record, autonomous=True, mode="alone", mode_since=opened_at)


def nights(record: Record) -> Record:
    """`record` as a night's open of this release writes it."""
    return replace(keyed(record), task=replace(keyed(record).task, night=NIGHT))


def old_nights(record: Record) -> Record:
    """`record` as a night's open of Lem 0.4.26 wrote it: no `autonomous`, the night's word."""
    opened_at = record.task.opened
    return way(record, night=NIGHT, mode="alone", mode_since=opened_at)


def with_owner(record: Record) -> Record:
    """`record` as a task that runs with the owner."""
    return way(record)


def went_alone_later(record: Record) -> Record:
    """`record` as a task of Lem 0.4.26 that went alone by his word an hour after its open,
    with the mark his "go alone" wrote."""
    later = record.task.opened + timedelta(hours=1)
    gone = way(record, mode="alone", mode_since=later)
    return merge_mark.marked(gone, merge_mark.GO_ALONE, later)


type Way = Callable[[Record], Record]

WAYS: dict[str, Way] = {
    "auto": keyed,
    "night": nights,
    "legacy-night": old_nights,
}


@dataclasses.dataclass(frozen=True)
class Proposed:
    """What one `lem land propose` left: the task's record, and the forge."""

    record: Record
    forge: LocalForge
    git: ModelGit


def pictured(tmp_path: Path) -> Picture:
    """The picture of the explainer page of `TIP` in round 1, as the landing's builder made it
    before the proposal (`propose_picture.picture_ready`); the forge checks only its file."""
    path = tmp_path / "explainer.png"
    path.write_bytes(b"png")
    page = f".lem/state/tasks/{SLUG}/explainer/{TIP}/explainer.html"
    return Picture(path=path, tip=TIP, round=1, page=page)


def proposed(tmp_path: Path, made: Record, monkeypatch: pytest.MonkeyPatch) -> Proposed:
    """`lem land propose` of the record `made`, its tip on origin as Lem pushed it, with the
    facts only git shows given as the gates read them, and the picture of its explainer page
    made."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    space = workspace(tmp_path)
    record = tasks.create(space.state, made)
    monkeypatch.setattr(
        propose_seen, "gathered", lambda _context, _notes: Facts(notes="none\n")
    )
    monkeypatch.setattr(propose_onto, "seen", lambda _context: False)
    picture = pictured(tmp_path)
    monkeypatch.setattr(land_propose, "picture_ready", lambda _context: picture)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=world(remote=TIP, remote_in_tip=True),
    )
    land_propose.act(context, title=TITLE, notes="notes.md")
    return Proposed(record=tasks.read(space.state, SLUG), forge=forge, git=git)


def text_lines(done: Proposed) -> list[str]:
    """The lines of the text of the pull request the forge holds."""
    (pull,) = done.forge.pulls.values()
    return pull.body.splitlines()


# ---- criterion 3: the label and the first line ----


@pytest.mark.parametrize("made", WAYS.values(), ids=WAYS.keys())
def test_a_task_without_the_owner_from_its_start_gets_the_label_and_the_first_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, made: Way
) -> None:
    done = proposed(tmp_path, made(task(**PREPARED)), monkeypatch)
    (pull,) = done.forge.pulls.values()
    lines = text_lines(done)
    assert (getattr(pull, "labels", ()), lines[0]) == (("autonomous",), LINE)
    label = done.forge.labels["autonomous"]
    assert (label.color, len(label.description) <= 100) == ("5319e7", True)
    assert lines[1] == ""
    assert lines[2].startswith(VERDICTS)
    assert not any(line.startswith("It ran without the owner from") for line in lines)


def test_a_task_with_the_owner_has_no_label_and_its_text_opens_with_the_verdict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    done = proposed(tmp_path, with_owner(task(**PREPARED)), monkeypatch)
    (pull,) = done.forge.pulls.values()
    assert pull.labels == ()
    assert done.forge.labels == {}
    lines = text_lines(done)
    assert lines[0].startswith(VERDICTS)
    assert LINE not in lines
    assert done.record.task.owner_review is None


def test_a_task_that_went_alone_in_its_middle_keeps_the_line_with_its_moment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    done = proposed(tmp_path, went_alone_later(task(**PREPARED)), monkeypatch)
    (pull,) = done.forge.pulls.values()
    assert pull.labels == ("autonomous",)
    lines = text_lines(done)
    assert lines[0].startswith(VERDICTS)
    assert LINE not in lines
    stamp = (MOMENT + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M UTC")
    assert f"It ran without the owner from {stamp}." in lines


def test_an_adopted_pull_request_without_the_label_is_edited_to_carry_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    done = proposed(tmp_path, keyed(task(**PREPARED)), monkeypatch)
    (pull,) = done.forge.pulls.values()
    landing = done.record.landing
    assert landing is not None and landing.proposed is not None
    found = replace(
        SEEN,
        number=pull.number,
        url=pull.url,
        title=pull.title,
        body=pull.body,
        labels=pull.labels,
    )
    adopting = propose.Proposal(push=False, adopt=found, proposed=landing.proposed)
    context = frame.Context(
        ports=fake_ports(done.git, done.forge),
        workspace=workspace(tmp_path),
        record=done.record,
        world=world(),
    )
    words = (pull.title, pull.body)
    propose_push.pulled(context, adopting, words)
    assert done.forge.edits == []
    done.forge.unlabel(pull.number, "autonomous")
    bare = replace(adopting, adopt=replace(found, labels=()))
    propose_push.pulled(context, bare, words)
    assert done.forge.edits == [pull.number]
    assert done.forge.pulls[pull.number].labels == ("autonomous",)


# ---- criterion 4: the owner's merge ----


@pytest.mark.parametrize("made", WAYS.values(), ids=WAYS.keys())
def test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, made: Way
) -> None:
    done = proposed(tmp_path, made(task(**PREPARED)), monkeypatch)
    assert done.record.task.owner_review == MOMENT
    mark = done.record.task.decisions[-1]
    assert isinstance(mark, Taken)
    assert (mark.by, mark.what, mark.why) == (
        "owner",
        "who merges the task",
        "autonomous",
    )
    landing = done.record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.who_acts == "owner"
    lines = text_lines(done)
    assert (
        "The owner reviews this one before the merge: it ran without him from its start."
        in lines
    )
    assert "The owner reviews this one before the merge, by his word." not in lines


def test_a_mark_already_there_stays_as_it_is() -> None:
    before = went_alone_later(task(**PREPARED))
    after = merge_mark.autonomous(before, MOMENT + timedelta(hours=5))
    assert after.task.owner_review == before.task.owner_review
    assert after.task.decisions == before.task.decisions
    assert (
        merge_mark.autonomous(with_owner(task(**PREPARED)), MOMENT).task.owner_review
        is None
    )


@pytest.mark.parametrize("made", WAYS.values(), ids=WAYS.keys())
def test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not(
    made: Way,
) -> None:
    plain = opened()
    assert merge.authority(plain, facing()) is None
    unmarked = made(plain)
    assert unmarked.task.owner_review is None
    refused = merge.merger_refusal(unmarked, facing(), BY_MERGER)
    assert (None if refused is None else refused.code) == "merger-rule"
    why = merge.authority(unmarked, facing())
    assert why == "the task ran without the owner, so he reviews it before the merge"
    assert merge.due(unmarked, facing()).by == "owner"
    marked = merge_mark.autonomous(unmarked, MOMENT)
    assert merge.authority(marked, facing()) == merge.WITHOUT
    assert merge_notes.wanted(marked, None) == (
        "The owner reviews this one before the merge: it ran without him from its start.",
    )


@pytest.mark.parametrize("made", WAYS.values(), ids=WAYS.keys())
def test_his_inbox_question_says_it_ran_without_him_and_not_his_word(made: Way) -> None:
    found = looked.opened(proposed=looked.proposed(), reads=(looked.read("call"),))
    marked = merge_mark.autonomous(made(found.record), MOMENT)
    basis = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    seen = Look(record=marked, basis=basis)
    rows = waiting.rows((seen,), now=looked.LATER)
    merge_row = next(row for row in rows if row.kind == "merge")
    facts = RowFacts(row=merge_row, look=seen, claude=None, now=looked.LATER)
    said = body.merge_said(facts)
    assert f"The merge is the owner's: {merge.WITHOUT}." in said
    assert merge.REVIEWS not in said
