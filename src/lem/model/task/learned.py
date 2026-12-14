"""`learned.md`: what the first attempt of a task tried, what stopped it and what still holds,
written from its files when the owner starts it again (criterion 8 of
`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, its task 2, and questions 15 and 17
of its plan talk).

The new task's interview reads it before its first question and shows the owner two or three of
its lines, so it is short and in plain words: each part takes named parts of its inputs, never a
whole file, and the whole files go with it into the new task's folder (`resume_reads.NOTES`):

- **What he asked for**: the ask, and the first sentence of each of the owner's turns of
  `talk.md` (its `## The owner, DATE` headings).
- **What the first attempt tried**: the plan's `## Tasks`, and `handoff.md`'s `## Settled`.
- **What stopped it**: his whole message that proved the start again, each `breaker-N.md` (its
  title, which is its stop line, and its options), and `handoff.md`'s `## Open` and `## Failed`.
- **The criteria to propose** and **Changed after his last yes, not approved by him**, from the
  newest approval and the changes of it on the record (`learned_criteria.py`).
- **Draft criteria, not approved**: with no approval, each criterion of `criteria.md` on one line,
  which the interview reads as a draft, never as criteria he approved.
- **Missing**: each file it looked for and did not find.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.task import learned_criteria, learned_reads, quotes
from lem.model.task.resume_reads import LEARNED
from lem.records.base import Frozen
from lem.records.owner_word import shown

if TYPE_CHECKING:
    from lem.records.approvals import Approval
    from lem.records.owner_word import OwnerWord
    from lem.records.task import Task

NAME = LEARNED
TALK = "talk.md"
CRITERIA = "criteria.md"
HANDOFF = "handoff.md"
PLAN = "the plan"
TURN = "The owner, "
NONE = ("- none",)
# The parts the new interview reads by their headings (`skills/lem/stages/new.md`).
PROPOSED = "The criteria to propose"
UNCONFIRMED = "Changed after his last yes, not approved by him"
DRAFT = "Draft criteria, not approved"
# Who gave an approval, as `ApprovedBy` names it.
BY = MappingProxyType(
    {
        "owner": "the owner",
        "lem": "Lem in the owner's name on the fast track",
        "read": "the lead after a clean read of the personas",
        "alone": "Lem for a task of the night",
    }
)


class Text(Frozen, frozen=True, kw_only=True):
    """One file of the old task that was found: its name, as `Found.looked` names it, and its
    text."""

    name: str
    body: str


class Found(Frozen, frozen=True, kw_only=True):
    """What the app found of the old task: the files it looked for, by name (`TALK`,
    `CRITERIA`, `HANDOFF`, `PLAN` and each breaker's document), and the text of each it
    found."""

    looked: tuple[str, ...]
    texts: tuple[Text, ...] = ()

    def text(self, name: str) -> str:
        """The text of the file `name`, empty when it was not found."""
        return next((one.body for one in self.texts if one.name == name), "")

    def missing(self) -> tuple[str, ...]:
        """The files looked for and not found, in the order they were looked for."""
        found = {one.name for one in self.texts}
        return tuple(name for name in self.looked if name not in found)


def bulleted(lines: tuple[str, ...], label: str = "") -> tuple[str, ...]:
    """Each line as an item of a list, after its label."""
    return tuple(f"- {label}{line}" for line in lines)


def asked(task: Task, found: Found) -> tuple[str, ...]:
    """What he asked for: the ask, and the first sentence of each of his turns of the talk."""
    turns = (
        (one.title.removeprefix(TURN), learned_reads.opening_of(one.rows))
        for one in learned_reads.sections_of(found.text(TALK))
        if one.title.startswith(TURN)
    )
    said = (f"- His turn of {when}: {first}" for when, first in turns if first)
    ask = " ".join(task.ask.split())
    return (f"- The ask: {ask}", *said)


def tried(found: Found) -> tuple[str, ...]:
    """What the first attempt tried: the tasks of its plan, and what its hand-over settled."""
    tasks = learned_reads.first_sentences(
        learned_reads.section_of(found.text(PLAN), "Tasks")
    )
    settled = learned_reads.section_of(found.text(HANDOFF), "Settled")
    numbered = tuple(
        f"- Task {index} of the plan: {one}" for index, one in enumerate(tasks, 1)
    )
    return (*numbered, *bulleted(learned_reads.first_sentences(settled), "Settled: "))


def breaker_lines(name: str, body: str) -> tuple[str, ...]:
    """A breaker's document: its title, the stop line the owner read first, and its
    options."""
    title = quotes.title_of(body) or "no title"
    options = learned_reads.labels_of(learned_reads.section_of(body, "The options"))
    return (
        f"- {name}: {learned_reads.ended(title)}",
        *(f"  - Option {one}" for one in options),
    )


def stopped(found: Found, word: OwnerWord) -> tuple[str, ...]:
    """What stopped it: his message that proved the start again, each breaker, and what the
    hand-over left open or saw fail."""
    breakers = (
        line
        for one in found.texts
        if one.name.startswith("breaker-")
        for line in breaker_lines(one.name, one.body)
    )
    handoff = found.text(HANDOFF)
    left = learned_reads.first_sentences(learned_reads.section_of(handoff, "Open"))
    failed = learned_reads.first_sentences(learned_reads.section_of(handoff, "Failed"))
    return (
        f"- His word that started it again: {word.line()}",
        *breakers,
        *bulleted(left, "Open: "),
        *bulleted(failed, "Failed: "),
    )


def part(title: str, lines: tuple[str, ...]) -> tuple[str, ...]:
    """One part of the file: its heading, then its lines, or a bare "none" with none."""
    return (f"## {title}", "", *(lines or NONE), "")


def head_of(approval: Approval) -> str:
    """The line over the criteria to propose: the approval, who gave it and when."""
    by = BY[approval.by]
    when = shown(approval.at)
    return (
        f"Approval {approval.number}, by {by} at {when}, with each change of it that he "
        "answered Yes to:"
    )


def proposal(task: Task, approval: Approval) -> tuple[str, ...]:
    """The criteria to propose, numbered, each step of a case under its criterion."""
    texts = enumerate(learned_criteria.proposed(task, approval), 1)
    return tuple(line for number, text in texts for line in numbered(number, text))


def approved(task: Task, approval: Approval) -> tuple[str, ...]:
    """The two parts of the newest approval: the criteria to propose, and each change he did
    not confirm."""
    changes = bulleted(learned_criteria.unconfirmed(task, approval))
    return (
        *part(PROPOSED, (head_of(approval), "", *proposal(task, approval))),
        *part(UNCONFIRMED, changes),
    )


def numbered(number: int, text: str) -> tuple[str, ...]:
    """A criterion of the proposal: its sentence after its number, and each step of its case
    under it."""
    first, *rest = text.splitlines() or [""]
    return (f"{number}. {first}", *(f"   {row}" for row in rest))


def text_of(task: Task, found: Found, word: OwnerWord) -> str:
    """The whole of `learned.md` for the old task `task`, from what was `found` of its files
    and his `word` that started it again."""
    approvals = task.criteria.approvals
    if approvals:
        criteria = approved(task, approvals[-1])
    else:
        criteria = part(DRAFT, learned_reads.draft_of(found.text(CRITERIA)))
    opening = (
        f"Lem wrote this file from the files of {task.slug} when the owner started it "
        "again. Each part takes a few lines of one file; the whole files are beside it."
    )
    rows = (
        f"# What the first attempt of {task.slug} learned",
        "",
        opening,
        "",
        *part("What he asked for", asked(task, found)),
        *part("What the first attempt tried", tried(found)),
        *part("What stopped it", stopped(found, word)),
        *criteria,
        *part("Missing", bulleted(found.missing())),
    )
    return "\n".join(rows)
