"""The facts of the rule of the front's run (`model/landing/front_round.py`) as a step of the
landing gathers them with the world: the task at the front, origin's base and who lands, from
the world; and the proof of the same change, which only git shows
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2, decision 20).

The proof holds while git's merge of the authorized tip (`carry.approved_tip`: the tip proposed
before, which the owner's approval or the merge agent's read of it holds) onto the base of the
round's rebase is the tree of the rebased tip, in the task's worktree. It reads the base the round
is on, not origin's base now, so it holds through a second clean rebase in one round, where
`Based.before` is the first rebased tip and would not prove it (criterion 9). It is asked only in
a round that the server's run opened and after that round's rebase; elsewhere it is not read
(None), and git is not asked. A commit that git no longer has is git's fault (`Unanswered`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import carry, front_round

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.ports.git import Git
    from lem.records.record import Record


def seen(git: Git, where: Path, record: Record, world: World) -> front_round.Seen:
    """The facts of the rule of the front's run for the task of `record`, with the world
    `world` and its worktree `where`; no page stands here (`page`), which the step `explainer`
    judges itself."""
    return front_round.of_world(world, same=same(git, where, record))


def same(git: Git, where: Path, record: Record) -> bool | None:
    """Whether git's merge of the authorized tip onto the base of the round's rebase, in the
    worktree `where`, is the tree of the rebased tip; None where the proof is not read: no
    round that the server's run opened, no rebase of that round, or no authorized tip."""
    landing = record.landing
    line = front_round.opened(record)
    if landing is None or line is None:
        return None
    based, authorized = landing.based, carry.approved_tip(landing)
    if based is None or authorized is None or based.at < line.at:
        return None
    merged = git.merge_tree(where, based.base, authorized)
    return merged == git.tree(where, based.tip)
