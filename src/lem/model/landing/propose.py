"""`propose`: the push and the pull request (`landing.md` C, row 7; E, "Push recorded first";
`main:land.cmd_propose`).

It holds while the proposal names the tip, Lem's last push is the tip, and the forge's head is
the tip; before the proposal, the step `explainer` makes the pull request's explainer page and
its picture (`explainer_row.py`). The push is recorded before the forge's call, so a run cut off
after it finds the push as its own; an open pull request on the branch is the task's only when its
head is a commit Lem pushed, and the one on record is edited in a new round. Before any of it, the
request passes the gates of the build and of its notes, each a refusal that names the way on. The
owner's answer "merge with the findings filed" at the stop after review rounds that keep leaving a
must-fix becomes his approval of the proposal that is the change he answered
(`proposal_carry.approval`, `stop_grant.granted`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import (
    elsewhere,
    green,
    merge,
    proposal_carry,
    propose_careful,
    propose_gates,
    propose_lines,
    propose_notes,
)
from lem.model.landing.explainer_row import holds as page_holds
from lem.model.landing.propose_facts import small
from lem.model.landing.world import Due, Held, PullSeen, World
from lem.records.base import Frozen
from lem.records.landing.propose import MergeRead, Proposed, Standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

STEP = "propose"


class Proposal(Frozen, frozen=True, kw_only=True):
    """What `propose` does: push or not, the pull request it adopts or edits or none, the
    proposal the record keeps (its text's path comes once the text is published), the
    reasons the request is careful, the notes by their headings, the merge read it carries,
    the owner's approval after it (`approval`: moved to its tip, or None with none on
    record or when the proposal ended it; `proposal_carry.approval`), and whether only the
    developer's own files made the merge his (`own_land`, `Rules.own_land`), which the pull
    request's text says."""

    push: bool
    adopt: PullSeen | None = None
    proposed: Proposed
    careful: tuple[str, ...] = ()
    notes: propose_notes.Notes = propose_notes.Notes()
    read: MergeRead | None = None
    approval: Standing | None = None
    own_land: bool = False


def holds(record: Record, world: World) -> Held | Due:
    """Whether the forge proposes this tip, as Lem pushed it; while no pull request proposes
    it, the step `explainer` comes first, until the page and the picture of this tip are made in
    the landing's round (`explainer_row.py`)."""
    landing = record.landing or Landing()
    proposed = landing.proposed
    if landing.phase == "preparing" or proposed is None or proposed.tip != world.tip:
        page = page_holds(record, world)
        if isinstance(page, Due):
            return page
        return Due(step=STEP, why="no pull request proposes this tip")
    pull = world.pull
    if landing.pushed != world.tip or pull is None:
        return Due(step=STEP, why="the tip is not on the forge as Lem pushed it")
    if pull.head != world.tip:
        return Due(step=STEP, why="the pull request's head is not this tip")
    return Held(why=f"pull request {pull.number} proposes this tip")


def adopted(record: Record, world: World) -> Refusal | PullSeen | None:
    """The task's pull request: the one on record while it is open, else the open one on
    the branch whose head is the commit Lem's recorded push sent. Any other is somebody
    else's, and refused; a merged or closed one on record is the step `merged`'s."""
    slug, pull = record.task.slug, world.pull
    if pull is not None and pull.state != "open":
        action = "finishes the task" if pull.state == "merged" else "writes it dropped"
        return Refusal(
            "closed",
            f"the pull request {pull.url} is {pull.state}",
            f"lem land merged {slug} {action}, and the branch keeps its commits",
        )
    pushed = (record.landing or Landing()).pushed
    others = [found for found in world.candidates if found.head != pushed]
    if others:
        return foreign(others[0], world.branch, slug)
    if pull is not None:
        return pull
    return world.candidates[0] if world.candidates else None


def foreign(pull: PullSeen, branch: str, slug: str) -> Refusal:
    """Why the task cannot use somebody else's pull request."""
    author = pull.author or "someone"
    return Refusal(
        "foreign-pull",
        f"pull request #{pull.number} by {author} is open on {branch} at "
        f"{pull.head}, a head Lem did not push: it is somebody else's, and Lem "
        "does not push over it or rewrite its text",
        "the owner closes that pull request on GitHub, or asks its author to, then "
        f"lem land propose {slug} again; the task's branch is on its record, so a "
        "rename in the worktree alone does not give it another",
    )


def written(
    record: Record,
    facts: Facts,
    notes: propose_notes.Notes,
    title: str,
    *,
    careful: bool,
) -> Refusal | None:
    """The first gate of the notes and the title the request does not pass, or None: the
    headings the notes hold, and a finding nobody filed, which reaches the pull request only
    with a bar call and its reason or as an item the tip holds or another open task's branch
    adds, whoever wrote its line."""
    held = propose_lines.wanted(small=small(record), careful=careful)
    lacking = propose_lines.missing(notes, held, record.task.slug)
    items_held = facts.in_tip | elsewhere.paths_of(facts.elsewhere)
    found = propose_lines.bare(notes, small=small(record), held=items_held)
    if lacking is not None or not found:
        return lacking or propose_gates.titled(title)
    listed = "; ".join(f'"{line}"' for line in found)
    return Refusal(
        "no-bar-call",
        f"{len(found)} line(s) of the notes name a finding with no bar call and no item: "
        f"{listed}",
        "give it a bar call and a reason, or file it: by the bar of rule 6 of the "
        "builder's standing rules, the line ends with `under: REASON` or `cheap: REASON`, "
        "or a builder files it as an item of docs/backlog and the line names the item's "
        "path; then this step runs again",
    )


def made(record: Record, world: World, careful: tuple[str, ...]) -> Proposed:
    """The proposal of the tip now: green or the reasons it is not, who merges it, and the
    base its checks ran on, which origin's base may have left since with no conflict."""
    one_lab = world.rules.one_lab
    found = green.found(record, careful, world, one_lab)
    reasons = tuple(reason.text for reason in found if reason.text is not None)
    # Propose is due only after a checked worktree supplies its tip.
    tip = world.tip or ""  # pragma: no mutate
    checked = (record.landing or Landing()).checked
    return Proposed(
        tip=tip,
        base=checked.base if checked else world.base,
        green=not reasons,
        reasons=reasons,
        careful=bool(careful),
        owner_careful=record.task.owner_careful is not None,
        who_acts=merge.who(
            world, reasons, reviews=record.task.owner_review is not None
        ),
        at=world.now,
        contract=contract.mark(record.task),
        one_lab=one_lab,
        reason_keys=tuple(reason.key for reason in found),
    )


def decide(
    record: Record, world: World, facts: Facts, title: str
) -> Refusal | Proposal:
    """What the proposal does, or why it may not be made."""
    notes = propose_notes.parsed(facts.notes)
    if isinstance(notes, Refusal):
        return notes
    careful = propose_careful.why(record, facts, world.feature)
    adopt = (
        propose_gates.gates(record, world, facts, careful=bool(careful))
        or written(record, facts, notes, title, careful=bool(careful))
        or adopted(record, world)
    )
    if isinstance(adopt, Refusal):
        return adopt
    proposed, read = proposal_carry.judged(
        record, world, made(record, world, careful), onto=facts.approved_onto
    )
    return Proposal(
        push=world.remote != world.tip,
        adopt=adopt,
        proposed=proposed,
        read=read,
        careful=careful,
        notes=notes,
        approval=proposal_carry.approval(
            record, world, proposed, onto=facts.approved_onto
        ),
        own_land=world.rules.own_land,
    )
