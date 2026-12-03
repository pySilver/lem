"""A careful change the merge agent merged, on the board (criterion 6): no row of Waits for you,
the task in Done as any landed task, and the merge review on the task's Overview from the
read's own file, before and after the owner's Seen (`Landing.seen`, which Lem 0.4.16 writes)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views import previews, standing
from lem.board.views.panel import merged, overview
from lem.board.views.panel import waiting as panel_waiting
from lem.board.views.waits.view import waits
from lem.board.views.world import Seen
from lem.model.owner import waiting
from lem.records.landing.record import Landing
from unit.board.views.small import world
from unit.owner.merged_tasks import NOW, REVIEW, RIGHT, landed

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


def test_a_careful_merge_waits_for_nothing_and_the_task_stays_done() -> None:
    seen = shown(landed())
    assert waits(world(seen, now=NOW)).stacks == ()
    rows = waiting.rows((seen.merge_look(),), now=NOW)
    assert rows == ()
    assert standing.standing(seen, rows).column == "done"
    assert panel_waiting.waits_for(seen, rows) is None


def test_the_overview_shows_the_review_the_merge_followed_before_and_after_the_seen() -> (
    None
):
    seen = shown(landed())
    card = merged.review(world(seen, now=NOW), seen)
    assert card is not None
    assert (card.head, card.why, card.calls) == (merged.HEAD, RIGHT, False)
    assert RIGHT in card.text.text
    after = shown(saw(landed()))
    assert merged.review(world(after, now=NOW), after) == card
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
