"""The head of the pull request's text, on either track, in the order the owner reads it
(`main:land.head_lines`): for a task that ran without him from its start (`way.from_start`: the
key `--auto` or a night opened it), the line `autonomous.LINE` first; green, or not green with
each reason, the owner's choice to merge with the must-fix filed first; for a part of a
feature, the feature's branch it merges into, its place and the other parts with their status,
and for a plan of more than seven tasks with no parts, why it stays one pull request
(`pr_feature.py`); the document of each pick by time, folded (`pr_events.py`); for a task that
went alone in its middle on Lem 0.4.26, the time it first ran without him; why it is careful,
which makes no one merge it by itself; that the owner reviews it before the merge
(`Task.owner_review`), because it ran without him from its start or by his word
(`autonomous.reviews`; a word said after the text was written reaches it at the merge review,
`merge_notes.reviewed`); that he merges it by his own settings, which the project's file does
not say (`Proposal.own_land`); each built file Lem rebuilt at a rebase, with the command that
ran; and where its checks ran when that is not origin's base now or came after his approval
(`model/landing/runs_said.py`).
"""

from itertools import filterfalse
from typing import TYPE_CHECKING

from lem.app.landing import pr_events, pr_feature, pr_rebuilt, pr_sync
from lem.app.landing.pr_inputs import Block, block
from lem.model.landing import autonomous, green, green_shown, runs_said, stop_merged
from lem.model.landing.green_words import reason
from lem.model.owner import way
from lem.model.task import went_alone

if TYPE_CHECKING:
    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

GREEN = f"**Green.** {green.MEANS}."
# The head's name as a part of the text, which a refusal of its size names (`pr_size.py`).
PART = "the head"

OWN_MERGES = (
    'The owner merges it, by his own settings: branch.land is "owner" in his home or local '
    "file, not in .lem/settings.toml."
)


def ordered(reasons: tuple[str, ...]) -> tuple[str, ...]:
    """`reasons` in the order the verdict tells them: the owner's choice to merge with the
    must-fix filed at the stop after review rounds that keep leaving one first
    (`stop_merged.CHOSE`), each other in its own order. The owner's merge page tells them in
    the same order (`explainer_given.verdict_lines`)."""
    return (*filter(chose, reasons), *filterfalse(chose, reasons))


def chose(why: str) -> bool:
    """Whether the reason `why` is the owner's choice to merge with the must-fix filed."""
    return why.startswith(stop_merged.CHOSE)


def verdict(record: Record, proposal: Proposal) -> Block:
    """Green, or not green with each reason as a person reads it (`green_shown.shown`), in the
    order of `ordered`."""
    reasons = green_shown.shown(record, proposal.proposed.reasons)
    if not reasons:
        return Block(lines=(GREEN,))
    shown = (f"- {why}" for why in ordered(reasons))
    return Block(lines=("**Not green.**", "", *shown))


def started(record: Record) -> tuple[Block, ...]:
    """The first block of a task that ran without the owner from its start, the key `--auto`'s
    or a night's (`way.from_start`), else none."""
    return block(None, (autonomous.LINE,) if way.from_start(record.task) else ())


def placed(record: Record, facts: Facts) -> tuple[Block, ...]:
    """The lines under the verdict that place the task among a feature's parts: a part's
    feature and its other parts, read at the proposal (`Facts.part`), or why a plan of more
    than seven tasks stays one pull request (`pr_feature.not_split`)."""
    said = pr_feature.not_split(record.task, has_parts=bool(facts.parts))
    return block(None, tuple(filter(None, (facts.part, said))))


def alone(record: Record) -> tuple[str, ...]:
    """The line that says the task ran without the owner, and since when it first did, by his
    "go alone" or his "busy" on Lem 0.4.26, also after his "with me" or his "back"
    (`model/task/went_alone.py`): a cause of not green only through what was decided then,
    which the reasons name. A task that ran without him from its start has the line
    `autonomous.LINE` in its place (`started`), and no date is compared."""
    since = went_alone.since(record.task)
    if since is None or way.from_start(record.task):
        return ()
    stamp = since.strftime("%Y-%m-%d %H:%M UTC")
    return (f"It ran without the owner from {stamp}.",)


def careful(record: Record, proposal: Proposal) -> tuple[str, ...]:
    """Why the request is careful, read first, then the owner's merge by his mark that he
    reviews this one (`autonomous.reviews`) or by his own settings. A careful request names no
    one who merges it: the merge is his for those, for not green, or for `branch.land` alone, as
    for any request."""
    his = (
        *autonomous.reviews(record.task),
        *((OWN_MERGES,) if proposal.own_land else ()),
    )
    if not proposal.careful:
        return his
    listed = "; ".join(map(reason, proposal.careful))
    return (f"**Careful**: {listed}.", *his)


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
    opening = started(record)
    if proposal.proposed.link_case:
        opening = block(None, (autonomous.LINK,))
    head = (
        *opening,
        verdict(record, proposal),
        *placed(record, facts),
        *pr_events.blocks(facts),
    )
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
