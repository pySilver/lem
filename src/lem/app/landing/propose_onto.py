"""The one fact of a proposal that carries the owner's approval over a clean rebase that no
review's carry reaches (`Facts.approved_onto`, `carry.proposed_carries`): whether git's merge of
the tip he approved, proposed before, onto origin's base as it is now is the tree of the tip now.

`propose` asks it for his approval only where its answer can count: his approval on record is of
the tip proposed before (`carry.approved_tip`), the tip now is another commit, and it holds
origin's base. Elsewhere it is False, and git is not asked. For `propose`, the tip proposed
before is a commit git has: origin's task branch holds it until this proposal replaces it, and
after a push that a forge error cut, the branch's reflog does; a missing one is git's fault
(`Unanswered`), which stops the step with nothing written.

The step `explainer` asks the same test (`onto`) of the tip proposed before, whoever acts, for
whether its page stands for the tip now (`explainer_stands.py`); a tip proposed before that git
no longer has gives False there, and a new page.
"""

from typing import TYPE_CHECKING

from lem.model.landing import carry
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.world import World
    from lem.ports.git import Git


def approved(git: Git, where: Path, landing: Landing, world: World) -> bool:
    """Whether git's merge of the tip he approved onto origin's base, in the worktree `where`,
    is clean and is the tree of the tip now; False where the answer cannot count."""
    tip = carry.approved_tip(landing)
    return tip is not None and onto(git, where, tip, world)


def onto(git: Git, where: Path, before: str, world: World) -> bool:
    """Whether git's merge of the commit `before` onto origin's base, in the worktree `where`,
    is clean and is the tree of the tip now; False for the tip now itself, and while the tip now
    does not hold origin's base."""
    if before == world.tip or not world.base_in_tip:
        return False
    return git.merge_tree(where, world.base, before) == world.tree


def seen(context: Context) -> bool:
    """The fact for the proposal of the tip now, in the task's worktree."""
    landing = context.record.landing or Landing()
    return approved(context.ports.git, context.worktree, landing, context.world)
