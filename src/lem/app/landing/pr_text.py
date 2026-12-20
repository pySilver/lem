"""The pull request's body and the proposal's details, in the order the owner reads them. Lead
with the decision, reasons, owner action and merge page status. Give the checked tip, results
and explainer paths before the issue and repairs. Fold repair lists, test removals and
decisions into the body. Keep full proofs, reviews, stories and notes in the details for the
merge agent.

Each text is a function of the record, the facts of the branch and the notes, so a proposal cut
off and made again writes the same bytes. Each body is published at a path of its own,
`pr-ROUND-DIGEST.md`, and each details at `pr-details-ROUND-DIGEST.md`
(`propose.details_published`), which the record cites. A body over GitHub's limit is refused
before its send (`pr_size.py`), with its largest part by the names of `parts`.
"""

from typing import TYPE_CHECKING

import jinja2

from lem.app import publication
from lem.app.landing import (
    pr_criteria,
    pr_explainers,
    pr_fast,
    pr_folds,
    pr_head,
    pr_repaired,
    pr_results,
    pr_standard,
)
from lem.app.landing.pr_front import rebased
from lem.app.landing.pr_inputs import Block, Text, block
from lem.app.landing.pr_removed_tests import folded_removed
from lem.app.landing.pr_repair_lists import folded_repairs, headed_repairs
from lem.kernel import files
from lem.model.landing import green_owner
from lem.model.landing.propose_facts import small

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.pr_size import Part
    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

SHORT = 12
PARTS = "Parts"
# The names of the parts of the text that `pr_text` makes, for a refusal of its size.
OUTCOME = "the results"
OTHER = "a part with no name"
TEMPLATES = jinja2.Environment(
    loader=jinja2.PackageLoader("lem.app.landing", "templates"),
    autoescape=jinja2.select_autoescape(default=False, default_for_string=False),
    undefined=jinja2.StrictUndefined,
    keep_trailing_newline=True,
)


def tracked(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The blocks of the task's track, with the `branch.one_lab` that the proposal took, read
    once for either track."""
    track = pr_fast.blocks if small(record) else pr_standard.blocks
    return track(record, proposal, facts, green_owner.one_lab(proposal.proposed))


def head(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The decision: the head's blocks, the line that Lem's server rebased the request onto a
    new base with the same change in its run at the front of the merge line (`pr_front.py`),
    what the owner does, and the line on the merge page after a clean rebase."""
    return (
        *pr_head.blocks(record, proposal, facts),
        *rebased(record, proposal),
        *pr_results.decision_end(proposal, facts.merge_page),
    )


def outcome(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The results and the task's explainers."""
    return (
        pr_results.block(record, proposal),
        *pr_explainers.block(record.task.slug, facts.explainers),
    )


def folds(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The folds: the request, each criterion's test the base broke with its diff, a
    feature's parts, and the track's."""
    return (
        pr_criteria.request(record),
        *pr_repaired.fold(record, facts),
        *((pr_folds.fold(PARTS, facts.parts),) if facts.parts else ()),
        *tracked(record, proposal, facts),
    )


def issued(record: Record) -> tuple[Block, ...]:
    """The line of the issue of a task from an issue of GitHub, which links the two both ways
    (`docs/tickets.md`), or none."""
    return block(None, pr_criteria.issue(record))


def decided(record: Record, proposal: Proposal) -> tuple[Block, ...]:
    """The two folds of the decisions, each decision by its line with no story, and the
    decisions of the build's notes in the first."""
    noted, _ = pr_folds.parted(proposal.notes)
    publication.check("build notes", "\n".join(noted))
    one_lab = green_owner.one_lab(proposal.proposed)
    return pr_folds.blocks(record, one_lab, noted, pr_folds.lined)


def listed(record: Record, facts: Facts) -> tuple[Block, ...]:
    """The body's lists of the landing's repairs and of the tests the change removes: the
    lines of each criterion's test the base broke, the fold of the repairs' lists, then the
    fold of the files that lost a test."""
    return (
        *pr_repaired.block(record, facts),
        *folded_repairs(record, facts),
        *folded_removed(record),
    )


def framed(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The blocks of the body: its decision, its results and its explainers, the line of its
    issue, the lines of each criterion's test the base broke, the fold of the repairs' lists,
    the fold of the files that lost a test, then the folds of its decisions."""
    return (
        *head(record, proposal, facts),
        *outcome(record, proposal, facts),
        *issued(record),
        *listed(record, facts),
        *decided(record, proposal),
    )


def body(record: Record, proposal: Proposal, facts: Facts) -> str:
    """The body of the pull request, its short frame."""
    return publication.masked(printed(framed(record, proposal, facts)))


def details(record: Record, proposal: Proposal, facts: Facts) -> str:
    """The whole text of the proposal, which the merge agent reads: its decision, its results
    and its explainers, then its folds, each decision with its story, then the repairs'
    lists under their heading."""
    return printed(
        (
            *head(record, proposal, facts),
            *outcome(record, proposal, facts),
            *folds(record, proposal, facts),
            *headed_repairs(record, facts),
        )
    )


def printed(blocks: tuple[Block, ...]) -> str:
    """The blocks as the template prints them."""
    return TEMPLATES.get_template("pr.md.j2").render(text=Text(blocks=blocks))


def parts(record: Record, proposal: Proposal, facts: Facts) -> tuple[Part, ...]:
    """The parts of the body with their sizes, for the refusal of a body over GitHub's
    limit: the head, with each fold of a pick by time's event it holds; the results, with the
    explainers and the issue's line; the criteria's tests the base broke, when the task has
    one; the fold of the repairs' lists, when the branch has one; the fold of the files that
    lost a test, when one did; and each fold of the decisions by its name."""
    shown = (*outcome(record, proposal, facts), *issued(record))
    found: list[Part] = [
        (pr_head.PART, len(printed(head(record, proposal, facts)))),
        (OUTCOME, len(printed(shown))),
    ]
    repairs = pr_repaired.block(record, facts)
    if repairs:
        found.append((pr_repaired.PART, len(printed(repairs))))
    closed = (
        *folded_repairs(record, facts),
        *folded_removed(record),
        *decided(record, proposal),
    )
    found.extend(map(part_of, closed))
    return tuple(found)


def part_of(fold: Block) -> Part:
    """A fold of the body as a part: its summary, and its size."""
    return (pr_folds.named(fold) or OTHER, len(printed((fold,))))


def published(folder: Path, number: int, text: str) -> str:
    """Publish the text in the task's folder `folder` at a path named by the round and its
    digest, and give that path."""
    encoded = text.encode()
    short = files.digest(encoded)[:SHORT]
    named = f"pr-{number}-{short}.md"
    files.publish(folder / named, encoded)
    return named
