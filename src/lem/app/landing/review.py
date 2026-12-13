"""`lem land read`: the brief of the review that is due, or the record of the review an agent
ran.

With no file the step asks Jev about each item the branch adds with `worth: no` and each line
of the report's `## Seen, not filed` that carries `under:`, which may stop it
(`app/landing/jev_items.py`), then publishes the brief and the backlog's lists beside it
(`app/landing/review_brief.py`), starts the review's span, and names next the command that
takes the agent's record. With `--record FILE` it reads the agent's JSON, in the form
`prompts/review.md` gives
(`model.landing.review_said.Said`), and records it for the attempt and the tip now, or refuses
it with what is wrong. A feature's review follows `prompts/feature-review.md`, which its brief
names. When that record makes the stop after review rounds that keep leaving a must-fix, its
write holds the stop's hold too, with the list of every reason the pull request is not green
then, from the world and the change's edits of Lem's settings this command read
(`review_changes.recorded`); the command writes the diff of the reviewed commit against the
base into the task's folder (`stop_diff.py`), and its `say` is the stop's one line, which names
that diff, with the board's address of the task's thread (`review_stop.line`).
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    jev_items,
    propose_seen,
    review_answer,
    review_brief,
    review_changes,
    review_facts,
    review_stop,
    step,
)
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import review, review_due
from lem.records.base import Frozen
from lem.records.landing.review import Reviewed
from lem.settings.load import team_of

# The review's instruction, which a feature's brief names in its own place (`review_feature.py`).
PROMPT = "prompts/review.md"

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.model.landing.careful import Edits


class Briefed(Frozen, frozen=True, kw_only=True):
    """The brief, published: the attempt and the tip the record names, the floor, the brief's
    path in the task's folder, where the record goes, and the brief itself."""

    attempt: int
    tip: str
    floor: str
    floor_why: str
    path: str
    record: str
    brief: review_brief.Brief


def known(context: frame.Context) -> tuple[review_facts.Gathered, review_due.Facts]:
    """The facts of the change, and what a review's record is checked against."""
    found = review_facts.gathered(context)
    return found, review_facts.facts(context, found)


def briefed(context: frame.Context) -> Briefed:
    """Publish the brief of the review that is due, and start its span, after Jev's read of
    each item the branch adds with `worth: no` and each line of the report called under the
    bar (`jev_items.py`)."""
    context = jev_items.asked(context, propose_seen.span(context))
    found, facts = known(context)
    topics = team_of(context.workspace.checkout).flow.topics
    brief = review_brief.made(context, found, facts, topics)
    context.write(
        context.record,
        partial(review_changes.started, attempt=brief.attempt, now=context.world.now),
    )
    return Briefed(
        attempt=brief.attempt,
        tip=brief.tip,
        floor=brief.floor,
        floor_why=brief.floor_why,
        path=review_brief.published(context, brief, found),
        record=brief.record,
        brief=brief,
    )


def taken(context: frame.Context, *, path: str) -> Reviewed:
    """Record the review of the file at `path`, or refuse it."""
    read, body = review_answer.active(context.folder, context.record.task.slug, path)
    found, facts = known(context)
    attempt = review.decide(context.record, context.world, read, facts)
    if isinstance(attempt, Refusal):
        raise attempt
    attempt = msgspec.structs.replace(
        attempt, review=review_answer.published(context.folder, body)
    )
    kept(context, attempt, found.edits)
    return attempt


def kept(context: frame.Context, attempt: Reviewed, edits: Edits) -> None:
    """Write the record of `attempt`, with the change's settings `edits`, and the diff of the
    stop's round when that write put the stop's hold (`review_stop.diffed`)."""
    written = context.write(
        context.record,
        partial(
            review_changes.recorded,
            review=attempt,
            world=context.world,
            edits=edits,
        ),
    )
    review_stop.diffed(context, written)


def answering(slug: str, envelope: Envelope) -> Envelope:
    """The envelope of a brief, whose next is the command that takes the agent's record."""
    found = msgspec.json.decode(envelope.outcome or b"null", type=Briefed)
    attempt = found.attempt
    feature = found.brief.feature
    prompt = feature.prompt if feature else PROMPT
    following = Next(
        act="spawn",
        job="review",
        command=f"lem land read {slug} --record FILE",
        paths=(found.path,),
        why=(
            f"a review agent reads the change as {prompt} says, with the brief "
            f"{found.path}, and writes FILE, {found.record} in the task's folder: the record "
            f"of attempt {attempt}, which this command takes"
        ),
    )
    return msgspec.structs.replace(envelope, following=following)


def stopped(folder: Path, slug: str, envelope: Envelope, link: str | None) -> Envelope:
    """The envelope of a record, with the stop's one line when its write put the stop's hold."""
    attempt = msgspec.json.decode(envelope.outcome or b"null", type=Reviewed)
    said = review_stop.said(folder, slug, attempt.at, link)
    return envelope if said is None else msgspec.structs.replace(envelope, say=said)


def run(folder: Path, slug: str, path: str | None, link: str | None = None) -> Envelope:
    """`lem land read SLUG [--record FILE]`, with the board's address `link` of the task's
    thread for the line of a stop."""
    if path is None:
        return answering(slug, step.landed(folder, slug, "read", briefed))
    envelope = step.landed(folder, slug, "read", partial(taken, path=path))
    return stopped(folder, slug, envelope, link)
