"""The facts `base` reads from git after its move (`model/landing/base.py`): the tip and tree
it left, git's merges that show what a rebase kept and whether the review carried, the files of
a builder's resolution, and the tip before a rebase a stop cut before its record.

Which review covers the tip before a rebase is read before the mark of the rebase, from the
record and the world `base` found, and kept on the mark (`base_kept.marked`): the mark replaces
the `Based` of an earlier carry, and a run after it clears the items `file` committed, so only
they still show what the review covers."""

from typing import TYPE_CHECKING

from lem.model.landing import base, carry
from lem.model.landing.rebased import Clash
from lem.ports.git_facts import Conflict
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.model.landing.rebased import Merged
    from lem.records.base import Sha
    from lem.records.landing.start import Rebuilt


def merged_of(context: frame.Context, tip: Sha | None) -> Merged:
    """git's merge of `tip` onto origin's base, its conflict as a clash; None for no tip."""
    if tip is None:
        return None
    made = context.ports.git.merge_tree(context.worktree, context.world.base, tip)
    return Clash(files=made.files) if isinstance(made, Conflict) else made


def resolved_files(context: frame.Context, tip: Sha) -> tuple[str, ...]:
    """The files of a builder's resolution, once he rebased past the conflict: each file git's
    merge of the tip before the conflict onto the base meets a conflict in, so that a later
    commit's stop on another file is read too."""
    found = (context.record.landing or Landing()).resolution
    if found is None or found.after != found.before:
        return ()
    if found.before == tip:
        return ()
    merged = merged_of(context, found.before)
    return merged.files if isinstance(merged, Clash) else ()


def differ_of(context: frame.Context, merged: Merged, tree: Sha) -> tuple[str, ...]:
    """The paths where `tree` differs from the tree of git's merge, when the merge was clean."""
    if not isinstance(merged, str) or merged == tree:
        return ()
    return context.ports.git.diff_stat(context.worktree, merged, tree).paths


def covered(context: frame.Context) -> Sha | None:
    """The tip of the review that covers the tip before the rebase, as the record's mark of
    the rebase names it (`base_kept.marked`)."""
    based = (context.record.landing or Landing()).based
    return None if based is None else based.reviewed


def reviewed_tip(context: frame.Context, tip: Sha) -> Sha | None:
    """The newest reviewed tip, when a review read another tip."""
    review = carry.newest(context.record.landing or Landing())
    if review is None or review.tip == tip:
        return None
    return review.tip


def after(
    context: frame.Context,
    tip: Sha,
    merged: Merged,
    rebuilt: tuple[Rebuilt, ...] = (),
    covered: Sha | None = None,
) -> base.After:
    """The facts after the move to `tip`: its tree, what it has of its own, where its tree
    differs from git's merge of the tip before onto the base, and what Lem rebuilt in the
    move. The review is judged by git's merge of the tip before onto the base when `covered`
    names the review that covers that tip (as the mark does, `base_kept.marked`), else by
    git's merge of the newest reviewed tip onto the base."""
    git, where = context.ports.git, context.worktree
    tree = git.tree(where, tip)
    if covered is None:
        reviewed = reviewed_tip(context, tip)
        judged = merged_of(context, reviewed)
    else:
        reviewed, judged = covered, merged
    return base.After(
        tip=tip,
        tree=tree,
        ahead=len(git.commits(where, context.world.base, tip)),
        merged=merged,
        differ=differ_of(context, merged, tree),
        reviewed=judged,
        reviewed_tip=reviewed,
        resolved=resolved_files(context, tip),
        rebuilt=rebuilt,
    )


def recovered(context: frame.Context) -> Sha | None:
    """The tip before a rebase a stop cut between the rebase and its record: the record's mark
    names it (`base_kept.marked`), git's `ORIG_HEAD` names it too, and the tip now is another
    commit. None otherwise, a builder's resolution of a conflict among them."""
    landing = context.record.landing or Landing()
    based, waiting = landing.based, landing.resolution
    if based is None or based.before != based.tip:
        return None
    if based.tip == context.world.tip:
        return None
    if waiting is not None and waiting.after == waiting.before:
        return None
    found = context.ports.git.tip(context.worktree, "ORIG_HEAD")
    return based.tip if found == based.tip else None
