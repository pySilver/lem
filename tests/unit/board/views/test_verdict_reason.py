"""The board's reason for the merge agent's call of export-notes on a moved base (criterion 6 of
`docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`): the review card, the row of
Waits for you and the line of the activity give the merge agent's own reason, never the sentence
about the base; the activity still says that the moved base is safe, and the review card of a
read of another round still gives that read's sentence."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.activity import tell_merge
from lem.board.views.panel import review
from lem.board.views.waits import view as waits_view
from lem.board.views.world import Seen
from lem.model.owner import merges
from lem.records.journal.merge import ReadNoted
from unit.board.views.small import live, world
from unit.landing.export_notes import ON_MOVED, called, export_notes
from unit.landing.test_verdict_why import BASE_SAYS, CALL_SAYS
from unit.landing.worlds import MOMENT

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead

ROUND = "The commit that moved changes the export's format, so the checks run again."


def seen_of(*reads: MergeRead) -> Seen:
    """The task export-notes on the board, with its merge review's text, on 924d6c075."""
    record = export_notes(*reads)
    return Seen(
        record=record,
        prose=((review.NAME, "Verdict: call."),),
        session=live(),
        basis=ON_MOVED,
    )


def test_criterion_6_the_review_card_gives_the_merge_agents_reason() -> None:
    seen = seen_of(called())
    card = review.review(world(seen), seen)
    assert card is not None and card.calls
    assert card.why == CALL_SAYS


def test_criterion_6_the_row_of_waits_for_you_gives_the_merge_agents_reason() -> None:
    seen = seen_of(called())
    (row, _) = merges.merge_rows(seen.merge_look())
    assert (row.kind, row.why) == ("review", CALL_SAYS)
    found = [
        one for stack in waits_view.waits(world(seen)).stacks for one in stack.waits
    ]
    assert found[0].kind == "review"
    assert found[0].where.endswith(f"Overview. {CALL_SAYS}")
    assert BASE_SAYS not in found[0].where


def test_criterion_6_the_activity_gives_the_reason_and_says_the_moved_base_is_safe() -> (
    None
):
    told = tell_merge.read(ReadNoted(at=MOMENT, read=called()))
    assert told.sub == CALL_SAYS
    assert told.text == "the moved base 924d6c075 is safe; it calls you"


def test_the_review_card_of_another_round_still_gives_its_base_sentence() -> None:
    again = replace(called(), verdict=None, base_call="another round", why=ROUND)
    seen = seen_of(again)
    card = review.review(world(seen), seen)
    assert card is not None and not card.calls
    assert card.why == ROUND
