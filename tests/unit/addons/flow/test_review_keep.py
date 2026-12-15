"""The writes of the owner's pick in a repository's review: his Keep writes one item for that
finding alone into the backlog folder of the checkout, `docs/backlog`, writes over no file of his
there, and starts no task, and his Drop writes his no in the day's record, so that no review asks
that finding again (`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 2, criteria 3 and
4; `docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, criterion 1). The copy the Keep
writes for the release before is the case of `tests/contract/test_review_read_by_release.py`.

The records are written by the app's own add, verdict and review, as part 1's case writes them
(`test_repository_review.py`); the pick by `review_keep.kept` and `review_keep.dropped`, under the
records' lock as their caller holds it, with the `MESSAGE/KEY` of the question he answered
(decision 3), his note and the review's day in one `review_keep.Answer`. That a later judge
refutes a dropped change found again is the judge's read of rule 1 of `prompts/proposals.md`,
which no unit case runs: this case shows the record that rule reads, the drop that `lem proposals
list` gives, and that the next review asks no dropped finding.

An item his Keep wrote on release 0.4.34 is in the reviewer's folder alone, and his finding names it
there: the board's look moves it into the backlog folder once, where the page shows it under Later,
and leaves each old proposal file of that folder where it is (decision 7 of the plan of
2026-12-14). Its record is made here as this release's Keep writes it, then put in the form of
0.4.34, whose Keep wrote the same bytes.
"""

import datetime as dt
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from fixtures.board.moments import NOW
from lem.addons.inbox import kept_moves
from lem.addons.proposals import (
    days,
    heads,
    item_files,
    judging,
    listing,
    note_writes,
    review_findings,
    review_keep,
    review_sent,
)
from lem.addons.proposals.listed import DroppedOne
from lem.board.views.backlog import groups
from lem.board.views.backlog.read import read
from lem.board.views.world import Place
from lem.store import places, reviewer_items, tasks
from unit.addons.flow.test_repository_review import MON, TUE, Lem

if TYPE_CHECKING:
    from lem.addons.proposals.record import Kind

FRI = dt.date(2026, 12, 18)
# The backlog folder of the checkout, where the owner's Keep writes its item.
FOLDER = "docs/backlog"
# The finding of criterion 3, and the one of criterion 4.
TWO_MESSAGES = "The retro sends two messages for one run"
GONE_FILE = "The night names a file that no longer exists"


def reviewed_on_monday(lem: Lem, kind: Kind, moves: tuple[str, ...]) -> list[str]:
    """Monday's run of `kind` that proposes `moves`, each passed with a harm one lower than the
    one before, and Monday's review of them, which the Inbox took; the `MESSAGE/KEY` of each
    question, in the order of `moves`."""
    found = lem.ran(kind, MON, moves)
    harms = range(len(found) + 1, 1, -1)
    lem.judged(MON, dict(zip(found, harms, strict=True)))
    told = lem.told(MON)
    assert told.went == "review", told
    entry = review_sent.read(lem.state).current
    assert entry is not None
    assert entry.asked == found
    return [f"{entry.message}/{one.key}" for one in entry.findings]


def passed_path(lem: Lem, name: str) -> str:
    """The path of the item that the pass of Monday's proposal `name` names in its record."""
    named = review_findings.read(lem.state).of(name)
    assert named is not None
    kind = named.kind
    assert kind is not None
    record = days.read(days.path_of(lem.state, kind, MON), kind)
    assert record is not None
    number = int(name.rsplit("#", 1)[1])
    (passed,) = (one for one in record.passed if one.number == number)
    return passed.item_path


def state_of(lem: Lem, name: str) -> str:
    """The review state of the finding `name`."""
    named = review_findings.read(lem.state).of(name)
    assert named is not None
    return named.state


def backlog(lem: Lem) -> list[Path]:
    """The files of the backlog folder of the checkout."""
    return sorted((lem.checkout / FOLDER).glob("*.md"))


