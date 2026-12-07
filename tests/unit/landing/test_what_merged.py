"""The list of what merged, on the landing's side (`model/landing/merged_read.py`): each read's
own review file, the read a merge followed by the base its record names, the review file
carried over a clean rebase, retention that counts a careful merge's days as any other task's,
and the two releases' forms of `Landing` and `MergeRead`."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.model.landing import carry, merged_read, mergeread, reconcile_coverage
from lem.model.landing.reconcile import Trees
from lem.records.journal.task import OwnerAct
from lem.records.landing.record import Landing
from lem.store.retention import careful_merge, rules
from unit.landing.releases import LandingOf043, MergeReadOf043
from unit.landing.worlds import (
    BASE,
    CHECKED,
    MERGED,
    MOMENT,
    OPENED,
    READ,
    TIP,
    TREE,
    task,
    world,
)

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record

RIGHT = "The change is right; one note: the help line of restart is terse."
TREE_A = "a" * 40
TREE_B = "f" * 40
BASE_A = "2" * 40
BASE_B = "3" * 40
REVERTED = "4" * 40
MERGE_READ = replace(
    READ, base=BASE_A, base_tree=TREE_A, why=RIGHT, review="merge-review-on-a.md"
)
CALL_READ = replace(
    READ,
    base=BASE_B,
    base_tree=TREE_B,
    verdict="call",
    base_call="safe",
    why="Confirm the phone layout.",
    review="merge-review-on-b.md",
    at=MOMENT + timedelta(minutes=5),
)
KEEP = timedelta(days=30)


def careful_landed(**landing: object) -> Record:
    """A careful task the merge agent merged, with the landing's `landing` over it."""
    proposed = replace(OPENED["proposed"], careful=True)
    fields = {
        **OPENED,
        "phase": "ended",
        "proposed": proposed,
        "reads": (replace(READ, why=RIGHT),),
        "merged": replace(MERGED, base_read=BASE),
        **landing,
    }
    return task("landed", **fields)


def marked(record: Record, *, now: datetime) -> Record:
    """`record` with the owner's Seen as `lem task seen` of Lem 0.4.16 wrote it: its moment
    on the landing, and his act in the journal."""
    landing = replace(record.landing or Landing(), seen=now)
    entry = OwnerAct(at=now, act="seen", via="session")
    return replace(record, landing=landing, journal=(*record.journal, entry))


def test_each_read_names_a_review_file_of_its_own() -> None:
    landing = task("open", **OPENED).landing or Landing()
    first = merged_read.reviewed(landing, replace(READ, dispatch=1))
    assert first.review == f"merge-review-{TIP[:12]}-{BASE[:12]}-1-1-1.md"
    asked_again = merged_read.reviewed(
        replace(landing, reads=(first,)), replace(READ, dispatch=1)
    )
    assert asked_again.review == f"merge-review-{TIP[:12]}-{BASE[:12]}-1-1-2.md"
    later = merged_read.reviewed(
        replace(landing, round=2, reads=(first, asked_again)), replace(READ, dispatch=2)
    )
    assert later.review == f"merge-review-{TIP[:12]}-{BASE[:12]}-2-2-1.md"


def test_the_read_a_merge_followed_is_the_merge_on_the_base_its_record_names() -> None:
    # The plan talk's question 5: a merge read on tree A, a call read with a safe base on
    # tree B, and a revert of the base back to tree A, where the merge goes.
    landing = Landing(
        phase="open",
        checked=replace(CHECKED, base=BASE_A),
        proposed=OPENED["proposed"],
        reads=(MERGE_READ, CALL_READ),
    )
    merged = replace(MERGED, parent=REVERTED, base_merged=REVERTED)
    judged = reconcile_coverage.judged(
        landing, merged, Trees(checks=TREE_A, parent=TREE_A), "main"
    )
    landed = replace(landing, merged=replace(merged, base_read=judged.read))
    assert merged_read.followed(landed) == MERGE_READ
    assert mergeread.latest(landing) == CALL_READ


