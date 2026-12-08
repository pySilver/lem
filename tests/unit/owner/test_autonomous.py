"""A task that runs without the owner, read from its record
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1; criteria 4 and 6):
its key `autonomous`, and the one rule that reads it (`model/owner/alone.py`), which the merge
rule of task 2 reads too; a part and a breaker's successor keep the way of the task before them,
and a record of Lem 0.4.26 reads with each of its keys kept at the next write. Each case reaches
the change through a name the base commit has too, so that it starts there and fails; the two
facts of `model/owner/way.py` have their own cases in `test_way.py`."""

from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
from msgspec.structs import replace

from fakes.records import record
from lem.app.tasks import opening
from lem.kernel import release
from lem.model.owner.alone import Alone, alone
from lem.model.task import part_record, resumes
from lem.model.task.parts import Part
from lem.records.criteria import Criteria
from lem.records.journal.task import StateNoted
from lem.store import places, tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.records.task import Task

SLUG = "export-notes-in-order"
OPEN = datetime(2026, 12, 6, 9, 0, tzinfo=UTC)
LATER = OPEN + timedelta(hours=2)


def task(**fields: object) -> Task:
    return record(SLUG, opened=OPEN, since=OPEN, **fields).task


def test_a_part_keeps_its_features_way() -> None:
    part = Part(slug=f"{SLUG}-1", ask="the first part", heading="The first part")
    keyed = task(autonomous=True, mode="alone", mode_since=OPEN)
    made = part_record.part_task(keyed, part, Criteria(), LATER)
    assert made.autonomous
    assert alone(made).alone
    went_alone = task(mode="alone", mode_since=LATER)
    old_part = part_record.part_task(went_alone, part, Criteria(), LATER)
    assert (old_part.autonomous, old_part.mode_since) == (False, LATER)
    assert alone(old_part).alone


def test_a_breakers_successor_keeps_the_way_and_its_open() -> None:
    keyed = task(autonomous=True, mode="alone", mode_since=OPEN)
    went_on = resumes.breaker_task(keyed, f"{SLUG}-2", 1, LATER)
    assert (went_on.autonomous, went_on.mode, went_on.mode_since) == (
        True,
        "alone",
        LATER,
    )
    with_him = resumes.breaker_task(task(), f"{SLUG}-2", 1, LATER)
    assert not alone(with_him).alone


# A task record as Lem 0.4.26 wrote it for a task the owner sent alone, plan only, in its
# middle: his word with its moment, the stop his word set, the reply Lem took as his word, a
# question his word withdrew, an approval without him and a hold on the plan; no `autonomous`.
OLD_TASK = {
    "slug": SLUG,
    "ask": "the export keeps the notes in their order",
    "opened": "2026-12-06T09:00:00Z",
    "status": "building",
    "since": "2026-12-06T11:00:00Z",
    "hold": {
        "kind": "owner",
        "on": "plan",
        "line": "the plan waits for the owner",
        "since": "2026-12-06T11:00:00Z",
    },
    "plan_only": True,
    "plan_only_word": True,
    "mode": "alone",
    "mode_since": "2026-12-06T10:00:00Z",
    "criteria": {
        "approvals": [
            {
                "number": 1,
                "at": "2026-12-06T10:30:00Z",
                "by": "alone",
                "size": "full",
                "why": "approved alone",
                "digest": "d",
                "criteria": [],
            }
        ]
    },
    "asks": [
        {
            "id": "q1-20261206T093000Z",
            "kind": "line",
            "path": "ask/q1-20261206T093000Z/question.md",
            "digest": "d",
            "title": "The empty cell",
            "thread": SLUG,
            "idempotency_key": f"lem-{SLUG}-q1-20261206T093000Z",
            "asked": "2026-12-06T09:30:00Z",
            "questions": [
                {
                    "number": 1,
                    "block": "question",
                    "prompt": "Keep an empty cell for a missing note?",
                    "options": ["Yes", "No"],
                    "recommended": "Yes",
                    "state": "withdrawn",
                    "went_alone": True,
                }
            ],
        }
    ],
    "heard": ["msg_go_alone"],
}


def kept(old: object, new: object) -> bool:
    """Whether each key of `old`, at every depth, is in `new` with its value."""
    if isinstance(old, dict) and isinstance(new, dict):
        return all(key in new and kept(old[key], new[key]) for key in old)
    if isinstance(old, list) and isinstance(new, list):
        return len(old) == len(new) and all(map(kept, old, new, strict=True))
    return old == new


def noted(before: Record) -> Record:
    entry = StateNoted(
        at=LATER, status=before.task.status, line="a write of this release"
    )
    return replace(before, journal=(*before.journal, entry))


def test_a_record_of_lem_0_4_26_reads_and_its_next_write_keeps_each_old_key(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path).state
    folder = places.task_folder(state, SLUG)
    folder.mkdir(parents=True)
    old = {"schema": 1, "release": release.running(), "revision": 1, "task": OLD_TASK}
    (folder / "task.json").write_bytes(msgspec.json.encode(old))
    read = tasks.read(state, SLUG).task
    assert (read.autonomous, alone(read)) == (
        False,
        Alone(alone=True, by="word", plan_only=True),
    )
    tasks.update(state, SLUG, noted, 1)
    written = msgspec.json.decode((folder / "task.json").read_bytes())
    assert kept(OLD_TASK, written["task"])
    assert "autonomous" not in written["task"]


class WordOfBefore(msgspec.Struct, frozen=True, kw_only=True):
    """The keys of a task by which Lem 0.4.26 tells that it goes alone by the owner's word,
    which reads past every key it does not know."""

    mode: Literal["with-owner", "alone"] = "with-owner"
    mode_since: datetime | None = None


def test_lem_0_4_26_reads_a_task_the_key_opened_as_one_sent_alone(
    tmp_path: Path,
) -> None:
    words = "the export keeps the notes in their order"
    asked = opening.Asked(slug=SLUG, ask=words, auto=True)
    made = opening.fresh(workspace(tmp_path), asked, None, OPEN)
    written = msgspec.json.decode(tasks.encode(made))["task"]
    assert written["autonomous"] is True
    old = msgspec.json.decode(msgspec.json.encode(written), type=WordOfBefore)
    assert (old.mode, old.mode_since) == ("alone", OPEN)
