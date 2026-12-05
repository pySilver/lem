"""A withdrawal decided while the ask's send was under way, put due by its receipt
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1, decision 4 of the task).

An ask is on record before its send and gets its receipt after it (`app/asks/send.py`), so a
withdrawal written between the two (the owner's "go alone" from his phone in that second, a
`lem ask close`) has no key in the Inbox's message to name. It keeps its words on the ask
(`owed.settled`), and the receipt's write puts it due with the keys the receipt gives, in that
same write; the command that wrote the receipt runs it at once, so the question leaves his Inbox
and he never answers a question whose pick Lem took.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import owed

if TYPE_CHECKING:
    from lem.records.asks import Ask


def released(ask: Ask) -> Ask:
    """`ask`, given its receipt, with its held withdrawal put due over the questions it
    withdrew with no answer; as it is with none held, or before its receipt."""
    held = ask.held_withdrawal
    if held is None or ask.receipt is None:
        return ask
    numbers = tuple(
        one.number
        for one in ask.questions
        if one.state != "open" and one.answer is None
    )
    due = owed.withdrawal(ask, numbers, (held.body, held.named), held.since)
    return owed.owing(replace(ask, held_withdrawal=None), due)
