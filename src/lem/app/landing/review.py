"""The due review under the landing's step lock.

After Jev's read, a valid independent read of the run that passed can supply the review.
When there is proof to judge, or the session said once that the task limits the review
(`--limited`, kept as `Landing.review_limited` before any check of the read can refuse it),
the brief gives the agent that read. A missing or invalid read
leaves the agent the whole change. Only a brief asks for an agent.

Both a copy and a file submitted with `--record` take the same decision on the bytes Lem
keeps. The write of the round puts the stop's hold too when it is due. Then the command
writes the diff and gives the session the stop's line with the address of the task's thread.
"""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    jev_items,
    propose_seen,
    review_answer,
    review_brief,
    review_changes,
    review_early,
    review_facts,
    review_stop,
)
from lem.app.landing.fast_pull import opened as draft_opened
from lem.app.landing.step import held
from lem.app.landing.step_reply import finished
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import review, review_due
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.settings.load import team_of

# The review's instruction, which a feature's brief names in its own place (`review_feature.py`).
PROMPT = "prompts/review.md"

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.model.landing.careful import Edits
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of lem land read."""

    slug: str
    record: str | None = None
    limited: bool = False
    draft: bool = False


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


def bound(record: Record) -> bool:
    """Whether the session said that the task limits the review (`limits`)."""
    return (record.landing or Landing()).review_limited is not None


def limits(context: frame.Context, *, limited: bool) -> frame.Context:
    """The context with the session's word `limited` kept in the task's record the first
    time, before any check of the read can refuse it, so that each later read of the task
    keeps the limit, also the bare `lem land read SLUG` that Lem prints."""
    if not limited or bound(context.record):
        return context
    record = context.write(
        context.record, partial(review_changes.limited, now=context.world.now)
    )
    return dataclasses.replace(context, record=record)


def briefed(context: frame.Context) -> Briefed | Reviewed:
    """Record the early review or ask for the work that remains after the checks.

    Only the session knows the task's review limits. When it said they bind (`bound`),
    a valid early review goes to the reviewer, which checks it against them, and Lem
    records none itself.
    """
    context = jev_items.asked(context, propose_seen.span(context))
    found, facts = known(context)
    brief = review_brief.made(
        context, found, facts, team_of(context.workspace.checkout).flow.topics
    )
    pair = None if brief.draft else review_early.taken(context, brief, facts)
    if pair is not None:
        if not brief.inputs.proof and not bound(context.record):
            return recorded(context, pair.answer, found, facts, report=pair.marked())
        brief = msgspec.structs.replace(brief, early=pair.source)
    return requested(context, brief, found)


def requested(
    context: frame.Context, brief: review_brief.Brief, found: review_facts.Gathered
) -> Briefed:
    """Start the span and publish the brief for the agent."""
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
    answer = review_answer.active(context.folder, context.record.task.slug, path)
    return recorded(context, answer, *known(context))


def recorded(
    context: frame.Context,
    answer: review_answer.Answer,
    found: review_facts.Gathered,
    facts: review_due.Facts,
    *,
    report: bytes | None = None,
) -> Reviewed:
    """Decide on the exact bytes that Lem accepts, then keep one round."""
    read, body = answer
    attempt = review.decide(context.record, context.world, read, facts)
    if isinstance(attempt, Refusal):
        raise attempt
    if report is not None:
        review_early.published(context.folder, attempt.attempt, body, report)
    attempt = msgspec.structs.replace(
        attempt, review=review_answer.published(context.folder, body)
    )
    draft = (context.record.landing or Landing()).draft
    verified = read.verified if draft and read.draft == draft.url else None
    kept(context, attempt, found.edits, automatic=report is not None, verified=verified)
    return attempt


def kept(
    context: frame.Context,
    attempt: Reviewed,
    edits: Edits,
    *,
    automatic: bool,
    verified: str | None,
) -> None:
    """Write the record of `attempt`, with the change's settings `edits`, and the diff of the
    stop's round when that write put the stop's hold (`review_stop.diffed`)."""

    change = partial(
        review_changes.recorded,
        review=attempt,
        world=context.world,
        edits=edits,
        source=review_changes.Source(automatic=automatic, verified=verified),
    )
    written = context.write(context.record, change)
    review_stop.diffed(context, written)


def answering(slug: str, envelope: Envelope, found: Briefed) -> Envelope:
    """The envelope of a brief, whose next is the command that takes the agent's record."""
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


def run(folder: Path, call: Call, link: str | None = None) -> Envelope:
    """`lem land read SLUG [--record FILE] [--limited]`, with the board's address `link` of
    the task's thread for the line of a stop. `limited` is kept for each later read of the
    task (`limits`), and it changes only a brief: a record is decided the same way with it or
    without it."""
    with held(folder, call.slug, "read") as opened:
        context = limits(opened, limited=call.limited)
        if call.draft and call.record is None:
            context = draft_opened(context)
        made = (
            briefed(context)
            if call.record is None
            else taken(context, path=call.record)
        )
        envelope = finished(context, "read", made)
    if isinstance(made, Briefed):
        return answering(call.slug, envelope, made)
    said = review_stop.said(folder, call.slug, made.at, link)
    return envelope if said is None else msgspec.structs.replace(envelope, say=said)
