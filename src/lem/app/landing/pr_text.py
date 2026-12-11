"""The pull request's text, in the order the owner reads it (`main:land.pr_text`,
`small_text`; `docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5): the decision,
green or each reason it is not and what the owner does; then the results in at most five lines;
then the paths of the task's explainer pages; then, each in a closed fold, the request in the
owner's words, a feature's parts with their pull requests and reviews, the criteria with their
tests, each check with what it returned, each decision taken without a person and each one the
owner took, with who took it, why and its story, and the agent's notes with what was seen outside
the change (`pr_folds.py`).

The text is a function of the record, the facts of the branch and the notes, so a proposal cut
off and made again writes the same bytes. Each body is published at a path of its own,
`pr-ROUND-DIGEST.md`, which the record cites. The template only prints its blocks. A body over
GitHub's limit is refused before its send (`pr_size.py`), with its largest part by the names of
`parts`.
"""

from typing import TYPE_CHECKING

import jinja2

from lem.app.landing import (
    pr_checks,
    pr_criteria,
    pr_explainers,
    pr_fast,
    pr_folds,
    pr_head,
    pr_results,
    pr_standard,
)
from lem.app.landing.pr_inputs import Block, Text
from lem.kernel import files
from lem.model.landing import green_owner
from lem.model.landing.propose_facts import small
from lem.records.landing.record import Landing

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
    """The decision: the head's blocks, and what the owner does."""
    return (
        *pr_head.blocks(record, proposal, facts),
        pr_results.owner_does(proposal),
    )


def outcome(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The results and the task's explainers."""
    return (
        pr_results.block(record, proposal),
        *pr_explainers.block(record.task.slug, facts.explainers),
    )


def folds(record: Record, proposal: Proposal, facts: Facts) -> tuple[Block, ...]:
    """The folds: the request, a feature's parts, and the track's."""
    return (
        pr_criteria.request(record),
        *((pr_folds.fold(PARTS, facts.parts),) if facts.parts else ()),
        *tracked(record, proposal, facts),
    )


def body(record: Record, proposal: Proposal, facts: Facts) -> str:
    """The whole text of the pull request: its decision, its results and its explainers,
    then its folds."""
    return printed(
        (
            *head(record, proposal, facts),
            *outcome(record, proposal, facts),
            *folds(record, proposal, facts),
        )
    )


def printed(blocks: tuple[Block, ...]) -> str:
    """The blocks as the template prints them."""
    return TEMPLATES.get_template("pr.md.j2").render(text=Text(blocks=blocks))


def parts(record: Record, proposal: Proposal, facts: Facts) -> tuple[Part, ...]:
    """The parts of the body with their sizes, for the refusal of a body over GitHub's
    limit: the head, the results, the bar's lines, and each fold by its name, the fold of the
    checks without the bar's lines it holds."""
    lowered = pr_checks.measured(record.landing or Landing())
    found: list[Part] = [
        (pr_head.PART, len(printed(head(record, proposal, facts)))),
        (OUTCOME, len(printed(outcome(record, proposal, facts)))),
        (pr_checks.PART, lowered),
    ]
    for one in folds(record, proposal, facts):
        name = pr_folds.named(one) or OTHER
        inside = lowered if name == pr_folds.CHECKS else 0
        found.append((name, len(printed((one,))) - inside))
    return tuple(found)


def published(folder: Path, number: int, text: str) -> str:
    """Publish the text in the task's folder `folder` at a path named by the round and its
    digest, and give that path."""
    encoded = text.encode()
    short = files.digest(encoded)[:SHORT]
    named = f"pr-{number}-{short}.md"
    files.publish(folder / named, encoded)
    return named
