"""`gathered`: where the checks ran, as the pull request's text is written
(`model/landing/propose_runs.py`): the base branch's name, origin's base now, and for each red
run since the owner's approval that stands the commits of the tip after it, which git gives with
the task's own commits rebased since and the base's commits left out."""

from typing import TYPE_CHECKING

from lem.model.landing.propose_runs import AfterRed, Later, Runs, red_ends

if TYPE_CHECKING:
    from lem.app.landing.frame import Context


def after(context: Context, red: str) -> AfterRed:
    """The commits of the tip now after the red run on `red`; none named when git does not
    know that commit."""
    git, where = context.ports.git, context.worktree
    tip = context.world.tip
    if tip is None or git.tip(where, red) is None:
        return AfterRed(tip=red)
    found = git.commits_after(where, red, tip, context.world.base)
    commits = (Later(sha=commit.sha, subject=commit.subject) for commit in found)
    return AfterRed(tip=red, commits=tuple(commits))


def gathered(context: Context) -> Runs:
    """Where the checks ran, as the text is written now."""
    world = context.world
    ends = red_ends(context.record)
    tips = dict.fromkeys(end.tip for end in ends if end.tip)
    return Runs(
        base=world.rules.base,
        origin=world.base,
        after=tuple(after(context, red) for red in tips),
    )
