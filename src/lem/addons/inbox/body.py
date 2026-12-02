"""A note or one question in the task's Inbox thread."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import cards, merges
from lem.addons.inbox.stops import block, breaker
from lem.model.criteria import skip
from lem.model.owner import picked
from lem.records.holds import Blocked, OwnerHold

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.model.owner.looks import Row
    from lem.records.landing.record import Landing

CHOICES = MappingProxyType(
    {
        "breaker": ("Help", "Park", "Drop"),
        "merge": ("Merge", "Not now"),
        "plan": ("Build", "Drop"),
    }
)


def question(found: RowFacts, plan: str | None, grilled: str | None = None) -> str:
    """The prompt and choices the owner can answer in their thread: a card in its page's own
    words, with the line of what waits and the rule of a pick by time; a merge with why the
    merge agent calls him (its whole review is attached when its file is there; else one line
    says that it is missing, `payload.Material`); the criteria with the lines of their
    grilling (`grilled`)."""
    if found.card is not None:
        return cards.question(found.card, waits(found.row))
    choices = CHOICES.get(found.row.kind, ())
    fence = "question" if choices else "question-text"
    if found.row.kind == "merge":
        label, context = merge(found)
    else:
        label, context = words(found, plan, grilled)
    lines = "\n".join(f"- [ ] {choice}" for choice in choices)
    return f":::{fence}\n{label}\n\n{context}\n\n{lines}\n:::"


def waits(row: Row) -> str | None:
    """A card's line of what waits for its answer, then the rule of a pick by time; None
    when the row has neither."""
    said = " ".join(line for line in (row.meanwhile, row.takes) if line)
    return said or None


def words(
    found: RowFacts, plan: str | None, grilled: str | None = None
) -> tuple[str, str]:
    """The question's subject and the state it asks about; for the criteria, the lines of
    their grilling after it, each one line that Lem opens."""
    kind = found.row.kind
    task = found.look.record.task
    hold = task.hold
    if kind == "plan":
        instruction = "Read the attached plan first." if plan else task.ask
        return f"Build the plan of {task.slug}, or drop it?", instruction
    if isinstance(hold, OwnerHold) and hold.on == "order":
        return f"Which task should {task.slug} wait for?", hold.line
    if kind == "criteria":
        said = (common(found)[1], skip.told(task.criteria), grilled)
        return f"Approve the criteria of {task.slug}?", "\n\n".join(filter(None, said))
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
    return f"{task.slug} waits for the owner.", row.prompt or row.why or task.ask


def merge(found: RowFacts) -> tuple[str, str]:
    """Name the full tip, and why the merge is the owner's."""
    record = found.look.record
    tip = merges.tip_of(found)
    said = merge_said(found)
    slug = record.task.slug
    return f"Merge {slug} at commit {tip}?", merge_context(record.landing, said)


def merge_said(found: RowFacts) -> str:
    """Why the merge is the owner's, in lines Lem writes: the merge agent's call with its reason
    folded into Lem's one line (its review is attached), or, for a review that would merge, the
    rule of Lem's that gives the merge to him (`model/owner/merging.calling`); then each pick by
    time of the task in one line. No text of a file stands in the block."""
    read = merges.review_of(found)
    why = " ".join((read.why or "").split()) if read else ""
    said = f"The merge agent calls the owner. {why}"
    if read is not None and read.verdict == "merge":
        said = f"The merge is the owner's: {why}"
    task = found.look.record.task
    picks = [picked.said(one) for one in picked.picks(task)]
    return "\n\n".join([said, *picks])


def merge_context(landing: Landing | None, said: str) -> str:
    """The pull request, and what the merge agent says of it."""
    pull = landing.pull if landing else None
    url = pull.url if pull else ""
    return f"{url}\n\n{said}" if url else said
