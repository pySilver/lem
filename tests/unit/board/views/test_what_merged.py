"""The list of what merged on the board (criterion 6): the row "Read what merged" of Waits for
you with the why of the read the merge followed and "Seen", the task still in Done, where the
owner answers it, and the merge review on the task's Overview from that read's own file, with
"Seen" until he gave it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views import previews, standing, where
from lem.board.views.panel import merged, overview
from lem.board.views.panel import waiting as panel_waiting
from lem.board.views.waits.view import waits
from lem.board.views.world import Seen
from lem.model.owner import waiting
from lem.records.landing.record import Landing
from unit.board.views.small import world
from unit.owner.merged_tasks import MERGED_AT, NOW, REVIEW, RIGHT, SLUG, landed

if TYPE_CHECKING:
    from lem.records.record import Record

TEXT = f"Verdict: merge.\n\n{RIGHT}\n"


def shown(record: Record, *, review: bool = True) -> Seen:
    """The task of `record` as the board reads it, with the read's review file or none."""
    files = (REVIEW,) if review else ()
    prose = ((REVIEW, TEXT),) if review else ()
    return Seen(record=record, files=files, prose=prose)


def saw(record: Record) -> Record:
    """`record` after the owner's Seen."""
    return replace(record, landing=replace(record.landing or Landing(), seen=NOW))


def test_waits_for_you_shows_what_merged_with_seen_and_the_task_stays_done() -> None:
    seen = shown(landed())
    found = waits(world(seen, now=NOW))
    assert len(found.stacks) == 1
    row = found.stacks[0].waits[0]
    assert (row.kind, row.verb, row.look, row.sub) == (
        "merged",
        "Read what merged",
        "done",
        RIGHT,
    )
    assert row.since.at == MERGED_AT
    assert row.acts is not None
    assert [(form.label, form.action) for form in row.acts.forms] == [
        ("Seen", f"/studio/shop/tasks/{SLUG}/seen")
    ]
    assert f"/lem seen {SLUG}" in row.where
    rows = waiting.rows((seen.merge_look(),), away=False, now=NOW)
    assert standing.standing(seen, rows).column == "done"
    told = panel_waiting.waits_for(seen, rows)
    assert told is not None
    assert told.where == where.where(seen, rows[0])
    assert waits(world(shown(saw(landed())), now=NOW)).stacks == ()


def test_the_overview_shows_the_review_the_merge_followed_and_seen_until_given() -> (
    None
):
    seen = shown(landed())
    card = merged.review(world(seen, now=NOW), seen)
    assert card is not None
    assert (card.head, card.why, card.calls) == (merged.HEAD, RIGHT, False)
    assert RIGHT in card.text.text
    assert card.seen is not None
    assert card.seen.label == "Seen"
    after = shown(saw(landed()))
    card_after = merged.review(world(after, now=NOW), after)
    assert card_after is not None
    assert card_after.seen is None
    assert REVIEW in previews.overview(seen)
    tab = overview.overview(world(seen, now=NOW), seen, (), standing_of(seen))
    assert tab.review == card


def test_no_card_for_a_merge_that_is_not_careful_or_a_read_with_no_file() -> None:
    plain = shown(landed(careful=False))
    assert merged.review(world(plain, now=NOW), plain) is None
    assert REVIEW not in previews.overview(plain)
    bare = shown(landed(), review=False)
    assert merged.review(world(bare, now=NOW), bare) is None


def standing_of(seen: Seen) -> standing.Standing:
    """Where the task of `seen` stands, with no row of what waits."""
    return standing.standing(seen, ())
