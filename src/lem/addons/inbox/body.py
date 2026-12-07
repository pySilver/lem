"""A note or one question in the task's Inbox thread."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import merge_reasons, merges
from lem.addons.inbox.stops import block, breaker
from lem.model.landing.merge import REVIEWS
from lem.records.holds import Blocked, OwnerHold

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.landing.record import Landing

CHOICES = MappingProxyType(
    {
        "breaker": ("Help", "Park", "Drop"),
        "merge": ("Merge", "Not now"),
        "plan": ("Build", "Drop"),
    }
)


def question(found: RowFacts, plan: str | None, places: str = "") -> str:
    """The prompt and choices the owner can answer in their thread: a merge with why the
    merge agent calls him (its whole review is attached when its file is there; else one line
    says that it is missing, `payload.Material`), and `places`, the lines of its Before and
    After pairs (`framed.places`), at the question's indent before its choices, where the
    Inbox draws them."""
    choices = CHOICES.get(found.row.kind, ())
    fence = "question" if choices else "question-text"
    if found.row.kind == "merge":
        label, context = merge(found)
    else:
        label, context = words(found, plan)
    if places:
        context = f"{context}\n\n{places}"
    lines = "\n".join(f"- [ ] {choice}" for choice in choices)
    return f":::{fence}\n{label}\n\n{context}\n\n{lines}\n:::"


def words(found: RowFacts, plan: str | None) -> tuple[str, str]:
    """The question's subject and the state it asks about."""
    kind = found.row.kind
    task = found.look.record.task
    hold = task.hold
    if kind == "plan":
        instruction = "Read the attached plan first." if plan else task.ask
        return f"Build the plan of {task.slug}, or drop it?", instruction
    if isinstance(hold, OwnerHold) and hold.on == "order":
        return f"Which task should {task.slug} wait for?", hold.line
    return common(found)


def common(found: RowFacts) -> tuple[str, str]:
    """The other questions use the board's owner instruction."""
    task = found.look.record.task
    row = found.row
    hold = task.hold
    if row.kind == "breaker":
        return f"{task.slug} needs help, a park, or a drop.", breaker(found)
    if row.kind == "blocked":
        fallback = row.why or task.ask
        detail = block(task.slug, hold) if isinstance(hold, Blocked) else fallback
        return f"What should the session of {task.slug} do?", detail
    if isinstance(hold, OwnerHold):
        return f"{task.slug} waits for the owner.", hold.line
    return f"{task.slug} waits for the owner.", row.why or task.ask


def merge(found: RowFacts) -> tuple[str, str]:
    """Name the full tip, and why the merge is the owner's."""
    record = found.look.record
    tip = merges.tip_of(found)
    said = merge_said(found)
    slug = record.task.slug
    return f"Merge {slug} at commit {tip}?", merge_context(record.landing, said)


def merge_said(found: RowFacts) -> str:
    """Why the merge is the owner's, in lines Lem writes: the merge agent's call with its own
    reason folded into Lem's one line (`merge_reasons.reason`), or, for a review that would
    merge, the rule of Lem's that gives the merge to him (`model/owner/merge_calls.calling`), and
    his word that he reviews the task beside a call; then each reason the pull request is not
    green, and last, under a safe read on a moved base, the move of the base in a line of its
    own (`merge_reasons.after`). No text of a file stands in the block."""
    read = merges.review_of(found)
    record = found.look.record
    reads = record.landing.reads if record.landing else ()
    if read is not None and read.verdict == "merge":
        said = f"The merge is the owner's: {merge_reasons.flat(read.why or '')}"
    else:
        why = "" if read is None else f" {merge_reasons.reason(read, reads)}"
        said = f"The merge agent calls the owner.{why}"
        if record.task.owner_review is not None:
            said = f"{said}\n\nThe merge is the owner's: {REVIEWS}."
    return "\n\n".join((said, *merge_reasons.after(found.look)))


def merge_context(landing: Landing | None, said: str) -> str:
    """The pull request, and what the merge agent says of it."""
    pull = landing.pull if landing else None
    url = pull.url if pull else ""
    return f"{url}\n\n{said}" if url else said
