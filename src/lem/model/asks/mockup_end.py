"""The end of a version's ask: the owner's answer to "Is the mockup right?" on a version of the
mockup (`Ask.mockup`), read by its own rule, as the criteria's answer is
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, task 2; criterion 5).

The ask has one `:::question` block with three options, "Change it", "It is right" and "Cancel the
task" (`form_fault`). His notes on the version with no pick read as "Change it" with those notes,
on a page and in an Inbox reply alike, where an ask of any other kind takes a note with no pick as
no answer (`picked.pick_of`): his notes give the next version, and so end this one. A pick of "It
is right" or "Cancel the task" is that answer, with any notes beside it. A pick of "Change it" with
no note is no answer, since it names nothing to change, and the question still waits.

The Inbox keeps open a question that a reply with a note and no pick answered (task 1 (c) of the
plan, `reports/01-proof.md` of its task), so Lem withdraws it there once it took that reply as
"Change it" (`withdrawn`): no old version's question stays answerable beside the next version's.
An answer the owner picked in the Inbox owes no withdrawal there, as any Inbox answer
(`answer_owes.withdrawal_of`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, owed, page_read, picked

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.asks.answering import Applied, Step
    from lem.model.asks.reading import Parsed
    from lem.records.asks import Ask, Question
    from lem.records.base import Moment

CHANGE = "Change it"
RIGHT = "It is right"
CANCEL = "Cancel the task"
OPTIONS = frozenset((CHANGE, RIGHT, CANCEL))
FORM = (
    "one `:::question` block whose options are `Change it`, `It is right` and `Cancel the task`, "
    "the three answers of a version of the mockup"
)


def form_fault(parsed: Parsed) -> str | None:
    """What the ask of a version, `parsed`, lacks of its one form (`FORM`), or None."""
    if len(parsed.blocks) != 1:
        return FORM
    block = parsed.blocks[0]
    labels = {picked.spaced(choice.label) for choice in block.choices}
    return None if block.block == "question" and labels == OPTIONS else FORM


def noted(notes: Iterable[str | None]) -> str | None:
    """His notes as one note, each apart from the next by a blank line; None with none."""
    kept = [one.strip() for one in notes if one and one.strip()]
    return "\n\n".join(kept) or None


def read(
    question: Question,
    pick: picked.Pick | None,
    notes: tuple[str, ...],
    reply: str | None = None,
) -> picked.Pick | None:
    """The answer to the version's `question` of his `pick`, read with no fault, and his `notes`
    on the version, which the Inbox reply `reply` carried when he picked none: "Change it" with
    his notes when he picked none, his pick with his notes beside it, and None for no answer (no
    pick and no note, or "Change it" with no note)."""
    said = noted((pick.note if pick else None, *notes))
    if pick is None:
        if said is None:
            return None
        return picked.Pick(
            number=question.number,
            picked=(CHANGE,),
            words=CHANGE,
            note=said,
            reply=reply,
        )
    if pick.picked == (CHANGE,) and said is None:
        return None
    return replace(pick, note=said)


def on_page(question: Question, page: page_read.PageRead) -> page_read.PageRead:
    """What the page's feedback `page` answers the version's `question`: his notes, on the
    version and in the answer's box, read with his pick (`read`), and a feedback with no part
    of answers read as notes; any other fault stays, and leaves the page unread. His notes stay
    notes too, for the session's read."""
    worded = {one.told() for one in page.worded}
    faults = tuple(
        one for one in page.faults if one not in worded and one != page_read.NO_PART
    )
    typed = tuple(one.words for one in page.worded if one.words)
    notes = (*page.notes, *typed)
    taken = read(question, page.picks[0] if page.picks else None, notes)
    return page_read.PageRead(
        picks=() if taken is None else (taken,),
        notes=notes,
        faults=faults,
        explain=page.explain,
    )


def withdrawn(step: Step, now: Moment, ask: Ask) -> Applied:
    """The step `step` on the version's `ask`, with the withdrawal in the Inbox of each question
    it recorded, which the Inbox still holds open: his reply with notes and no pick, taken as
    "Change it" at `now`."""
    done = step(ask)
    if not done.recorded:
        return done
    numbers = tuple(one.number for one in done.recorded)
    lines = tuple(one.line() for one in done.recorded)
    words = (answer_owes.told("inbox", lines), "answered")
    due = owed.withdrawal(done.ask, numbers, words, now)
    return replace(done, ask=owed.owing(done.ask, due))


def attached(ask: Ask) -> tuple[str, ...]:
    """The version an ask of the Inbox attaches, by its path in the task's folder, whose top
    holds it; none for an ask of no version."""
    return () if ask.mockup is None else (ask.mockup,)
