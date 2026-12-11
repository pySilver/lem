"""Git's proof that the one commit after the newest answered review only trims the tests that
review named out of reach (`Reviewed.out_of_reach`), so that the review covers it
(`review_cover.covers`, `World.trimmed_from`).

The commit is the review tip's one child, up to the checked tip that starts the item commits
of `file` (`World.item_chain`), or up to the tip. It changes only the files the entries name and
the task's plan; what a test file may lose is `model/landing/trim_lines.py`'s, what the plan may
lose and gain `model/landing/trim_plan.py`'s. A commit with any other line is no trim, and the
review that is due is the usual one.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import trim_lines, trim_plan
from lem.model.landing.review import newest

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.landing.review import OutOfReach
    from lem.records.record import Record

type Span = tuple[str, str]
type Texts = tuple[bytes | None, bytes | None]
type Named = tuple[OutOfReach, ...]


def one_child(git: Git, where: Path, span: Span) -> bool:
    """The newer commit is the only commit after the older, with the older as its parent."""
    commits = git.commits(where, *span)
    shas = tuple(commit.sha for commit in commits)
    if shas != span[1:]:
        return False
    return commits[0].parents == span[:1]


def shown(git: Git, where: Path, span: Span, path: str) -> Texts:
    """A path's file at both ends of the span; None where the commit has none."""
    before = git.show(where, span[0], path)
    return before, git.show(where, span[1], path)


def path_trimmed(git: Git, where: Path, span: Span, path: str, named: Named) -> bool:
    """One changed path only trims what the entries name: a test file by its tests, the plan
    by the test lines of the named criteria."""
    texts = shown(git, where, span, path)
    tests = tuple(one for one in named if one.path == path)
    if tests:
        return trim_lines.tests_trimmed(*texts, tests)
    criteria = frozenset(one.criterion for one in named)
    return trim_plan.plan_trimmed(*texts, criteria)


def trimmed(git: Git, where: Path, span: Span, plan: str | None, named: Named) -> bool:
    """The commit after the review's tip changes only the named files and the plan, and each
    of them only by its trim."""
    if not one_child(git, where, span):
        return False
    changed = git.changed_paths(where, *span)
    allowed = {one.path for one in named}
    if plan:
        allowed.add(plan)
    if not changed or not allowed.issuperset(changed):
        return False
    return all(path_trimmed(git, where, span, path, named) for path in changed)


def gathered(git: Git, where: Path, record: Record, world: World) -> World:
    """The newest answered review's tip, when git proves the trim from it up to the start of
    the item commits, or up to the tip."""
    landing = record.landing
    last = newest(landing) if landing else None
    tip = world.item_chain[0] if world.item_chain else world.tip
    if last is None or tip is None or last.tip == tip:
        return world
    plan = record.task.plan.path if record.task.plan else None
    if last.out_of_reach and trimmed(
        git, where, (last.tip, tip), plan, last.out_of_reach
    ):
        return replace(world, trimmed_from=last.tip)
    return world
