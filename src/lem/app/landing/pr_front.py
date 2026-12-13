"""What the pull request's text says of the board server's run at the front of the merge line
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3, "What GitHub
shows"), in the head of its body, which both the body sent to GitHub and the details print
(`pr_text.head`):

- `rebased`: in a proposal of the server's run (`front_round.running`: a round its start opened,
  with no stop line of the run after that start), the line that Lem rebased the request from the
  base of the proposal before (`Landing.proposed.base`, still the proposal before when the text
  is written) onto the base its checks ran on now (`Proposed.base`), with the same change as the
  commit the owner approved or the merge agent cleared; the results below it show the checks of
  that run;
- `served`: whether Lem's server merges the proposal with no new read and no question, which
  `pr_results.owner_does` says: the owner's merge stands after it (`Proposed.owner_merge`), or
  the merge agent's read carried with the verdict merge and the merge goes to the merge agent
  (`Proposed.who_acts`; `carry.latest` carries a call too, which this does not take), as the
  judgment of the run's proposal reads it (`front_judge.keeps`).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing.pr_inputs import Block, block
from lem.model.landing import front_authority, front_judge, front_round
from lem.model.landing.propose_runs import SHORT
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.propose import Proposal
    from lem.records.record import Record

REBASED = (
    "**Lem rebased this pull request** from `{old}` onto `{new}` at the front of the merge "
    "line, with the same change as the commit {whose}; the checks below ran there."
)
WHOSE = MappingProxyType(
    {"owner": "the owner approved", "merger": "the merge agent cleared"}
)
OWNER_STANDS = (
    "**What the owner does:** nothing. Lem's server merges it under the owner's approval, "
    "with no new read and no question."
)
AGENT_CLEARED = (
    "**What the owner does:** nothing. Lem's server merges it under the merge agent's "
    "clearance, with no new read and no question."
)


def rebased(record: Record, proposal: Proposal) -> tuple[Block, ...]:
    """The line that Lem's server rebased the request onto a new base with the same change,
    in a proposal of its run at the front of the merge line; none otherwise."""
    before = (record.landing or Landing()).proposed
    found = front_authority.of(record, None)
    new = proposal.proposed.base
    if before is None or found is None or not front_round.running(record):
        return ()
    if before.base == new:
        return ()
    return block(None, (said(before.base, new, found.by),))


def said(old: str, new: str, by: front_authority.By) -> str:
    """The line that Lem rebased the request from `old` onto `new` under the authority `by`."""
    before, after = old[:SHORT], new[:SHORT]
    return REBASED.format(old=before, new=after, whose=WHOSE[by])


def served(proposal: Proposal) -> Block | None:
    """What the owner does when Lem's server merges the proposal with no new read and no
    question: under his merge that stands, or under the merge agent's read that carried with
    the verdict merge for a merge that goes to the merge agent; None otherwise."""
    proposed = proposal.proposed
    merge = proposed.owner_merge
    if merge is not None and merge.state == "stands":
        return Block(lines=(OWNER_STANDS,))
    if front_judge.keeps(proposal, "merger"):
        return Block(lines=(AGENT_CLEARED,))
    return None
