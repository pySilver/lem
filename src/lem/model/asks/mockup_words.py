"""The owner's words on a version of the mockup that decide nothing by themselves, and the
session's read of them (`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, "His answer
on a version, way by way"; criterion 5).

Lem's code cannot tell that "looks good" means "It is right", or that "Cancel the task, we don't
need it" means "Cancel the task". So his words with no pick in the Inbox, after his bare "Change
it" or after his skip, are given to the session (`worded`), which reads them and takes them with
the option they plainly pick, "Change it" for his notes (`labelled`), or with no answer for a
question back or a "change it" that names nothing to change (`kept_read`); a label of no option is
refused (`pick_refused`). His bare "Change it"
and his skip with no words are no answer, which the session is told (`unnoted`, `skipped`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import answering, mockup_end, picked, unread

if TYPE_CHECKING:
    from lem.records.asks import Ask, Question

# What the session types for the option his words pick.
LABEL = "LABEL"


def lines_of(slug: str, key: str, reply: str) -> str:
    """The two lines that take his words on the version's question `key` of the task `slug`
    from the Inbox reply `reply`, as the session reads them."""
    take = f"lem ask took {slug} --inbox {reply} --question {key}"
    return (
        f'when they plainly pick an option, {take} --pick "{LABEL}" with its label, and '
        f'"{mockup_end.CHANGE}" when they pick none, so they are his notes; when they ask a '
        "question back, or say change it with nothing to change, answer him, or ask him for "
        f"his notes, then {take} --no-answer"
    )


def worded(ask: Ask, slug: str, words: str, reply: str) -> unread.Unread:
    """His `words` on the version `ask` shows with no pick of an option, the last of them from
    the Inbox reply `reply`, as the session reads them: no answer until it takes them."""
    question = ask.questions[0]
    key = answering.key_of(ask, question)
    found = (
        f"the owner's words on the version {ask.mockup} pick no option, and Lem reads no "
        f"answer from them by itself: {words!r}; read them: {lines_of(slug, key, reply)}"
    )
    return unread.Unread(
        number=question.number, why=unread.why_of(question, found), reply=reply
    )


def unnoted(ask: Ask, slug: str, pick: picked.Pick) -> unread.Unread:
    """His bare "Change it" `pick` on the version's `ask` of the task `slug`, as the session
    reads it: no answer, which needs his notes on the version, with the line that takes the
    notes he types in the session."""
    question = ask.questions[0]
    key = answering.key_of(ask, question)
    found = (
        f'"{mockup_end.CHANGE}" with no note names nothing to change, and needs the owner\'s '
        f"notes on the version {ask.mockup}; his notes typed in the session: lem ask took "
        f'{slug} --typed "HIS NOTES" --question {key}'
    )
    return unread.Unread(
        number=question.number, why=unread.why_of(question, found), reply=pick.reply
    )


def skipped(ask: Ask, slug: str, reply: str | None) -> unread.Unread:
    """His skip of the version's `ask` of the task `slug`, which the Inbox reply `reply` sent:
    no answer, so the version still waits for his notes or his pick, with the line that takes
    his words typed in the session."""
    question = ask.questions[0]
    key = answering.key_of(ask, question)
    found = (
        f"the owner skipped the version {ask.mockup}, which answers nothing: it waits for his "
        f'notes or his pick; his words typed in the session: lem ask took {slug} --typed "HIS '
        f'WORDS" --question {key}'
    )
    return unread.Unread(
        number=question.number, why=unread.why_of(question, found), reply=reply
    )


def labelled(
    question: Question, label: str | None, words: str, reply: str | None
) -> picked.Pick | None:
    """His `words` on the version's `question`, from the Inbox reply `reply` when they came
    from one, with the option `label` the session read in them: that option, its spaces and
    its case aside, with his words as its note, but none when his words are that label alone;
    None when `label` is None or names no option of the question."""
    if label is None:
        return None
    options = {picked.spaced(one).casefold(): one for one in question.options}
    wanted = picked.spaced(label).casefold()
    option = options.get(wanted)
    if option is None:
        return None
    alone = picked.spaced(mockup_end.label_of(question, words)).casefold()
    return picked.Pick(
        number=question.number,
        picked=(option,),
        words=option,
        note=None if alone == wanted else words.strip() or None,
        reply=reply,
    )


def pick_refused(ask: Ask, label: str | None, key: str, slug: str) -> Refusal:
    """The refusal of the session's `--pick LABEL` (`label`) on the question `key` of the task
    `slug`, when that question is of no version of the mockup or the label names no option of
    the version's question."""
    listed = ", ".join(ask.questions[0].options)
    return Refusal(
        "mockup-pick",
        f"--pick {label!r} on {key} of {slug}: only his words on a version of the mockup take "
        f"the option the session read in them, and only an option of its question ({listed})",
        f'take his words as the line of the question says: lem ask took {slug} --typed "HIS '
        f'WORDS" --question {key}',
    )


def kept_read(done: answering.Applied, replies: tuple[str, ...]) -> answering.Applied:
    """`done` with the Inbox replies `replies`, which carried his words on the version's ask,
    kept as read on its question (`Question.late`) and handled, so that no later read gives
    his words in them again, whether the take recorded his answer from them or none."""
    if not replies:
        return done
    ask = done.ask
    question = ask.questions[0]
    late = tuple(dict.fromkeys((*question.late, *replies)))
    questions = (replace(question, late=late), *ask.questions[1:])
    handled = tuple(dict.fromkeys((*ask.handled, *replies)))
    return replace(done, ask=replace(ask, questions=questions, handled=handled))
