"""`lem ask took SLUG --typed "HIS WORDS" --question ASK/N [--reply REPLY_ID | --from-page]`: the
owner's words as the answer to the question `N` of the ask `ASK`, typed in the terminal, written
in an Inbox reply with no pick, or left on a page of Lem's, which the session read as that answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from"). The
command line checks the proof of his word before this take (`cli/ask/took.py`).

Words that are an option's label, its spaces and its case aside, record that pick. On a version of
the mockup that waits, his words are read by the version's rule, as his answer in the Inbox is: a
label, with a final period too, is that answer, and so is the option the session read in them
(`--pick LABEL`), with his words as its note; his other words are his notes, which make "Change
it" with them, and "Change it" alone is refused (`mockup-notes`), since it names nothing to change
(`model/asks/mockup_end.py`, `model/asks/mockup_words.py`). `--pick` on any other question is
refused (`mockup-pick`). The first
answer is recorded with what it owes: the withdrawal of the question in the Inbox and the stop of
each page of the ask that runs (of a talk's page in the Inbox, once no question of its ask
waits); `--reply` names the reply his words came from, which the answer
keeps, so a later read of the thread does not give his words in that reply again, and which is
then handled, but while another question of the ask, open, answered or withdrawn, holds words
that reply carried and no take read, as the Inbox's record of the ask's message gives them: the
reply stays unhandled, and `lem ask show` lists it, until the session took each
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 4;
`docs/plans/2026-12-04-answered-reply-clears.md`, decision 4 of the task). The answer keeps the
moment the Inbox took that reply (`Answer.sent_at`), read from the ask's thread. A question answered
or withdrawn before records nothing and its answer on record is said, with where it came from,
which the session says in the thread; with `--reply`, the question keeps that reply as read, so
no later read gives his words in it again, but only when the Inbox's record of the question
holds his words from that reply: a reply named by mistake is kept by nothing. The criteria's
question is answered by `lem criteria approve` or `change --typed` with `--question`, also where a
moved ask carries it beside others (`model/asks/moved.py`), whose other questions take his words.
The question of the ask of a change of his takes a bare Yes or No while it waits: other words are
refused (`model/asks/bare_answer.py`). A question of the session that a move took to his Inbox is
refused with the key of the moved ask's question that carries it (`ask-moved`), so the session
takes his words there and the first answer, wherever he gave it, is the one that stands. So his
words typed in the session for a question of an ask the Inbox took read its thread once first,
and are refused while the Inbox holds his sent answer to it (`inbox_first.py`), but his bare
"Change it" or his skip on a version of the mockup: his typed words are read with that pick, his
notes making it "Change it" with them, and recorded with no withdrawal owed, since the Inbox
closed the question at it; "Change it" alone again is refused (`mockup-notes`), since it still
names nothing to change (`model/asks/mockup_end.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import inbox_first, inbox_read, taking
from lem.app.asks.took_out import Took, Typed
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import (
    answering,
    bare_answer,
    mockup_end,
    moved,
    moved_criteria,
    page_end,
    picked,
    typed_reply,
)
from lem.model.asks.mockup_words import labelled, pick_refused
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


def unnoted_refusal(ask: Ask, typed: Typed, slug: str) -> Refusal:
    """The refusal of his "Change it" with no note on the version `ask` shows, which names
    nothing to change."""
    return Refusal(
        "mockup-notes",
        f'the owner answered "{mockup_end.CHANGE}" on the version {ask.mockup} of {slug} '
        "with no note, which names nothing to change",
        f"ask the owner for his notes on the version, and take them: lem ask took {slug} "
        f'--typed "HIS NOTES" --question {typed.question}',
    )


def version_pick(
    ask: Ask, question: Question, typed: Typed, reply: str | None, slug: str
) -> picked.Pick:
    """His words `typed` on the version's `question`, from the Inbox reply `reply` when they came
    from one: with the option the session read in them (`--pick`), that option with his words as
    its note (`mockup_words.labelled`); else his words as they are, an option's label with a
    final period too (`mockup_end.label_of`)."""
    if typed.pick is None:
        return pick_of(question, mockup_end.label_of(question, typed.words), reply)
    found = labelled(question, typed.pick, typed.words, reply)
    if found is None:
        raise pick_refused(ask, typed.pick, typed.question, slug)
    return found


def read_of(
    ask: Ask, question: Question, typed: Typed, slug: str, reply: str | None
) -> picked.Pick:
    """His words `typed` as an answer to `question` of `ask`, from the Inbox reply `reply` when
    they came from one (`pick_of`), and on the version of the mockup `ask` shows, while
    `question` waits, read by the version's rule (`mockup_end.of_words`), as his answer in the
    Inbox is, with the option the session read in them (`version_pick`). Refused when they are
    "Change it" alone there, which names nothing to change, and for `--pick` on any other
    question."""
    if not mockup_end.is_version(ask):
        if typed.pick is not None:
            raise pick_refused(ask, typed.pick, typed.question, slug)
        return pick_of(question, typed.words, reply)
    if question.state != answering.OPEN:
        return pick_of(question, typed.words, reply)
    taken = mockup_end.of_words(
        question, version_pick(ask, question, typed, reply, slug)
    )
    if taken is None:
        raise unnoted_refusal(ask, typed, slug)
    return taken


def step_of(
    ask: Ask, typed: Typed, slug: str, thread: Thread | None = None
) -> taking.Step:
    """The step that records his words on their question of the task `slug`, with the moment
    the Inbox took the reply they came from, as the ask's thread `thread` gives it; the
    questions whose words his reply carried and no take read (`carried_of`) keep it unhandled
    while one holds them, and alone let a take keep the reply as read on a question that no
    longer waits. On a version of the mockup they are read by the version's rule
    (`read_of`)."""
    question = question_of(ask, typed.number, slug)
    replied = (typed.reply, carried_of(ask, typed, thread))
    pick = read_of(ask, question, typed, slug, typed_reply.reply_of(question, replied))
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


def refused(task: Task, ask: Ask, typed: Typed) -> None:
    """Refuse his words for a question a move took to the Inbox, or for the question the
    criteria's wait answers."""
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
) -> picked.Pick | None:
    """Refuse his words typed in the session while the Inbox holds his earlier answer to their
    question (`inbox_first.py`), but his bare "Change it" on a version of the mockup, which it
    gives; words from an Inbox reply read no thread for it."""
    if typed.reply is not None:
        return None
    question = question_of(ask, typed.number, task.slug)
    return inbox_first.checked(task, ask, question, plannotator)


