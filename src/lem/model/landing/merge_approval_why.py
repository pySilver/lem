"""Why the owner's approval does not carry over a new round (`landing.md` D, "Standing merge";
`land.moved_carry` on `main`): the rebase began at a tip pushed after the proposal, git could
not show that the rebase kept the change, the tip changed after the rebase, or else the
previous approval does not cover the change on the new base (`changed`). The judgment that
ends it is `merge_approval.judged`."""

from typing import TYPE_CHECKING

from lem.model.landing.rebased import why_unshown

if TYPE_CHECKING:
    from lem.records.landing.record import Landing

UNCOVERED = "the previous approval does not cover the change on the new base"


def rebased_from(landing: Landing) -> str | None:
    """The tip before a completed rebase or a builder's conflict resolution."""
    resolved, based = landing.resolution, landing.based
    if resolved is not None and resolved.before != resolved.after:
        return resolved.before
    if based is None or based.tip == based.before:
        return None
    return based.before


def pushed_before(landing: Landing) -> str | None:
    """The rebase began at a pushed tip which the previous proposal did not confirm: Lem's
    last push, or one before it that a cut proposal recorded."""
    before, proposed = rebased_from(landing), landing.proposed
    if before is None or proposed is None:
        return None
    if landing.pushed != before and before not in landing.unconfirmed:
        return None
    if before == proposed.tip:
        return None
    first, last = before[:9], proposed.tip[:9]
    return f"the rebase started from `{first}`, a tip pushed after the proposal of `{last}`"


def changed_after_rebase(landing: Landing, tip: str | None) -> str | None:
    """The proposal names another tip than the rebase left."""
    based = landing.based
    if tip is not None and based is not None and based.tip != tip:
        return "the tip changed after the rebase"
    return None


def changed(landing: Landing, tip: str, *, carried: bool) -> str | None:
    """Why the change proposed at `tip` is not the one he approved: his approval was of
    another tip than the one proposed before, or that tip does not carry onto `tip`
    (`carried`); None when it is his."""
    approval, proposed = landing.standing, landing.proposed
    if approval is None or proposed is None or approval.tip != proposed.tip:
        return "the change is not the one the owner merged"
    return None if carried else uncarried(landing, tip)


def uncarried(landing: Landing, tip: str | None) -> str:
    """Why the change on the new base, proposed at `tip`, is not the one he approved."""
    return (
        pushed_before(landing)
        or why_unshown(landing.based)
        or changed_after_rebase(landing, tip)
        or UNCOVERED
    )
