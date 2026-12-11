"""An open pull request whose base moved after the checks (`landing.md` D, "Safe read on a moved
base", and E, "Base moved, open PR", "Base moved after a safe read", "Relands"): the merge agent
reads what moved; on `safe` the merge goes on that base and its line says so, and a later move
reads again; on `another round` a new round runs the base, the checks and the proposal again,
and edits the request on record."""

from histories.story import TITLE, Story
from lem.model.landing import merge
from lem.model.landing.merge_asked import Asked
from lem.model.landing.reconcile import Trees
from unit.landing.worlds import TREE

BY_MERGER = Asked(by="merger", via="server", subject=TITLE)
SAFE = "Verdict: merge. One word of the docs.\nBase: safe. Only README.md moved."


def opened() -> Story:
    """The plain landing open with its read saying merge, then origin's base moved."""
    story = Story()
    for act in (story.start, story.base, story.checks, story.read, story.file):
        act()
    story.propose()
    story.merge_review("Verdict: merge. One word of the docs.")
    story.base_moved()
    return story


def test_a_base_that_moved_again_after_the_safe_read_is_read_again() -> None:
    story = opened()
    story.merge_review(SAFE)
    story.effect(base="8" * 40, base_tree="6" * 40)
    refused = story.refused(merge.decide(story.record, story.world, BY_MERGER, TREE))
    assert refused.code == "base"
    assert story.calls[-1] == "create pull request"
    assert story.due().step == "merge-review"


def test_a_merge_on_a_base_nothing_covered_lands_with_the_line_that_says_so() -> None:
    story = opened()
    story.merge_review(SAFE)
    story.merge(BY_MERGER)
    story.forge_merged()
    story.reconcile(Trees(checks=TREE, parent="6" * 40))
    merged = story.landing.merged
    assert merged is not None
    assert merged.uncovered is not None
    assert "which no read of the merge agent covered (its read covered aaaaaaaaa)" in (
        merged.uncovered
    )
