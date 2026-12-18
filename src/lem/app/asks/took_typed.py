"""`lem ask took SLUG --typed "HIS WORDS" --question ASK/N [--reply REPLY_ID | --from-page]`: the
owner's words as the answer to the question `N` of the ask `ASK`, typed in the terminal,
written in an Inbox reply with no pick, or left on a page of Lem's, which the session read as
that answer. The command line checks the proof of his word before this take
(`cli/ask/took.py`). Words that are an option's label, its spaces and its case aside, record
that pick. Check for an earlier Inbox answer (`inbox_first.py`). Keep the first answer with the
withdrawals and page stops it owes. With `--reply` keep the reply's time and mark it read.

Use the moved key for a moved question so the answer reaches the right ask. Criteria go through
`lem criteria approve` or `change --typed`. A change of his needs a bare Yes or No. Only the
Inbox card takes a mockup answer (`took_version.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_first, inbox_read, taking
from lem.app.asks.took_out import Took, Typed
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import (
    bare_answer,
    mockup_end,
    moved,
    moved_criteria,
    page_end,
    picked,
    typed_reply,
)
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.ports.plannotator_threads import Thread
    from lem.records.asks import Ask, Question
    from lem.records.task import Task


def question_of(ask: Ask, number: str, slug: str) -> Question:
    """The question `number` of the ask of the task `slug`; refused when it has none."""
    numbered = {str(one.number): one for one in ask.questions}
    found = numbered.get(number)
    if found is None:
        raise Refusal(
            "no-question",
            f"the ask {ask.id} has no question {number} (it has {len(ask.questions)})",
            f"lem ask show {slug} lists each question that waits as ASK/N",
        )
    return found


def criteria_refused(ask: Ask, slug: str) -> Refusal:
    """The refusal of typed words for the criteria's question."""
    question = ask.criteria.question if ask.criteria else ""
    return Refusal(
        "criteria-answer",
        f"the ask {ask.id} asks for the owner's yes to the criteria, whose answer is the "
        "criteria wait's own",
        f"his yes: lem criteria approve {slug} --shown MARK --question {question} --source "
        f'typed --typed SENTENCE; his No: lem criteria change {slug} --typed --words "HIS NOTE" '
        f"--question {question} --source typed; SENTENCE and HIS NOTE are each one whole "
        "sentence of a message the owner typed in this session after the ask; for his words "
        "in a reply in the Inbox, each command takes --source inbox --reply ID in place of "
        "--source typed, and his yes takes no --typed SENTENCE",
    )


def moved_refusal(task: Task, key: str) -> Refusal | None:
    """The refusal of his words for the question `key` (`ASK/N`) of the session, when a move
    took it to the Inbox: the key of the moved ask's question that carries it; None when no
    move took it."""
    found = moved.carrier(task, key)
    carried = moved.question_at(task, key)
    if found is None or carried is None or carried.state == "open":
        return None
    ask, question = found
    named = f"{ask.id}/{question.number}"
    return Refusal(
        "ask-moved",
        f"the question {key} of {task.slug} moved to the owner's Inbox while he was away from "
        f"the Mac, where the question {named} carries it",
        f'take his words there: lem ask took {task.slug} --typed "HIS WORDS" --question {named}',
    )


def pick_of(question: Question, words: str, reply: str | None = None) -> picked.Pick:
    """His words as an answer to `question`, from the Inbox reply `reply` when they came from
    one: a pick when they are one of its options."""
    labels = {picked.spaced(option).casefold(): option for option in question.options}
    label = labels.get(picked.spaced(words).casefold())
    if label is None or question.block == "question-text":
        return picked.Pick(
            number=question.number, words=picked.spaced(words), reply=reply
        )
    return picked.Pick(
        number=question.number, picked=(label,), words=label, reply=reply
    )


