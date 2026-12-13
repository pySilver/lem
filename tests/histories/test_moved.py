"""An open pull request whose base moved after the checks (`landing.md` D, "Safe read on a moved
base", and E, "Base moved, open PR", "Base moved after a safe read"): a merge on the merge agent's
`safe` read of a base that moved again is refused, and the task, which the merge agent's read of
its proposed tip holds in the merge line, is rebased and checked on the new base, with no second
read (criterion 2 of `docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`)."""

from histories.story import TITLE, Story
from lem.model.landing import merge
from lem.model.landing.merge_asked import Asked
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


def test_a_base_that_moved_again_after_the_safe_read_is_refused_and_rebased_again() -> (
    None
):
    story = opened()
    story.merge_review(SAFE)
    story.effect(base="8" * 40, base_tree="6" * 40)
    refused = story.refused(merge.decide(story.record, story.world, BY_MERGER, TREE))
    assert refused.code == "base"
    assert story.calls[-1] == "create pull request"
    assert story.due().step == "start"
