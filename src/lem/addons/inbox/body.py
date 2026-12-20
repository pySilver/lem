"""A note or one question in the task's Inbox thread."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import merge_reasons, merges, recommend, review_hold, stops
from lem.model.landing import merge_careful, owner_repair, repair_offer, stop_offer
from lem.model.landing.merge import REVIEWS, WITHOUT
from lem.records.holds import Blocked, OwnerHold

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.landing.propose import MergeOffer, MergeRead
    from lem.records.landing.record import Landing

type Lines = tuple[str, ...]

# The question of a breaker whose document names no option (`breaker_ask.py` asks the options
# of one that does), and what Help and Start again do. A breaker offers help, start again and
# drop. The bare label of Start again is the pick `lem task again --reply` takes
# (`app/tasks/again_word.py`, `PICK`).
BREAKER = "Help, Start again or Drop?"
HELP = (
    "Help — you talk it through with the task's session, and the task goes on from what you "
    "decide"
)
AGAIN = "Start again — the task starts over from the base, with what it learned"
DROP = "Drop — the task ends, and nothing is merged"
# The review stop comes first in its message. The bare label of each
# of its choices, in small letters, is the answer word of `lem land answer`.
STOP = "Repair, Merge or Drop?"
REPAIR = "Repair — once more: one builder fixes the open must-fix, and one more review round runs"
# The Repair of a stop whose round offers a fix (`model/landing/stop_offer.py`): his pick sends
# each fix listed under the question, and a note of his adds to them.
STOP_FIX_REPAIR = (
    "Repair — once more: one builder makes the fixes listed below, with your note when you "
    "write one, and one more review round runs"
)
STOP_DROP = (
    "Drop — the task ends, and its pull request stays open for the owner to close"
)
# One answer merges in his name with the reasons the message lists under the block
# (`stop_parts.py`), also in an autonomous task, and a reason it did not list asks him again.
FILED = (
    "Merge — with the findings filed: each open must-fix is written as an item in "
    "docs/backlog/, and this answer merges the pull request in the owner's name, not green, "
    "with the reasons listed below, also in an autonomous task; a reason not listed below (a "
    "new one after this answer, or a call of the merge agent) brings the merge question to "
    "the owner"
)
# On Repair, `lem land repair` takes the owner's note as his word on what to repair.
# With no note, ask for it (`ASK_REPAIR`). The proof reads the bare label.
MERGE_REPAIR = (
    "Repair — one builder makes the repair your note names, then one review round reads it; "
    "the tip does not merge"
)
# The Repair of a merge question whose call offers a fix and no `Check:` (`repair_offer.fix_of`):
# his pick sends that fix, and a note of his adds to it. A fix beside a `Check:` gets
# `MERGE_REPAIR`, since his bare Repair then asks what to repair.
FIX_REPAIR = (
    "Repair — one builder makes the fix shown above, with your note when you write one, then "
    "one review round reads it; the tip does not merge"
)
# The lines of a call's offer, each by its label, in the order the question shows them.
OFFERED = ("Failure", "Risk", "Fix", "Check")
# The question of what to repair after his Repair with no note, a question in words, and what
# comes of his answer.
ASK_REPAIR = "What should the repair of {slug} at commit {tip} change?"
REPAIRS = (
    "Describe the change for the builder. One review round checks the repair. "
    f"To return to the merge question, reply with only {owner_repair.BACK}. "
    "Lem waits for your approval before it merges."
)
# The line of the merge question that goes to him again after the builder of his repair of
# its tip committed nothing.
NO_COMMIT = "Lem asks again, since the repair '{what}' made no commit: {why}"
# The kind of a merge question, which is also the merge agent's verdict of a merge.
MERGE = "merge"
# Each choice says what happens next. The Inbox gives back the bare label
# of a choice written `- [ ] LABEL — WHAT HAPPENS`.
CHOICES = MappingProxyType(
    {
        "breaker": (HELP, AGAIN, DROP),
        MERGE: ("Merge", MERGE_REPAIR, "Not now"),
        "plan": (
            "Build — builders start on the task's branch",
            "Drop — the task ends, and nothing is built or merged",
        ),
        "stop": (REPAIR, FILED, STOP_DROP),
    }
)


def question(found: RowFacts, places: str = "") -> str:
    """Put the merge agent's reason, its offer and Before and After pairs inside the question
    where the Inbox draws them. Recommend Merge only when the agent would merge, Repair only when
    its offer or the stop's rule does. Keep a breaker's or plan's case above the block and the
    rest below it. A review stop asks first. A repair with no note asks for words alone.
    """
    choices = choices_of(found)
    fence = "question" if choices else "question-text"
    label, context = words(found)
    inside = inside_of((context, places), choices, recommend.of(found))
    return f":::{fence}\n{label}\n\n{inside}\n:::"


def choices_of(found: RowFacts) -> Lines:
    """The choices of the question of `found`; none for a question in words, as the question
    of what to repair is (`merges.repairs`). The Repair of a stop that offers a fix sends it, as
    does that of a call whose fix his Repair sends (`repair_offer.fix_of`: none beside a
    `Check:`)."""
    if merges.repairs(found):
        return ()
    kind = stops.kind_of(found)
    read = merges.review_of(found) if kind == MERGE else None
    if call_offer(read) is not None and repair_offer.fix_of(read):
        return ("Merge", FIX_REPAIR, "Not now")
    if kind == "stop" and stop_offer.fixes(review_hold.must(found)):
        return (STOP_FIX_REPAIR, FILED, STOP_DROP)
    return CHOICES.get(kind, ())


def call_offer(read: MergeRead | None) -> MergeOffer | None:
    """What the call of `read` offers the owner; None for a merge, or a call with no offer."""
    return read.offer if read is not None and read.verdict == "call" else None


def inside_of(parts: Lines, choices: Lines, after: Lines = ()) -> str:
    """The lines under a question's prompt: each part of its context that it has, then its
    choices, then each line of `after` (its `Recommended:` and `Why:` lines)."""
    said = "".join(f"{part}\n\n" for part in parts if part)
    listed = "\n".join(f"- [ ] {choice}" for choice in choices)
    return "\n\n".join((said + listed, *after))


def words(found: RowFacts) -> tuple[str, str]:
    """The question's subject and the state it asks about."""
    kind = found.row.kind
    if kind == MERGE:
        return merge(found)
    task = found.look.record.task
    hold = task.hold
    if kind == "plan":
        return f"Build the plan of {task.slug}, or drop it?", ""
    if kind == "breaker":
        return BREAKER, ""
    if isinstance(hold, OwnerHold) and hold.on == "order":
        return f"Which task should {task.slug} wait for?", hold.line
    return common(found)