def step_of(
    ask: Ask, typed: Typed, slug: str, thread: Thread | None = None
) -> taking.Step:
    """The step that records his words on their question of the task `slug`, with the moment
    the Inbox took the reply they came from, as the ask's thread `thread` gives it; the
    questions whose words his reply carried and no take read (`carried_of`) keep it unhandled
    while one holds them, and alone let a take keep the reply as read on a question that no
    longer waits."""
    question = question_of(ask, typed.number, slug)
    replied = (typed.reply, carried_of(ask, typed, thread))
    pick = pick_of(question, typed.words, typed_reply.reply_of(question, replied))
    taken_at = {one.id: one.created_at for one in thread.messages} if thread else {}
    came = ("typed", clock.now(), None)
    return typed_reply.step(picked.dated((pick,), taken_at)[0], came, replied)


def thread_of(ask: Ask, typed: Typed, plannotator: Plannotator) -> Thread | None:
    """The thread of the ask's message, read once, when his words came from a reply of the
    Inbox; none for words typed in the session, or for an ask the Inbox never took."""
    if typed.reply is None or ask.receipt is None:
        return None
    return plannotator.thread(ask.receipt.thread_id)


def carried_of(ask: Ask, typed: Typed, thread: Thread | None) -> tuple[int, ...]:
    """The questions of `ask` whose words the reply `typed` names carried and no take read, as
    the Inbox's record of the ask's message in `thread` gives them; none with no reply, or for
    the one question of an ask that waits, which needs no such read."""
    if thread is None or typed.reply is None:
        return ()
    if not typed_reply.read_first(ask, typed.number):
        return ()
    return inbox_read.carried(ask, typed.reply, thread)


def card_refused(ask: Ask, typed: Typed, slug: str) -> Refusal:
    """The refusal of his words for the question of the version `ask` shows, which he answers
    only on its card in the Inbox."""
    return Refusal(
        "mockup-card",
        f"the owner's words for {typed.question} of {slug} answer no version of the mockup, and "
        f"nothing is recorded: he answers the version {ask.mockup} only on its card in the "
        f'Inbox, with one pick, "{mockup_end.CHANGE}", "{mockup_end.RIGHT}" or '
        f'"{mockup_end.CANCEL}", and his notes in the same reply',
        f"tell him so in one line, with the link of the task's thread (lem ask show {slug})",
    )


def refused(task: Task, ask: Ask, typed: Typed) -> None:
    """Refuse his words for the question of a version of the mockup, for a question a move
    took to the Inbox, or for the question the criteria's wait answers."""
    if mockup_end.is_version(ask):
        raise card_refused(ask, typed, task.slug)
    refusal = moved_refusal(task, typed.question)
    if refusal is not None:
        raise refusal
    if ask.criteria is None:
        return
    criteria = moved_criteria.criteria_numbers(task, ask)
    if typed.number in map(str, criteria):
        raise criteria_refused(ask, task.slug)


def answered_first(
    task: Task, ask: Ask, typed: Typed, plannotator: Plannotator
) -> None:
    """Refuse his words typed in the session while the Inbox holds his earlier answer to their
    question (`inbox_first.py`); words from an Inbox reply read no thread for it."""
    if typed.reply is None:
        question = question_of(ask, typed.number, task.slug)
        inbox_first.checked(task, ask, question, plannotator)


def took(folder: Path, slug: str, typed: Typed, plannotator: Plannotator) -> Took:
    """Take his words `typed` as the answer to the question they name."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    ask = taking.found(record, typed.ask)
    refused(record.task, ask, typed)
    answered_first(record.task, ask, typed, plannotator)
    if ask.change is not None:
        bare_answer.checked(slug, ask, typed.question, typed.words, typed.reply)
    step = step_of(ask, typed, slug, thread_of(ask, typed, plannotator))
    done = taking.wrote(state, slug, ask.id, step)
    return taking.settled(
        state,
        slug,
        plannotator,
        Took(
            task=slug,
            recorded=done.recorded,
            before=done.before,
            waiting=page_end.waiting(done.ask),
        ),
    )
