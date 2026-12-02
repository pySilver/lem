"""The head of the pull request's text, on either track, in the order the owner reads it
(`main:land.head_lines`): green, or not green with each reason; the document of each pick by
time, folded (`pr_events.py`); the time the task ran without
him; why it is careful, and who merges it for that: the owner, or the merge agent where the
settings let it merge a careful change (the proposal's `who_acts`, `merge.who`); that the owner
reviews it before the merge, by his word (`Task.owner_review`, as the record holds it when the
text is written: a word said after the proposal is on the board, not in this text); each built
file Lem rebuilt at a rebase, with the command that ran; and where its checks ran when that is
not origin's base now or came after his approval (`model/landing/runs_said.py`)."""

from typing import TYPE_CHECKING

from lem.app.landing import pr_events, pr_rebuilt, pr_sync
from lem.app.landing.pr_inputs import Block, block
from lem.model.landing import green, runs_said
from lem.model.landing.green_words import reason

if TYPE_CHECKING:
    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

GREEN = f"**Green.** {green.MEANS}."

AGENT_MERGES = (
    'The merge agent may merge it: branch.careful is "agent" in .lem/settings.toml, so it '
    "merges a careful change it finds right and calls the owner for one it does not."
)
REVIEWS = "The owner reviews this one before the merge, by his word."


def verdict(proposal: Proposal) -> Block:
    """Green, or not green with each reason first."""
    reasons = proposal.proposed.reasons
    if not reasons:
        return Block(lines=(GREEN,))
    return Block(lines=("**Not green.**", "", *(f"- {why}" for why in reasons)))


def alone(record: Record) -> tuple[str, ...]:
    """The line that says the task ran without the owner, and since when: a cause of not
    green only through what was decided then, which the reasons name."""
    task = record.task
    if task.mode != "alone":
        return ()
    since = task.mode_since or task.opened
    stamp = since.strftime("%Y-%m-%d %H:%M UTC")
    return (f"It ran without the owner from {stamp}.",)


def careful(record: Record, proposal: Proposal) -> tuple[str, ...]:
    """Why the request is careful, read first, and who merges it: the owner by his word that
    he reviews this one, else the owner, or the merge agent where `branch.careful` gave it a
    careful change and nothing else calls the owner."""
    reviews = () if record.task.owner_review is None else (REVIEWS,)
    if not proposal.careful:
        return reviews
    listed = "; ".join(map(reason, proposal.careful))
    if reviews:
        return (f"**Careful**: {listed}.", *reviews)
    if proposal.proposed.who_acts == "merger":
        return (f"**Careful**: {listed}. {AGENT_MERGES}",)
    return (f"**Careful**, so the owner merges it: {listed}.",)


def code_review(record: Record, proposal: Proposal) -> tuple[str, ...]:
    """What the code review carried over the rebase onto this proposal."""
    landing = record.landing
    if landing is None:
        return ()
    line = pr_sync.rebased(landing, proposal.proposed)
    return (line,) if line else ()


def carried(proposal: Proposal, *, include_read: bool) -> tuple[str, ...]:
    """What the prior merge read and the owner's approval carry into this proposal: the view
    of the one rule at the proposal (`merge_approval.judged`), it stands or why not."""
    made = proposal.proposed
    read = made.merge_review_why
    shown = (read,) if include_read and read else ()
    owner = made.owner_merge
    if owner is None:
        return shown
    how = "stands" if owner.state == "stands" else "does not stand"
    return (*shown, f"The owner's merge {how}: {owner.why}.")


def blocks(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The head's blocks."""
    without = block(None, alone(record))
    synced = pr_sync.summary(record, proposal.proposed)
    account = (pr_sync.sentence(synced),) if synced else ()
    head = (verdict(proposal), *pr_events.blocks(facts))
    return (
        *head,
        *without,
        *block(
            None,
            careful(record, proposal)
            + account
            + code_review(record, proposal)
            + carried(proposal, include_read=not account),
        ),
        *block(None, pr_rebuilt.lines(record.landing)),
        *(Block(lines=(line,)) for line in runs_said.lines(record, facts.runs)),
    )
