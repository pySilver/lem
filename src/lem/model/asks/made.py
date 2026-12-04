"""An ask as the task's record keeps it: made from its parts before its send, and given the
Inbox's receipt after it (`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends").

An ask's id is `qN-MOMENT`, its number among the task's asks and the moment it was written, so
a task of the same name that comes later never shares an id, and the idempotency key
`lem-SLUG-ID` of one ask is never another's: the Inbox refuses a key it took for another body.
The Inbox's key of each question comes with the receipt, one for each block in its order.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel import clock
from lem.records.asks import Ask, Question, Receipt, Sender

if TYPE_CHECKING:
    from datetime import datetime

    from lem.model.asks.blocks import Read
    from lem.model.asks.reading import Parsed
    from lem.records.asks import CriteriaWait, Kind
    from lem.records.base import Moment


def ask_id(number: int, now: datetime) -> str:
    """The id of the task's ask number `number`, written `now`."""
    return f"q{number}-{clock.compact(now)}"


def question_of(block: Read) -> Question:
    """The record of one block: its number, its block, its question and its options."""
    recommended = block.recommended[0] if len(block.recommended) == 1 else None
    return Question(
        number=block.number,
        block=block.block,
        prompt=block.prompt or "",
        options=tuple(choice.label for choice in block.choices),
        recommended=recommended,
    )


def made(slug: str, number: int, parsed: Parsed, kind: Kind, now: Moment) -> Ask:
    """The ask number `number` of the task `slug`, of the parts `parsed` and of `kind`: its
    file is `ask/ID/question.md` of the task's folder, and its digest is set once the file is
    stored (`bound`)."""
    named = ask_id(number, now)
    return Ask(
        id=named,
        kind=kind,
        path=f"ask/{named}/question.md",
        digest="",
        title=parsed.heading or "",
        thread=slug,
        idempotency_key=f"lem-{slug}-{named}",
        asked=now,
        questions=tuple(map(question_of, parsed.blocks)),
    )


def bound(
    ask: Ask, digest: str, *, replaces: str | None, criteria: CriteriaWait | None
) -> Ask:
    """The ask with the digest of its stored text, the old card question it asks again, and
    the criteria's wait it is bound to."""
    return replace(ask, digest=digest, replaces=replaces, criteria=criteria)


def received(ask: Ask, keys: tuple[str, ...], receipt: Receipt) -> Ask:
    """The ask with the Inbox's receipt, and each question's key in the message when the Inbox
    gave one for each block; with no key bound otherwise, which its send refuses
    (`app/asks/send.py`)."""
    questions = ask.questions
    if len(keys) == len(questions):
        questions = tuple(
            replace(question, key=key)
            for question, key in zip(questions, keys, strict=True)
        )
    return replace(ask, receipt=receipt, questions=questions)


def sender_of(claude: str | None) -> Sender:
    """A session of the task as the sender, with its Claude Code id when its shell named one."""
    return Sender(by="session", claude=claude or None)


# Lem's board server as the sender of an ask no live session carries.
SERVER = Sender(by="server")


def waiting(ask: Ask) -> bool:
    """Whether a question of the ask still waits."""
    return any(question.state == "open" for question in ask.questions)
