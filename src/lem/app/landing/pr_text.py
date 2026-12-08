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
`pr-ROUND-DIGEST.md`, which the record cites. The template only prints its blocks.
"""

from typing import TYPE_CHECKING

import jinja2

from lem.app.landing import (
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

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.propose import Proposal
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

SHORT = 12
PARTS = "Parts"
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


def body(record: Record, proposal: Proposal, facts: Facts) -> str:
    """The whole text of the pull request: its decision, its results and its explainers,
    then its folds."""
    decision = (
        *pr_head.blocks(record, proposal, facts),
        pr_results.owner_does(proposal),
    )
    short = (
        pr_results.block(record, proposal),
        *pr_explainers.block(record.task.slug, facts.explainers),
    )
    folds = (
        pr_criteria.request(record),
        *((pr_folds.fold(PARTS, facts.parts),) if facts.parts else ()),
        *tracked(record, proposal, facts),
    )
    text = Text(blocks=(*decision, *short, *folds))
    return TEMPLATES.get_template("pr.md.j2").render(text=text)


def published(folder: Path, number: int, text: str) -> str:
    """Publish the text in the task's folder `folder` at a path named by the round and its
    digest, and give that path."""
    encoded = text.encode()
    short = files.digest(encoded)[:SHORT]
    named = f"pr-{number}-{short}.md"
    files.publish(folder / named, encoded)
    return named
