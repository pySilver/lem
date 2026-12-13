"""Whether the new proposal of the board server's run at the front of the merge line keeps the
authority of the run (`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3,
"The proposal is judged before the page and the push"; decision 18): the node "Same criteria,
proof, authority and reasons" of the plan's chart, where it acts.

The run takes `propose.decide` after its checks and stops unless the proposal keeps the authority
that holds the task's place in the line (`front_authority.of`): for the owner, the proposal carries
his approval (`Proposal.approval`) and its judgment says that his merge stands
(`Proposed.owner_merge`, none where his answer at the stop after review rounds granted it anew);
for the merge agent, the proposal carries its read with the verdict merge (`Proposal.read`,
`Proposed.merge_review`) and the merge goes to the merge agent (`Proposed.who_acts`). With
`--front`, `propose` judges the proposal it makes the same way again before it pushes, since the
settings can change between the two (a `branch.land` changed to `owner`, the owner's "I review
this one", a reason that is new at `propose`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import front_authority

if TYPE_CHECKING:
    from lem.model.landing.propose import Proposal
    from lem.records.record import Record

CODE = "front-authority"


def keeps(proposal: Proposal, by: front_authority.By | None) -> bool:
    """Whether `proposal` keeps the authority `by` of the run: his approval with his merge
    standing, or the merge agent's read carried with the verdict merge and its merge."""
    proposed = proposal.proposed
    if by == "owner":
        merge = proposed.owner_merge
        stands = merge is None or merge.state == "stands"
        return proposal.approval is not None and stands
    if by != "merger":
        return False
    read = proposal.read
    carried = proposed.merge_review == "carried"
    return read is not None and read.verdict == "merge" and carried and merger(proposal)


def merger(proposal: Proposal) -> bool:
    """Whether the proposal gives the merge to the merge agent."""
    return proposal.proposed.who_acts == "merger"


def refusal(
    record: Record, land: front_authority.Land, proposal: Proposal
) -> Refusal | None:
    """Why the server's run may not go on with `proposal`: it does not keep the authority that
    holds the task's place in the line now; None when it does."""
    found = front_authority.of(record, land)
    by = None if found is None else found.by
    if keeps(proposal, by):
        return None
    slug = record.task.slug
    whose = {"owner": "the owner's approval", "merger": "the merge agent's clearance"}
    held = "no authority" if by is None else whose[by]
    return Refusal(
        CODE,
        f"the new proposal of {slug} does not keep {held} of the merge, so the server pushes "
        "nothing and merges nothing",
        f"lem land next {slug} names the session's next step",
    )
