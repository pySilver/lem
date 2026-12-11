"""A base that moves while the checks run, before the pull request (`model/landing/base.py`,
`checks.py`; the task `moved-base-does-not-starve-a-task`): with no conflict the green run
counts, and the review and the pull request come with it; with a conflict the branch goes onto
the new base and the checks run again there."""

from histories.story import REBASED, Story
from unit.landing.merges import MOVED


def test_a_green_run_whose_base_moved_with_a_conflict_runs_again_on_the_new_base() -> (
    None
):
    story = Story()
    story.start()
    story.base()
    story.checks()
    story.base_moved()
    story.effect(base_conflict=True)
    found = story.due()
    assert found.step == "base"
    assert found.why.endswith("git's merge of the tip onto it has a conflict")
    based = story.base()
    story.effect(base_conflict=False)
    assert (based.tip, based.base) == (REBASED, MOVED)
    assert story.due().step == "checks"
    story.checks()
    checked = story.landing.checked
    assert checked is not None
    assert (checked.tip, checked.base) == (REBASED, MOVED)
    assert story.due().step == "read"