def item_of(lem: Lem, name: str) -> Path:
    """The file in the backlog folder of the checkout of the item that the pass of Monday's
    proposal `name` names."""
    return lem.checkout / FOLDER / Path(passed_path(lem, name)).name


def test_his_keep_writes_one_item_for_that_finding_alone_and_starts_no_task(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    keys = reviewed_on_monday(lem, "retro", (TWO_MESSAGES, "Wait for the port"))
    kept, other = (one.name for one in review_findings.open_of(lem.state))
    note = "after the export task lands"
    monday_keep = review_keep.Answer(pick=keys[0], review=MON, note=note)
    other_pick = review_keep.Answer(pick="msg_9/q-1", review=TUE)

    with reviewer_items.held(lem.state):
        why = review_keep.kept(lem.state, kept, monday_keep, TUE)

    item = item_of(lem, kept)
    assert why is None
    assert backlog(lem) == [item]
    head = heads.read(item)
    assert head.proposals == (kept,)
    assert head.worth == "later"
    assert note in item.read_text("utf-8")
    # His notes of a told thread find the kept item there, never its copy.
    shelf = note_writes.shelf_of(lem.state, TUE, noting=True)
    assert shelf.item_of(kept) == item
    assert state_of(lem, kept) == "kept"
    assert [one.name for one in review_findings.open_of(lem.state)] == [other]
    assert tasks.every(lem.state) == ()
    written = item.read_bytes()

    with reviewer_items.held(lem.state):
        again = review_keep.kept(lem.state, kept, monday_keep, TUE)

    assert again is None
    assert backlog(lem) == [item]
    assert item.read_bytes() == written

    # A Keep cut off after its write of the findings: the next call with the same pick
    # writes the item that is missing.
    item.unlink()
    with reviewer_items.held(lem.state):
        finished = review_keep.kept(lem.state, kept, monday_keep, TUE)

    assert finished is None
    assert backlog(lem) == [item]
    assert heads.read(item).proposals == (kept,)

    # A pick of another question on the same finding is no write, and says why.
    with reviewer_items.held(lem.state):
        refused = review_keep.kept(lem.state, kept, other_pick, TUE)

    assert isinstance(refused, str)
    assert refused
    assert backlog(lem) == [item]
    assert state_of(lem, kept) == "kept"
    assert tasks.every(lem.state) == ()

    # A file of his at the path of the other finding's item: the Keep writes over it no
    # byte, writes no item, and leaves the finding open.
    his = item_of(lem, other)
    mine = b"# The port, in my own words\n"
    his.write_bytes(mine)
    with reviewer_items.held(lem.state):
        over = review_keep.kept(
            lem.state, other, review_keep.Answer(pick=keys[1], review=MON), TUE
        )

    assert isinstance(over, str)
    assert his.read_bytes() == mine
    assert backlog(lem) == sorted((item, his))
    assert [one.name for one in review_findings.open_of(lem.state)] == [other]


def test_his_drop_records_his_no_and_no_review_asks_that_finding_again(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    keys = reviewed_on_monday(
        lem, "night", (GONE_FILE, "Wait for the port", "Retry the fetch")
    )
    gone, *others = (one.name for one in review_findings.open_of(lem.state))
    note = "the file moved in the reshape, and the night reads the new one"

    with reviewer_items.held(lem.state):
        why = review_keep.dropped(
            lem.state,
            gone,
            review_keep.Answer(pick=keys[0], review=MON, note=note),
            TUE,
        )

    assert why is None
    (drop,) = listing.listed(lem.state).dropped
    assert isinstance(drop, DroppedOne)
    assert (drop.name, drop.said, drop.day) == (gone, note, TUE)
    assert drop.item_path == passed_path(lem, gone)
    assert state_of(lem, gone) == "dropped"
    assert [one.name for one in review_findings.open_of(lem.state)] == others
    assert backlog(lem) == []

    due = lem.reviewed(FRI)

    assert due.due == "review"
    assert [one.name for one in due.findings] == others


def kept_on_the_release_before(lem: Lem) -> tuple[str, Path]:
    """Monday's review, whose first finding the owner kept on release 0.4.34, in its form: the
    Keep's item in the reviewer's folder alone, and his finding and its pass naming it there;
    the finding's name, and the item's file there."""
    keys = reviewed_on_monday(lem, "retro", (TWO_MESSAGES, "Wait for the port"))
    kept, _ = (one.name for one in review_findings.open_of(lem.state))
    with reviewer_items.held(lem.state):
        why = review_keep.kept(
            lem.state, kept, review_keep.Answer(pick=keys[0], review=MON), TUE
        )
    assert why is None
    item = item_of(lem, kept)
    old = item_files.recorded(item.name)
    item.unlink()
    found = review_findings.read(lem.state)
    every = tuple(
        msgspec.structs.replace(one, item_path=old) if one.name == kept else one
        for one in found.findings
    )
    review_findings.write(lem.state, msgspec.structs.replace(found, findings=every))
    path = days.path_of(lem.state, "retro", MON)
    record = days.read(path, "retro")
    assert record is not None
    passed = tuple(
        msgspec.structs.replace(one, item_path=old) if one.number == 1 else one
        for one in record.passed
    )
    days.write(path, msgspec.structs.replace(record, passed=passed))
    assert passed_path(lem, kept) == old
    return kept, reviewer_items.file_of(lem.state, old)


def later(lem: Lem) -> list[str]:
    """The path of each item the board's backlog page shows under Later."""
    place = Place(repo="shop", base="main", path=str(lem.checkout))
    shelved = read(lem.checkout, place, NOW)
    return [entry.path for entry in groups.worth_entries(shelved, "later")]


def test_an_item_kept_on_the_release_before_moves_into_the_backlog_once(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    kept, copy = kept_on_the_release_before(lem)
    written = copy.read_bytes()
    moved = f"{FOLDER}/{copy.name}"
    assert later(lem) == []

    problem = kept_moves.step(places.workspace(lem.checkout))

    assert problem is None
    item = lem.checkout / moved
    assert backlog(lem) == [item]
    assert item.read_bytes() == written
    # The release before still reads the kept cause there.
    assert copy.read_bytes() == written
    assert later(lem) == [moved]
    finding = review_findings.read(lem.state).of(kept)
    assert finding is not None
    assert (finding.state, finding.item_path) == ("kept", moved)
    assert judging.item_there(lem.state, finding)
    shelf = note_writes.shelf_of(lem.state, TUE, noting=True)
    assert shelf.item_of(kept) == item

    # Once: after the owner deletes the item, the next look writes nothing, and the
    # finding's item is gone, whatever the copy holds.
    item.unlink()
    again = kept_moves.step(places.workspace(lem.checkout))

    assert again is None
    assert backlog(lem) == []
    assert not judging.item_there(lem.state, finding)


def test_an_old_proposal_file_of_the_reviewers_folder_stays_where_it_is(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    _, copy = kept_on_the_release_before(lem)
    # An old proposal of the night, as the release before 0.4.34 filed one: its head names
    # its proposal, and no finding of the review keeps it.
    old = copy.parent / "proposal-night-2026-11-30-1.md"
    text = (
        "---\nworth: later\nwhere: src/app/export.py\nadded: 2026-11-30\nproposals:\n"
        "- 'night of 2026-11-30 #1'\n---\n# Retry the fetch\n"
    )
    old.write_text(text, "utf-8")
    assert heads.read(old).proposals == ("night of 2026-11-30 #1",)

    problem = kept_moves.step(places.workspace(lem.checkout))

    assert problem is None
    assert backlog(lem) == [lem.checkout / FOLDER / copy.name]
    assert old.read_text("utf-8") == text
    assert later(lem) == [f"{FOLDER}/{copy.name}"]
