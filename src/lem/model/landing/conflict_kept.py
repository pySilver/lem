"""GitHub's refusal of the merge agent's merge for a conflict, kept for the proposed tip: GitHub
gives such a refusal kind `base` (`adapters/forge_gh_pulls.denied`), and the server's merge
writes `by="merger"` (`app/landing/merge_reply.held`).

A new round onto the base answers it, and nobody merges that tip again: `phases.pending` names
the round (`moved_base.conflict_due`), `merging.refused_wait` gives it to the task's session,
`start.decide` makes it the round of a conflict, and `moved_base.strict` puts its tip onto
origin's base as it is now. The owner's own merge refused for a conflict is not such a refusal:
it keeps his word.
"""

from typing import TYPE_CHECKING

from lem.model.landing import reconcile

if TYPE_CHECKING:
    from lem.records.landing.merge import Refused
    from lem.records.landing.record import Landing


def conflicting(refused: Refused) -> bool:
    """Whether a refusal is GitHub's of the merge agent's merge for a conflict."""
    return (refused.source, refused.kind, refused.by) == ("github", "base", "merger")


def kept(landing: Landing) -> Refused | None:
    """Such a refusal, kept for the tip the task proposes."""
    refused = reconcile.refusal_for_tip(landing)
    if refused is None or not conflicting(refused):
        return None
    return refused


def asks_round(landing: Landing) -> bool:
    """Whether such a refusal asks an open task's new round."""
    return landing.phase == "open" and kept(landing) is not None
