"""`lem ask took SLUG --inbox REPLY_ID [--question ASK/1 --pick LABEL | --no-answer]` on a version
of the mockup: the owner's answer in the Inbox, read by the version's rule
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, task 2, criterion 5, and "His answer
on a version, way by way").

Lem's code records an answer by itself only from his pick in the Inbox's own record of the
version's question (`pick_of`): "It is right" or "Cancel the task", or "Change it" when his words
came with it (in the answer's box, or in the reply that sent it). His words on the version go
beside it as its note, each once, in the order the Inbox took his replies (`words_of`): his words
in the answer's box, then his own words in each reply after the version's message that no take
handled, the feedback on the attached file among them.

His words with no pick, after his bare "Change it" or after his skip, decide nothing by
themselves: the take records nothing and gives them to the session in `unread`, with the lines
that take them as it reads them (`mockup_words.worded`), and his replies stay unhandled, so
`lem ask show` lists them. The session's read comes back with `--question` and `--pick LABEL`,
the option they plainly pick ("Change it" for his notes), recorded with all his words as its note,
or `--no-answer`, which records nothing: both keep his replies as read on the question and handle
them (`mockup_words.kept_read`). An answer the Inbox did not send is withdrawn there while the
Inbox still holds its question open (`mockup_end.withdrawn`). The session's read is refused, with
nothing written for the version, when his pick in the Inbox answers already (`mockup-picked`),
when no words of his wait (`mockup-no-words`), on a version that no longer waits
(`mockup-answered`), for a label that names no option (`mockup-pick`), and for "Change it" with
his words that name nothing to change (`mockup-notes`).

On a version that no longer waits, a late pick is read as any late answer, and his own words in a
reply listed for it after its answer (`late_listed.version_words`) are his notes on the next
version: the take records nothing, `took.notes` gives them, and the reply is handled.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_read, inbox_thread
from lem.app.asks.took_out import Note, notes_of
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import answer_owes, answering, late, mockup_end, mockup_words

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.asks import taking
    from lem.app.asks.took_inbox import Taking
    from lem.app.asks.took_out import Read
    from lem.model.asks import picked, unread
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask

# The Inbox's answers to a version's ask as the take reads them, and the step that records them.
type Stepped = tuple[inbox_read.InboxRead, taking.Step]
# What a take does with the replies of his words once its step ran.
type Ended = Callable[[answering.Applied, tuple[str, ...]], answering.Applied]


def answer_words(
    ask: Ask, message: ThreadMessage, read: inbox_read.InboxRead
) -> tuple[Note, ...]:
    """His words in the answer the Inbox holds for the version's question in its message
    `message`: under Other, in the answer's box and his note, from the reply that sent it; none
    when he sent no answer, when a take read that reply for the question, or when his words ask
    for an explainer, which `read` gives on its own."""
    question = ask.questions[0]
    found = inbox_read.sent(message, question)
    if found is None or found.answer is None or read.explain:
        return ()
    if late.read_before(question, found.sent_reply_id):
        return ()
    answer = found.answer
    said = mockup_end.noted((answer.other, answer.text, answer.note))
    return notes_of((said,), reply=found.sent_reply_id)


def words_of(
    now: Taking, ask: Ask, message: ThreadMessage, read: inbox_read.InboxRead
) -> tuple[Note, ...]:
    """His words on the version `ask` shows, each once, in the order the Inbox took his replies:
    those of his answer in the Inbox (`answer_words`), then his own words in each reply after
    its message that no take handled."""
    replied = (
        note
        for one in now.unhandled
        if ask.id in one.asks
        for note in inbox_thread.reply_notes(one)
    )
    order = {one.id: at for at, one in enumerate(now.unhandled)}
    ranked = sorted(
        (*answer_words(ask, message, read), *replied),
        key=lambda one: order.get(one.reply or "", -1),
    )
    return tuple(ranked)


def pick_of(read: inbox_read.InboxRead, words: tuple[Note, ...]) -> picked.Pick | None:
    """His pick in the Inbox's record of the version's question when it answers by itself: "It
    is right", "Cancel the task", or "Change it" with his words from the reply that sent it;
    None for no pick, and for his bare "Change it"."""
    pick = read.picks[0] if read.picks else None
    if pick is None:
        return None
    if pick.picked == (mockup_end.CHANGE,):
        own = any(one.reply == pick.reply for one in words)
        return pick if own else None
    return pick


def given_for(now: Taking, ask: Ask) -> Read | None:
    """The session's read of his words (`--pick`, `--no-answer`) when it names the version's
    `ask`, else None."""
    given = now.given
    if given is None or given.ask != ask.id:
        return None
    return given


def others(read: inbox_read.InboxRead) -> tuple[unread.Unread, ...]:
    """The faults of `read` that are not of his words, which the session says as they are."""
    return tuple(one for one in read.faults if one.typed is None)


def then(
    ended: Ended, step: taking.Step, replies: tuple[str, ...], ask: Ask
) -> answering.Applied:
    """The step `step` on the version's `ask`, then `ended` with the Inbox replies `replies` of
    his words: kept as read on its question and handled (`mockup_words.kept_read`), or handled
    though the step recorded nothing (`answer_owes.handed`)."""
    return ended(step(ask), replies)


def refused(ask: Ask, code: str, why: str, fix: str) -> Refusal:
    """The refusal of the session's read of his words on the version `ask` shows."""
    return Refusal(code, f"on the version {ask.mockup} of the ask {ask.id}: {why}", fix)


