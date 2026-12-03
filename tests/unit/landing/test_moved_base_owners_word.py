"""A merge that is the owner's by his word ("I review this one") or by his settings
(`branch.land = "owner"`) stays his when origin's base moves, also when the merge agent's read
said `merge`: `lem land next` names his merge, and his rows and his Inbox question stay. A
merge that was the merge agent's still waits for a fresh read. The records are of today's
form, and the cases name only what the app had before the kept read."""

from msgspec.structs import replace

from lem.model.landing import merge, phases
from lem.model.owner import merging
from lem.model.owner.looks import Look
from unit.landing.merges import facing, moved, opened
from unit.landing.moved_owner import LAND_OWNER, T1, T2, kinds, stays, stays_his
from unit.landing.worlds import MOMENT

# ---- criterion 2: his word or his settings ----


def test_a_merge_he_said_he_reviews_stays_his_when_the_base_moves() -> None:
    record = opened()
    record = replace(record, task=replace(record.task, owner_review=MOMENT))
    assert merge.authority(record, facing(), verdict=False) == merge.REVIEWS
    stays_his(record, facing(), moved())


def test_a_merge_his_settings_give_him_stays_his_when_the_base_moves() -> None:
    record = opened()
    before = facing(rules=LAND_OWNER)
    assert merge.authority(record, before, verdict=False) == merge.LAND_OWNER
    stays_his(record, before, moved(rules=LAND_OWNER))


def test_a_merge_he_reviews_keeps_his_row_and_question_when_the_base_moves() -> None:
    record = opened()
    record = replace(record, task=replace(record.task, owner_review=MOMENT))
    stays(record, T1, T2)


def test_a_merge_his_settings_give_him_keeps_his_row_and_question_when_the_base_moves() -> (
    None
):
    owners = replace(T1, land="owner")
    stays(opened(), owners, replace(T2, land="owner"))


# ---- criterion 4, kept as today: a merge that was the merge agent's ----


def test_a_merge_that_was_the_merge_agents_takes_a_fresh_read_on_a_moved_base() -> None:
    record = opened()
    assert merge.due(record, facing()).by == "merger"
    assert phases.due(record, moved()).step == "merge-review"


def test_a_merge_of_the_merge_agents_waits_for_its_read_on_a_moved_base() -> None:
    on_moved = Look(record=opened(), basis=T2)
    assert merging.merge_wait(on_moved) == "reads"
    assert kinds(on_moved) == []
