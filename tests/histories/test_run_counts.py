"""A base that moves while the checks run, before the pull request (`model/landing/base.py`,
`checks.py`; the task `moved-base-does-not-starve-a-task`): with no conflict the green run
counts, and the review and the pull request come with it; with a conflict the branch goes onto
the new base and the checks run again there."""

from histories.story import REBASED, Story
from unit.landing.merges import MOVED
from unit.landing.worlds import BASE


def test_a_green_run_on_a_base_that_moved_during_it_opens_the_pull_request() -> None:
    story = Story()
    story.start()
    story.base()
    # the checks start on main at BASE; another task merges and main moves to MOVED, with no
    # conflict; the checks end green on BASE
    story.checks()
    story.base_moved()
    steps = [story.due().step]
    story.read()
    steps.append(story.due().step)
    story.file()
    steps.append(story.due().step)
    made = story.propose()
    assert steps == ["read", "file", "propose"]
    checked = story.landing.checked
    assert checked is not None
    assert (checked.tip, checked.base) == (made.proposed.tip, BASE)
    assert made.proposed.base == BASE
    assert story.calls == [f"push {made.proposed.tip}", "create pull request"]
    found = story.due()
    assert found.step == "merge-review"
    assert found.why.startswith("no read of the merge agent covers this tip")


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