def completed_of(ask: Ask, typed: Typed, slug: str, sent: picked.Pick) -> taking.Step:
    """The step that records his typed words on the version's question, with the option the
    session read in them or as they are (`version_pick`), read with his bare "Change it" or his
    skip `sent` in the Inbox (`mockup_end.typed`); refused when they are "Change it" alone
    again, which still names nothing to change."""
    question = question_of(ask, typed.number, slug)
    pick = mockup_end.typed(
        question, sent, version_pick(ask, question, typed, None, slug)
    )
    if pick is None:
        raise unnoted_refusal(ask, typed, slug)
    return partial(mockup_end.completed, pick, clock.now())


def typed_step(
    ask: Ask,
    typed: Typed,
    slug: str,
    sent: picked.Pick | None,
    plannotator: Plannotator,
) -> taking.Step:
    """The step that records his words `typed`: read with his bare "Change it" `sent` in the
    Inbox on a version of the mockup (`completed_of`), or as any typed answer."""
    if sent is None:
        return step_of(ask, typed, slug, thread_of(ask, typed, plannotator))
    return completed_of(ask, typed, slug, sent)


def took(folder: Path, slug: str, typed: Typed, plannotator: Plannotator) -> Took:
    """Take his words `typed` as the answer to the question they name."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    ask = taking.found(record, typed.ask)
    refused(record.task, ask, typed)
    sent = answered_first(record.task, ask, typed, plannotator)
    if ask.change is not None:
        bare_answer.checked(slug, ask, typed.question, typed.words, typed.reply)
    done = taking.wrote(
        state, slug, ask.id, typed_step(ask, typed, slug, sent, plannotator)
    )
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
