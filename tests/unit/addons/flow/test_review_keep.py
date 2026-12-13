"""The writes of the owner's pick in a repository's review: his Keep writes one reviewer item for
that finding alone and starts no task, and his Drop writes his no in the day's record, so that no
review asks that finding again (`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 2,
criteria 3 and 4).

The records are written by the app's own add, verdict and review, as part 1's case writes them
(`test_repository_review.py`); the pick by `review_keep.kept` and `review_keep.dropped`, under the
records' lock as their caller holds it, with the `MESSAGE/KEY` of the question he answered
(decision 3), his note and the review's day in one `review_keep.Answer`. That a later judge
refutes a dropped change found again is the judge's read of rule 1 of `prompts/proposals.md`,
which no unit case runs: this case shows the record that rule reads, the drop that `lem proposals
list` gives, and that the next review asks no dropped finding.
"""

import datetime as dt
from typing import TYPE_CHECKING

from lem.addons.proposals import (
    days,
    heads,
    listing,
    review_findings,
    review_keep,
    review_sent,
)
from lem.addons.proposals.listed import DroppedOne
from lem.store import reviewer_items, tasks
from unit.addons.flow.test_repository_review import MON, TUE, Lem

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.record import Kind

FRI = dt.date(2026, 12, 18)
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
    """The files of the reviewer's backlog folder."""
    return sorted((lem.state / reviewer_items.BACKLOG).glob("*.md"))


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

    item = reviewer_items.file_of(lem.state, passed_path(lem, kept))
    assert why is None
    assert backlog(lem) == [item]
    head = heads.read(item)
    assert head.proposals == (kept,)
    assert head.worth == "later"
    assert note in item.read_text("utf-8")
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