def after(now: Taking, ask: Ask, read: inbox_read.InboxRead) -> Stepped:
    """His answers to the version `ask` shows, which no longer waits: a late pick as any late
    answer, and each reply with his own words listed for it handled, his notes on the next
    version, which `took.notes` gives; the session's read is refused there."""
    if given_for(now, ask) is not None:
        raise refused(
            ask,
            "mockup-answered",
            "its question no longer waits, so no read of his words answers it",
            "his words are his notes on the next version: write them into interview-notes.md "
            "and run lem ask took again with no --pick and no --no-answer, which hands his reply",
        )
    faulted = {one.reply for one in read.faults}
    words = (
        one.id
        for one in now.unhandled
        if ask.id in one.asks and inbox_read.own_words(one.body).strip()
    )
    replies = tuple(one for one in words if one not in faulted)
    step = partial(
        then,
        answer_owes.handed,
        now.step(ask, read),
        replies,
    )
    return read, step


def told(
    now: Taking, ask: Ask, read: inbox_read.InboxRead, message: ThreadMessage
) -> Stepped:
    """The version `ask` shows, with no words of his on it: his bare "Change it", or his skip,
    told to the session as no answer that needs his notes; nothing else."""
    faults = others(read)
    pick = read.picks[0] if read.picks else None
    found = inbox_read.sent(message, ask.questions[0])
    if pick is not None:
        faults = (*faults, mockup_words.unnoted(ask, now.where.slug, pick))
    elif found is not None and found.answer is not None and found.answer.skipped:
        faults = (
            *faults,
            mockup_words.skipped(ask, now.where.slug, found.sent_reply_id),
        )
    shown = inbox_read.InboxRead(faults=faults, explain=read.explain)
    return shown, now.step(ask, shown)


def picked_by_session(
    slug: str, ask: Ask, given: Read, words: tuple[Note, ...]
) -> picked.Pick:
    """His `words` on the version `ask` shows with no pick, as the session read them (`given`):
    the option it named, with his words as its note; refused for a label of no option, and for
    "Change it" with words that name nothing to change."""
    question = ask.questions[0]
    said = mockup_end.noted(one.words for one in words) or ""
    labelled = mockup_words.labelled(question, given.pick, said, words[-1].reply)
    if labelled is None:
        raise mockup_words.pick_refused(ask, given.pick, given.question, slug)
    taken = mockup_end.read(question, labelled, ())
    if taken is None:
        raise refused(
            ask,
            "mockup-notes",
            f'his words {said!r} with "{mockup_end.CHANGE}" name nothing to change',
            f"ask him for his notes on the version, then lem ask took {slug} --inbox "
            f"REPLY_ID --question {given.question} --no-answer, which keeps his reply as read",
        )
    return taken