def common(found: RowFacts) -> tuple[str, str]:
    """The other questions use the board's owner instruction; the block of the review's stop
    asks its own question, with its choices alone (`STOP`)."""
    task = found.look.record.task
    row = found.row
    hold = task.hold
    if stops.kind_of(found) == "stop":
        return STOP, ""
    if row.kind == "blocked":
        fallback = row.why or task.ask
        detail = stops.block(task.slug, hold) if isinstance(hold, Blocked) else fallback
        return f"What should the session of {task.slug} do?", detail
    if isinstance(hold, OwnerHold):
        return f"{task.slug} waits for the owner.", hold.line
    return f"{task.slug} waits for the owner.", row.why or task.ask


def merge(found: RowFacts) -> tuple[str, str]:
    """Name the full tip, and why the merge is the owner's; of the question of what to repair,
    its own words (`repair`)."""
    if merges.repairs(found):
        return repair(found)
    record = found.look.record
    tip = merges.tip_of(found)
    said = merge_said(found)
    slug = record.task.slug
    return f"Merge {slug} at commit {tip}?", merge_context(record.landing, said)


def repair(found: RowFacts) -> tuple[str, str]:
    """The question of what to repair: the full tip of his repair, and what his answer
    starts."""
    record = found.look.record
    tip = merges.tip_of(found)
    asked = ASK_REPAIR.format(slug=record.task.slug, tip=tip)
    return asked, merge_context(record.landing, REPAIRS)


def merge_said(found: RowFacts) -> str:
    """Say why the owner decides the merge (`merge_reasons.reason`), with his mark, what a call
    offers (`offered`) and any repair that made no commit. Follow with each reason the pull
    request is not green and any safe move of the base (`merge_reasons.after`). Keep file text
    out of the question block.
    """
    read = merges.review_of(found)
    record = found.look.record
    reads = record.landing.reads if record.landing else ()
    if read is not None and read.verdict == MERGE:
        said = f"The merge is the owner's: {merge_reasons.flat(read.why or '')}"
    else:
        why = "" if read is None else f" {merge_reasons.reason(read, reads)}"
        said = f"The merge agent calls the owner.{why}"
        if record.task.owner_review is not None:
            why = WITHOUT if merge_careful.runs_without(record) else REVIEWS
            said = f"{said}\n\nThe merge is the owner's: {why}."
    return "\n\n".join((said, *after_said(found)))


def offered(read: MergeRead | None) -> str:
    """The lines of what the call of `read` offers, each by its label (`OFFERED`), one to a
    line; nothing for a merge, or for a call with no offer."""
    offer = call_offer(read)
    if offer is None:
        return ""
    said = (offer.failure, offer.risk, offer.fix, offer.check)
    pairs = zip(OFFERED, said, strict=True)
    return "\n".join(
        f"{label}: {merge_reasons.flat(one)}" for label, one in pairs if one
    )


def after_said(found: RowFacts) -> Lines:
    """The lines after Lem's line of why the merge is the owner's: what the call offers
    (`offered`), when it offers something; the line that says the builder of his repair of the
    proposed tip committed nothing, with the builder's reason, when it did; then the lines of
    `merge_reasons.after`."""
    said = no_commit(found.look.record.landing)
    offer = offered(merges.review_of(found))
    after = merge_reasons.after(found.look)
    return tuple(filter(None, (offer, said, *after)))


def no_commit(landing: Landing | None) -> str | None:
    """The line that says his newest repair of the proposed tip made no commit, by what its
    builder made (`repair_offer.shown`, the merge agent's fix when it had one) and the
    builder's reason; None when no such repair ended."""
    ended = None if landing is None else owner_repair.ended(landing)
    if ended is None or ended.ended is None:
        return None
    if ended.what is None:
        return "You went back to the merge question. No builder started."
    return NO_COMMIT.format(what=repair_offer.shown(ended), why=ended.ended.why)


def merge_context(landing: Landing | None, said: str) -> str:
    """The pull request, and what the merge agent says of it."""
    pull = landing.pull if landing else None
    url = pull.url if pull else ""
    return f"{url}\n\n{said}" if url else said
