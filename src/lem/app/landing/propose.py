"""`lem land propose`: the pull request's text, the push of the tip and the pull request
(`stages/land.md` step 6). The gates come
first, each a refusal before anything is written or pushed, then Jev's one read of each finding
called under the bar, which may stop the step once, then the refusal of a body over GitHub's
limit (`pr_size.py`), which first puts the hold of a release on the task when the body printed
with no decisions of the build's notes is over the limit still: Lem's own lines, which only a
newer Lem makes shorter (`model/landing/waits_for.released`); then the body, and the details
the merge agent reads beside it (`pr_text.details`), are each published at a path of their own,
the push carries a lease on Lem's last push and is recorded before the forge's call, and the
forge's pull request is the task's own, edited, or a new one. A run cut off anywhere finds what
it did in git and on the forge. A tip with no explainer page or no picture of the landing's
round is refused first, and the picture goes on the pull request after its update and before
the proposal's record (`propose_picture.py`). The board server's run at the front of the merge
line judges the proposal before the push (`front_judge.py`), and pushes nothing for one that
does not keep the authority of its run.
"""

from dataclasses import replace as with_record
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app import publication
from lem.app.criteria import protected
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
from lem.app.landing.fast_pull import own, ready
from lem.app.landing.pr_folds import parted
from lem.app.landing.pr_size import LIMIT, held, ours_refusal, over, refusal
from lem.app.landing.propose_picture import Picture, picture_posted, picture_ready
from lem.kernel import files, release
from lem.kernel.errors import Refusal
from lem.model.landing import feature_said, front_judge, propose
from lem.model.task import merge_mark

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope
    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record

DETAILS = "pr-details"


def written(
    context: Context, title: str, notes: str
) -> tuple[propose.Proposal, tuple[str, str], Context]:
    """The proposal, the pull request's body and the details the merge agent reads beside
    it, or the refusal of the first gate the request does not pass, before anything is written
    or pushed. All read the record with the owner's merge mark of a task that runs without
    him, which the push's write then writes (`propose_push.recorded`), so that who merges and
    the texts say his merge."""
    proposal, facts, record = decided(context, title, notes)
    proposal, facts, record = propose_marks.marked(context, proposal, facts)
    if not proposal.proposed.link_case:
        record = merge_mark.autonomous(record, context.world.now)
    texts = texts_of(context, record, (proposal, facts))
    return proposal, texts, with_record(context, record=record)


def decided(
    context: Context, title: str, notes: str
) -> tuple[propose.Proposal, Facts, Record]:
    """The proposal `propose.decide` makes of the facts of the branch, with the record it read
    (the owner's merge mark of a task that runs without him), or the refusal of the first gate
    the request does not pass; nothing is written or pushed."""
    found = propose_seen.gathered(context, notes)
    facts = msgspec.structs.replace(
        found,
        parts=feature_said.lines(context.world),
        events=pr_events.texts(context.folder, context.record),
        approved_onto=propose_onto.seen(context),
    )
    record = context.record
    if not context.world.link_case:
        record = merge_mark.autonomous(record, context.world.now)
    proposal = propose.decide(record, context.world, facts, title)
    if isinstance(proposal, Refusal):
        raise proposal
    return proposal, facts, record


def judged(context: Context, proposal: propose.Proposal) -> None:
    """Refuse the board server's run at the front of the merge line when `proposal` does not
    keep the authority that holds the task's place in the line (`front_judge.py`)."""
    refused = front_judge.refusal(context.record, context.world.rules.land, proposal)
    if refused is not None:
        raise refused


def texts_of(
    context: Context, record: Record, made: tuple[propose.Proposal, Facts]
) -> tuple[str, str]:
    """The pull request's body and the proposal's details (`made`: the proposal and its
    facts), or the refusal of a body over GitHub's limit, which only the body's size decides
    (`oversized`)."""
    proposal, facts = made
    body = pr_text.body(record, proposal, facts)
    if over(body):
        raise oversized(context, record, made, body)
    return body, pr_text.details(record, proposal, facts)


def oversized(
    context: Context,
    record: Record,
    made: tuple[propose.Proposal, Facts],
    body: str,
) -> Refusal:
    """The refusal of `body` over GitHub's limit. When the body printed with no decisions of
    the build's notes (`pr_folds.parted`) is over it still, Lem's own lines make it too long:
    the hold of a release after the one that runs goes on the task first, through the record's
    revision under the step's lock, and the refusal says the task waits for it; else the
    session makes its notes shorter, with no hold."""
    slug = record.task.slug
    parts = pr_text.parts(record, *made)
    own = len(own_of(record, made))
    if own <= LIMIT:
        return refusal(slug, body, parts)
    running = release.running()
    refused = ours_refusal(slug, body, parts, own=own, running=running)
    held(context, record, refused, running)
    return refused


def own_of(record: Record, made: tuple[propose.Proposal, Facts]) -> str:
    """The pull request's body printed with no decisions of the build's notes (`made`: the
    proposal and its facts): Lem's own lines, which the session cannot make shorter."""
    proposal, facts = made
    _, rest = parted(proposal.notes)
    return pr_text.body(record, msgspec.structs.replace(proposal, notes=rest), facts)


def published(context: Context, text: str) -> str:
    """Publish the text in the task's folder under its round, and give its path."""
    return pr_text.published(context.folder, round_of(context), text)


def details_published(context: Context, details: str) -> str:
    """Publish the details in the task's folder at `pr-details-ROUND-DIGEST.md`, named by
    their own digest, so that a second proposal of the round whose body is the same and whose
    details are not publishes a second file, and give its path."""
    encoded = details.encode()
    short = files.digest(encoded)[: pr_text.SHORT]
    named = f"{DETAILS}-{round_of(context)}-{short}.md"
    files.publish(context.folder / named, encoded)
    return named


def round_of(context: Context) -> int:
    """The landing's round, 1 before the landing has one."""
    landing = context.record.landing
    return landing.round if landing else 1


def act(
    context: Context, *, title: str, notes: str, front: bool = False
) -> propose_made.Made:
    """Gate, publish the body and the details, push, open, adopt or edit the pull request,
    put the picture of its explainer page on it, and record the proposal. In the board
    server's run at the front of the merge line (`front`), the proposal is judged before the
    push: one that does not keep the run's authority is refused, with nothing pushed."""
    protected.checked(
        context.ports.git,
        context.worktree,
        context.record.task.criteria,
        context.world.tip,
    )
    picture = picture_ready(context)
    proposal, texts, context = written(context, title, notes)
    if front:
        judged(context, proposal)
    words = (title, texts[0])
    return opened(context, proposal, words, picture, details=texts[1])


def opened(
    context: Context,
    proposal: propose.Proposal,
    words: tuple[str, str],
    picture: Picture,
    *,
    details: str,
) -> propose_made.Made:
    """Publish the proposal's body and its details, then keep the pull request the forge
    confirms, with the picture of its explainer page."""
    own(context, proposal.adopt, words)
    publication.check("pull request", "\n".join(words))
    made = msgspec.structs.replace(
        proposal.proposed,
        text=published(context, words[1]),
        details=details_published(context, details),
    )
    record = propose_push.pushed(context, push=proposal.push, link_case=made.link_case)
    pull = propose_push.pulled(context, proposal, words)
    picture_posted(context, pull.number, picture)
    ready(context, pull)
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
