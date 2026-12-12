"""`lem land merge-review`: the merge agent's brief, or its reply written down.

With no reply the step starts the merge agent: its dispatch on record and its brief published
at a path named by the tip and the base it reads, and the command that writes the reply down
with them and the dispatch's number. The brief names the standing text the merge agent follows
and the facts of the task (`merge_brief.py`). A reply, or `--no-answer`, of the current dispatch
of the proposed tip becomes the read of that tip on the brief's base: a verdict, or an answer
that could not be recorded, the first of which a fresh merge agent answers again
(`model/landing/mergeread.py`); a reply of a dispatch that a later one took the place of is
refused (`model/landing/dispatches.py`).

The reply's text goes into the read's own file before the read goes on record, so that a stop
between the two leaves a file that no read names, and the read is due again; then into
`merge-review.md`, the newest read's text (`model/landing/merged_read.py`). Both files hold the
reply without its section "Check your read", which the read is decided before and which goes on
the owner's explainer page of the tip alone, before the read goes on record
(`merge_questions.py`).

A read after which the merge is the owner's word goes to his Inbox only, by the board's server:
the command's `say` is then the one line the session shows (`called_line.py`).
"""

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import (
    called_line,
    changes,
    following,
    merge_brief,
    merge_questions,
    merge_step,
    merge_text,
    merge_world,
)
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.landing import (
    dispatches,
    merge_asked,
    merged_read,
    mergeread,
    read_questions,
)
from lem.records.journal.merge import ReadNoted

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope, Next
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record

WHOLE = merge_asked.WHOLE
# The reply of the read that settles, as the owner reads it beside the read: agent prose,
# written whole, never cited; for an agent that gave none, the reason in its place.
REVIEW = "merge-review.md"
# The tip, the base and the dispatch of the brief a reply answers, as the step printed them.
type Answered = tuple[str, str, int | None] | None


def pinned_of(brief: Answered) -> dispatches.Pinned:
    """The tip, base and dispatch a reply names; refused when the tip and the base are not
    given or not whole commits."""
    tip, base, number = brief or ("", "", None)
    if not (WHOLE.fullmatch(tip) and WHOLE.fullmatch(base)):
        raise Refusal(
            "brief-of",
            f"no brief of the tip {tip!r} on the base {base!r} was written: a reply is "
            "written down with the tip and the base of the brief it answers",
            "give --tip and --base as lem land merge-review printed them with the brief",
        )
    return dispatches.Pinned(tip=tip, base=base, dispatch=number)


def briefed(context: Context, brief: Answered) -> mergeread.Briefed:
    """The brief a reply answers, by its dispatch on record, with the seat that dispatch
    started; refused when no brief of its tip and base was written, or its dispatch is not
    the one that counts."""
    pinned = pinned_of(brief)
    found = dispatches.resolved(context.record, pinned)
    if isinstance(found, Refusal):
        raise found
    if not (context.folder / found.brief).is_file():
        slug = context.record.task.slug
        raise Refusal(
            "brief-of",
            f"the brief {found.brief} of dispatch {found.number} was not written",
            f"lem land merge-review {slug} writes it for a fresh agent",
        )
    tree = context.ports.git.tree(context.workspace.checkout, pinned.base)
    moved = tree != merge_world.checks_tree(context)
    return mergeread.Briefed(
        tip=pinned.tip,
        base=pinned.base,
        base_tree=tree,
        moved=moved,
        by=found.seat,
        brief=found.brief,
        dispatch=found.number,
    )


def said(reply: str | None) -> str | None:
    """The reply's words, or None for an agent that ended with no answer."""
    if reply is None:
        return None
    try:
        return Path(reply).read_text(encoding="utf-8")
    except OSError as error:
        raise Refusal(
            "reply",
            f"{reply} cannot be read ({error.strerror})",
            "--file names the merge agent's reply",
        ) from error


def noted(record: Record, *, read: MergeRead) -> Record:
    """The record with the read and its note in the journal; a read that settles with a
    verdict answers Lem's refusal of this tip for a moved base."""
    landing = record.landing
    before = landing.reads if landing else ()
    refused = landing.refused if landing else None
    answers = (
        read.verdict is not None
        and refused is not None
        and (refused.source, refused.kind, refused.tip) == ("lem", "base", read.tip)
    )
    changed = changes.landing(
        record, reads=(*before, read), refused=None if answers else refused
    )
    return changes.noted(changed, ReadNoted(at=read.at, read=read))


def recorded(context: Context, read: MergeRead, text: str | None) -> str:
    """Write the reply `text` of `read`, decided on the whole reply, into the read's own
    file without its section "Check your read", put the section's pairs on the owner's page of
    the tip when the read calls him (`merge_questions.py`), then the read on record; the review
    as written."""
    review, pairs = read_questions.parted(text or "")
    shown = f"No answer of the merge agent: {read.why}.\n" if text is None else review
    files.write_whole(context.folder / (read.review or REVIEW), shown.encode())
    record = merge_text.edited(context, context.record)
    merge_questions.written(context, noted(record, read=read), read, pairs)
    context.write(record, partial(noted, read=read))
    return shown


def act(
    context: Context, *, reply: str | None, brief: Answered, no_answer: bool
) -> merge_brief.Brief | MergeRead:
    """Publish the brief, or record the reply (or the lack of one) to the brief of `brief`."""
    if reply is None and not no_answer:
        return merge_brief.published(context)
    text = said(reply)
    read = mergeread.decide(
        context.record, briefed(context, brief), text, context.world.now
    )
    if isinstance(read, Refusal):
        raise read
    read = merged_read.reviewed(context.record.landing, read)
    shown = recorded(context, read, text)
    again = mergeread.again(read)
    if again is not None:
        raise again
    files.write_whole(context.folder / REVIEW, shown.encode())
    return read


def told(slug: str, outcome: object) -> Next | None:
    """After a brief: the command that writes the reply down, with its tip, its base and its
    dispatch."""
    if not isinstance(outcome, merge_brief.Brief):
        return None
    read = (outcome.tip, outcome.base, outcome.dispatch)
    return following.answered(slug, outcome.brief, read)


def run(folder: Path, slug: str, reply: called_line.Reply, brief: Answered) -> Envelope:
    """`lem land merge-review SLUG [--file FILE|--no-answer --tip TIP --base BASE --dispatch
    N]`, with the board's address of the task's thread for the line of a read that calls the
    owner (`called_line.py`)."""
    given = partial(act, reply=reply.text, brief=brief, no_answer=reply.no_answer)
    said = partial(called_line.called, slug, reply.link)
    hooks = merge_step.Hooks(told=partial(told, slug), said=said)
    return merge_step.landed(folder, slug, mergeread.STEP, given, hooks)
