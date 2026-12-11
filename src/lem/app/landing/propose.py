"""`lem land propose`: the pull request's text, the push of the tip and the pull request
(`landing.md` C, row 7; E, "Push recorded first"; `stages/land.md` step 6).

The gates come first, each a refusal before anything is written or pushed, then Jev's one read
of each finding called under the bar, which may stop the step once, then the refusal of a body
over GitHub's limit (`pr_size.py`); then the text is
published at a path of its own, the push carries a lease on Lem's last push and is recorded
before the forge's call, and the forge's pull request is the task's own, edited, or a new one.
A run cut off anywhere finds what it did in git and on the forge. A feature's text lists its
parts (`model/landing/feature_said.py`). The proposal alone asks git whether the tip the owner
approved merges onto origin's base as the tip now (`propose_onto.py`), which carries his
approval over a clean rebase. A tip with no explainer page or no picture of the landing's round
is refused first, and the picture goes on the pull request after its update and before the
proposal's record (`propose_picture.py`).
"""

from dataclasses import replace as with_record
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    pr_events,
    pr_text,
    propose_made,
    propose_marks,
    propose_onto,
    propose_push,
    propose_seen,
    step,
)
from lem.app.landing.pr_size import over, refusal
from lem.app.landing.propose_picture import Picture, picture_posted, picture_ready
from lem.kernel.errors import Refusal
from lem.model.landing import feature_said, propose
from lem.model.task import merge_mark

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope


def written(
    context: Context, title: str, notes: str
) -> tuple[propose.Proposal, str, Context]:
    """The proposal and the pull request's text, or the refusal of the first gate the
    request does not pass, before anything is written or pushed. Both read the record with the
    owner's merge mark of a task that runs without him, which the push's write then writes
    (`propose_push.recorded`), so that who merges and the text say his merge."""
    found = propose_seen.gathered(context, notes)
    facts = msgspec.structs.replace(
        found,
        parts=feature_said.lines(context.world),
        events=pr_events.texts(context.folder, context.record),
        approved_onto=propose_onto.seen(context),
    )
    record = merge_mark.autonomous(context.record, context.world.now)
    proposal = propose.decide(record, context.world, facts, title)
    if isinstance(proposal, Refusal):
        raise proposal
    proposal, facts, record = propose_marks.marked(context, proposal, facts)
    record = merge_mark.autonomous(record, context.world.now)
    body = pr_text.body(record, proposal, facts)
    if over(body):
        raise refusal(record.task.slug, body, pr_text.parts(record, proposal, facts))
    return proposal, body, with_record(context, record=record)


def published(context: Context, text: str) -> str:
    """Publish the text in the task's folder under its round, and give its path."""
    landing = context.record.landing
    return pr_text.published(context.folder, landing.round if landing else 1, text)


def act(context: Context, *, title: str, notes: str) -> propose_made.Made:
    """Gate, publish the text, push, open, adopt or edit the pull request, put the picture of
    its explainer page on it, and record the proposal."""
    picture = picture_ready(context)
    proposal, text, context = written(context, title, notes)
    return opened(context, proposal, (title, text), picture)


def opened(
    context: Context,
    proposal: propose.Proposal,
    words: tuple[str, str],
    picture: Picture,
) -> propose_made.Made:
    """Publish the proposal, then keep the pull request the forge confirms, with the picture
    of its explainer page."""
    path = published(context, words[1])
    made = msgspec.structs.replace(proposal.proposed, text=path)
    record = propose_push.pushed(context, push=proposal.push)
    pull = propose_push.pulled(context, proposal, words)
    picture_posted(context, pull.number, picture)
    record = context.write(
        record,
        partial(
            propose_made.opened,
            made=made,
            pull=pull,
            read=proposal.read,
            approval=proposal.approval,
        ),
    )
    return propose_made.given(record, made, (pull, context.world.branch))


def run(folder: Path, slug: str, *, title: str, notes: str) -> Envelope:
    """`lem land propose SLUG --title TITLE --notes FILE`."""
    proposal = partial(act, title=title, notes=notes)
    envelope = step.landed(folder, slug, "propose", proposal)
    if envelope.outcome is None:
        return envelope
    made = msgspec.json.decode(envelope.outcome, type=propose_made.Made)
    return msgspec.structs.replace(envelope, say=propose_made.said(made))
