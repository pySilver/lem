"""A merge that calls the owner, whose one place is his Inbox (criterion 4 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 3): the merge review that calls him says
one line with the whole tip it covers and the board's address of the task's thread."""

from msgspec.structs import replace

from lem.app.landing import called_line
from lem.model.landing.world import Due
from lem.records.landing.propose import MergeRead
from unit.landing.worlds import MOMENT, TIP

SLUG = "fix-the-login"
LINK = f"http://127.0.0.1:4537/studio/shop/inbox/{SLUG}"
READ = MergeRead(tip=TIP, base="b" * 40, base_tree="e" * 40, verdict="merge", at=MOMENT)


def test_criterion_4_the_merge_review_that_calls_the_owner_says_its_line_with_its_tip() -> (
    None
):
    owners = Due(step="merge", why="the owner merges it: a careful change", by="owner")
    said = called_line.called(SLUG, LINK, READ, owners)
    assert said == (
        f"The merge of {SLUG} at {TIP} waits for the owner: a careful change. Answer in "
        f"the Inbox ({LINK}), or type your answer here."
    )
    merger = Due(step="merge", why="the merge agent's read says merge", by="merger")
    assert called_line.called(SLUG, LINK, READ, merger) is None
    assert called_line.called(SLUG, LINK, READ, replace(owners, standing=True)) is None
    assert called_line.called(SLUG, LINK, object(), owners) is None