def test_with_no_base_named_the_newest_merge_of_the_merged_head_is_followed() -> None:
    older = replace(MERGE_READ, why="An older merge.")
    landing = Landing(reads=(older, MERGE_READ, CALL_READ), merged=MERGED)
    assert merged_read.followed(landing) == MERGE_READ
    assert merged_read.followed(Landing(reads=(MERGE_READ,))) is None
    assert merged_read.followed(Landing(reads=(CALL_READ,), merged=MERGED)) is None


def test_a_read_carried_over_a_clean_rebase_keeps_its_review_file() -> None:
    read = replace(MERGE_READ, tip="5" * 40)
    carried = carry.moved(read, world(), (read,))
    assert (carried.tip, carried.review) == (TIP, MERGE_READ.review)


def test_retention_counts_a_careful_merges_days_as_any_tasks() -> None:
    # Nothing waits on the Seen: an unseen careful merge grows old as any landed task, and a
    # Seen, an entry of the journal, is only its newest moment.
    record = careful_landed()
    later = record.task.since + KEEP + timedelta(days=1)
    assert careful_merge.merged_careful(record)
    assert rules.call_of(record, later) == "old"
    said = record.task.since + KEEP
    saw = marked(record, now=said)
    assert rules.call_of(saw, said - timedelta(days=1)) == "young"
    assert rules.call_of(saw, said + timedelta(days=1)) == "old"
    assert rules.call_of(task("landed", **{**OPENED, "merged": MERGED}), later) == "old"


def test_an_old_task_keeps_no_review_file_of_a_read() -> None:
    record = careful_landed(reads=(MERGE_READ,))
    cleared = rules.cleared(record).landing or Landing()
    assert [read.review for read in cleared.reads] == [None]


OLD_LANDED = (
    b'{"round":1,"relands":0,"phase":"ended",'
    b'"proposed":{"tip":"' + TIP.encode() + b'","base":"' + BASE.encode() + b'",'
    b'"green":true,"careful":true,"who_acts":"merger","at":"2026-11-25T10:00:00Z"},'
    b'"reads":[{"tip":"' + TIP.encode() + b'","base":"' + BASE.encode() + b'",'
    b'"base_tree":"' + TREE.encode() + b'","verdict":"merge","why":"It is right.",'
    b'"by":"claude/opus:high","brief":"merge-brief-1.md","dispatch":1,'
    b'"at":"2026-11-25T10:00:00Z"}],'
    b'"merged":{"by":"merger","via":"server","commit":"' + b"c" * 40 + b'",'
    b'"merged_head":"' + TIP.encode() + b'","parent":"' + BASE.encode() + b'",'
    b'"destination":"main","base_merged":"' + BASE.encode() + b'",'
    b'"base_read":"' + BASE.encode() + b'","at":"2026-11-25T10:05:00Z"}}'
)


def test_a_landed_landing_of_lem_0_4_3_reads_with_no_seen_and_no_review_file() -> None:
    landing = msgspec.json.decode(OLD_LANDED, type=Landing)
    assert landing.seen is None
    assert [read.review for read in landing.reads] == [None]
    followed = merged_read.followed(landing)
    assert followed is not None
    assert followed.why == "It is right."
    assert careful_merge.merged_careful(replace(task("landed"), landing=landing))


def test_the_landing_after_the_seen_holds_every_key_lem_0_4_3_reads() -> None:
    record = careful_landed(
        reads=(MERGE_READ,), merged=replace(MERGED, base_read=BASE_A)
    )
    saw = marked(record, now=MOMENT + timedelta(hours=5))
    landing = saw.landing or Landing()
    written = msgspec.json.encode(landing)
    old = msgspec.json.decode(written, type=LandingOf043)
    for key in msgspec.structs.fields(LandingOf043):
        if key.name != "reads":
            assert getattr(old, key.name) == getattr(landing, key.name), key.name
    for key in msgspec.structs.fields(MergeReadOf043):
        assert getattr(old.reads[0], key.name) == getattr(MERGE_READ, key.name)
    keys = msgspec.json.decode(written)
    assert keys["seen"] == "2026-11-25T15:00:00Z"
    assert keys["reads"][0]["review"] == MERGE_READ.review
    acts = [
        (entry.act, entry.via) for entry in saw.journal if isinstance(entry, OwnerAct)
    ]
    assert acts == [("seen", "session")]
