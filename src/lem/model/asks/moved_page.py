"""A page over the session whose questions a move took to the Inbox (`moved.py`;
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2, case b of question 1 of the
plan talk).

The receipt's write of a moved ask marks each page of the asks it carries `stopped`, before Lem
stops its program. When the owner answered on the page just before that write, the page printed
his decision all the same: his answer came first, so Lem takes it, on the moved ask's questions
that carry the page's, from the page at the Mac, and their withdrawal in the Inbox is due.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import moved, page_end

if TYPE_CHECKING:
    from lem.model.asks.explain_asked import Request
    from lem.model.asks.picked import Pick
    from lem.model.asks.unread import Unread
    from lem.records.asks import Ask
    from lem.records.task import Task


def took_page(task: Task, ask: Ask, number: int) -> Ask | None:
    """The moved ask whose receipt took the questions the page `number` of `ask` shows, or
    None when no move took them."""
    for key in page_end.keys_of(ask, number):
        found = moved.carrier(task, f"{ask.id}/{key}")
        carried = moved.question_at(task, f"{ask.id}/{key}")
        left = carried is not None and carried.state != "open"
        if found is not None and left:
            return found[0]
    return None


def redirected[Read: (Pick, Unread, Request)](
    target: Ask, ask_id: str, found: tuple[Read, ...]
) -> tuple[Read, ...]:
    """The answers `found` to questions of the ask `ask_id`, the picks Lem read, his words it
    left for the session or his requests for an explainer, each as the answer to the question
    of the moved ask `target` that carries it; one to a question it does not carry is left
    out."""
    numbers = {
        key: one.number
        for one, key in zip(target.questions, target.moved_from, strict=True)
    }
    return tuple(
        replace(one, number=numbers[f"{ask_id}/{one.number}"])
        for one in found
        if f"{ask_id}/{one.number}" in numbers
    )