def worded(
    now: Taking, ask: Ask, read: inbox_read.InboxRead, words: tuple[Note, ...]
) -> Stepped:
    """His `words` on the version `ask` shows with no pick, given to the session with no answer
    recorded and his replies left unhandled, so that `lem ask show` lists them."""
    replies = [one.reply for one in words if one.reply]
    said = mockup_end.noted(one.words for one in words) or ""
    asked = mockup_words.worded(ask, now.where.slug, said, replies[-1])
    shown = inbox_read.InboxRead(
        faults=(*others(read), asked),
        explain=read.explain,
    )
    return shown, now.step(ask, shown)


def by_session(
    now: Taking,
    ask: Ask,
    read: inbox_read.InboxRead,
    message: ThreadMessage,
    given: Read,
) -> Stepped:
    """His words on the version `ask` shows with no pick, as the session read them (`given`):
    no answer, or the option it named with his words as its note, with his replies of them, and
    of his bare "Change it" beside the option, kept as read; an answer the Inbox did not send is
    withdrawn there."""
    words = words_of(now, ask, message, read)
    replies = tuple(dict.fromkeys(one.reply for one in words if one.reply))
    if given.pick is None:
        shown = inbox_read.InboxRead(faults=others(read), explain=read.explain)
        return shown, partial(
            then, mockup_words.kept_read, now.step(ask, shown), replies
        )
    shown = inbox_read.InboxRead(
        picks=(picked_by_session(now.where.slug, ask, given, words),),
        faults=others(read),
        explain=read.explain,
    )
    bare = tuple(one.reply for one in read.picks if one.reply)
    step = partial(
        then,
        mockup_words.kept_read,
        now.step(ask, shown),
        tuple(dict.fromkeys((*replies, *bare))),
    )
    if inbox_read.sent(message, ask.questions[0]) is None:
        step = partial(mockup_end.withdrawn, step, clock.now())
    return shown, step


def by_pick(
    now: Taking,
    ask: Ask,
    read: inbox_read.InboxRead,
    pick: picked.Pick,
    words: tuple[Note, ...],
) -> Stepped:
    """His `pick` in the Inbox on the version `ask` shows, which answers by itself, with his
    `words` on it as its note; the session's read is refused beside it."""
    slug = now.where.slug
    if given_for(now, ask) is not None:
        raise refused(
            ask,
            "mockup-picked",
            f"the owner picked {pick.words!r} in the Inbox, which is his answer",
            f"take it with lem ask took {slug} --inbox {pick.reply}, with no --pick and no "
            "--no-answer",
        )
    bare = replace(pick, note=None)
    notes = tuple(one.words for one in words)
    taken = mockup_end.read(ask.questions[0], bare, notes)
    shown = inbox_read.InboxRead(
        picks=() if taken is None else (taken,),
        faults=others(read),
        explain=read.explain,
    )
    return shown, now.step(ask, shown)


def step_of(now: Taking, ask: Ask, message: ThreadMessage) -> Stepped:
    """The Inbox's answer to the version `ask` shows, whose message is `message`, and the step
    that records it, by the version's rule."""
    read = inbox_read.read_ask(ask, message)
    if ask.questions[0].state != answering.OPEN:
        return after(now, ask, read)
    words = words_of(now, ask, message, read)
    pick = pick_of(read, words)
    if pick is not None:
        return by_pick(now, ask, read, pick, words)
    given = given_for(now, ask)
    if words and given is None:
        return worded(now, ask, read, words)
    if words and given is not None:
        return by_session(now, ask, read, message, given)
    if given is not None:
        slug = now.where.slug
        raise refused(
            ask,
            "mockup-no-words",
            "no words of the owner on it wait for a read",
            f"lem ask show {slug} lists his replies; take each with lem ask took {slug} "
            "--inbox REPLY_ID",
        )
    return told(now, ask, read, message)
