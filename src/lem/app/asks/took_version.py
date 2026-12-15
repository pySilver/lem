"""`lem ask took SLUG --inbox REPLY_ID` on a version of the mockup: the owner's answer on the
version's card in the Inbox, its one way in
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, task 2, criterion 5, and "His answer
on a version: one way in").

The take reads the version's question once, from the Inbox's own record of it: his pick, with his
notes in the same reply that sent it, those of the answer's box first, then his own words in that
reply, the feedback on the attached version among them (`mockup_end.answer`). It records them in
one write, with the replies it handles, so the next version, which waits for that answer
(`mockup_checks.read_first`), is made from them.

Anything else records nothing, and the take says where he answers in one line (`unread`), with no
line of `lem ask took --typed`, since his words typed in the session answer no version
(`took_typed.py`):

- his reply with his own words while the card waits (`stray_of`): no answer, for he answers on
  the card;
- his sent answer that answers nothing (`mockup_end.missing`: "Change it" with no note, his words
  with no pick, a skip), at which the Inbox closed the card: the session closes the ask and puts
  the version again, and he answers on the new card.

Each such reply is read once: the take hands it, and keeps the one that sent the answer as read on
the question (`Question.late`), so that no later read of the thread gives it again. A version that
no longer waits, and his request for an explainer, are read as any ask's (`took_inbox.py`): no
reply after the answer is a note on that version.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_read
from lem.model.asks import answer_owes, answering, mockup_end, picked, unread

if TYPE_CHECKING:
    from lem.app.asks import taking
    from lem.app.asks.took_inbox import Taking
    from lem.model.asks.answer_lines import Said
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask

# The Inbox's answer to a version's ask as the take reads it, and the step that records it.
type Stepped = tuple[inbox_read.InboxRead, taking.Step]
# Replies by their ids.
type Ids = tuple[str, ...]
# The replies a take keeps as read on the version's question, and those it only hands.
type Kept = tuple[Ids, Ids]
# His answer on a version's card as the Inbox holds it, with the reply that sent it.
type Sent = tuple[str | None, Said]
# His answer on a version's card, or the line of one that answers nothing, or neither.
type Ended = picked.Pick | tuple[unread.Unread, ...]

# Where he answers a version, as the take's line says it.
CARD = (
    f'he answers a version only on its card in the Inbox: one pick, "{mockup_end.CHANGE}", '
    f'"{mockup_end.RIGHT}" or "{mockup_end.CANCEL}", with his notes in the same reply'
)


def stray_of(now: Taking, ask: Ask, sent: str | None) -> Ids:
    """His replies after the message of the version `ask` shows that no take handled and that
    hold his own words, but the reply `sent` that sent his answer on its card."""
    return tuple(
        one.id
        for one in now.unhandled
        if ask.id in one.asks
        and one.id != sent
        and inbox_read.own_words(one.body).strip()
    )


def stray_fault(ask: Ask, replies: Ids) -> unread.Unread:
    """The line of his words in `replies` on the version `ask` shows, which answer nothing."""
    question = ask.questions[0]
    listed = ", ".join(replies)
    found = (
        f"his words on the version {ask.mockup} in {listed} are no answer, and Lem "
        f"recorded nothing: {CARD}; tell him so in one line, with the thread's link"
    )
    return unread.Unread(
        number=question.number, why=unread.why_of(question, found), reply=replies[-1]
    )


def closed_fault(ask: Ask, slug: str, missing: tuple[str, str | None]) -> unread.Unread:
    """The line of his sent answer on the card of the version `ask` shows, which answers
    nothing for the reason `missing` gives, sent in the reply it gives: the Inbox closed the
    card at it."""
    why, reply = missing
    question = ask.questions[0]
    found = (
        f"his answer on the card of the version {ask.mockup}, sent in {reply}, is no answer "
        f"({why}), and Lem recorded nothing; the Inbox closed the card at it, so close the ask "
        f'with lem ask close {slug} {ask.id} --why "no answer on the card", put the version '
        f"again with lem ask put {slug} --file FILE --mockup {ask.mockup}, and tell him in one "
        f"line that {CARD}"
    )
    return unread.Unread(
        number=question.number, why=unread.why_of(question, found), reply=reply
    )


def strays(
    now: Taking, ask: Ask, sent: str | None
) -> tuple[Ids, tuple[unread.Unread, ...]]:
    """His replies with words on the version `ask` shows that answer nothing (`stray_of`), and
    their line, none when there are none."""
    stray = stray_of(now, ask, sent)
    return stray, ((stray_fault(ask, stray),) if stray else ())


def late_kept(ask: Ask, read: Ids) -> Ask:
    """`ask` with the replies `read` kept as read on its question (`Question.late`)."""
    question = ask.questions[0]
    late = tuple(dict.fromkeys((*question.late, *read)))
    questions = (replace(question, late=late), *ask.questions[1:])
    return replace(ask, questions=questions)


def kept(done: answering.Applied, replies: Kept) -> answering.Applied:
    """`done` with the first replies of `replies` kept as read on the version's question, and
    both kinds handled, so that no later read gives them again."""
    read, handed = replies
    marked = replace(done, ask=late_kept(done.ask, read))
    return answer_owes.handed(marked, (*read, *handed))


def then(step: taking.Step, replies: Kept, ask: Ask) -> answering.Applied:
    """The step `step` on the version's `ask`, then the replies `replies` kept (`kept`)."""
    return kept(step(ask), replies)


def stepped(now: Taking, ask: Ask, sent: str | None, ended: Ended) -> Stepped:
    """What the take reads on the version `ask` shows, and the step that records it: `ended`,
    his answer on its card, or the line of his answer there, sent in the reply `sent`, that
    answers nothing, whose reply it keeps as read; or neither; with the line of his replies
    with words that answer nothing, which it hands."""
    stray, faults = strays(now, ask, sent)
    if isinstance(ended, picked.Pick):
        shown = inbox_read.InboxRead(picks=(ended,), faults=faults)
        read_now: Ids = ()
    else:
        shown = inbox_read.InboxRead(faults=(*faults, *ended))
        read_now = tuple(one.reply for one in ended if one.reply)
    return shown, partial(then, now.step(ask, shown), (read_now, stray))


def words_in(now: Taking, reply: str | None) -> str | None:
    """His own words in the reply `reply`, when a take has not handled it."""
    found = next((one for one in now.unhandled if one.id == reply), None)
    return None if found is None else inbox_read.own_words(found.body)


def unanswered(now: Taking, ask: Ask, sent: Sent, pick: picked.Pick | None) -> Stepped:
    """His answer on the card of the version `ask` shows, `sent` with its reply, read as `pick`,
    which answers nothing: its line, with nothing recorded, and its reply kept as read."""
    reply, said = sent
    why = mockup_end.missing(said, pick)
    closed = closed_fault(ask, now.where.slug, (why, reply))
    return stepped(now, ask, reply, (closed,))


def on_card(now: Taking, ask: Ask, read: inbox_read.InboxRead, sent: Sent) -> Stepped:
    """His answer on the card of the version `ask` shows, `sent` with its reply, as the Inbox
    read it (`read`): his pick with his notes in the same reply, or no answer (`unanswered`)."""
    reply, said = sent
    pick = read.picks[0] if read.picks else None
    taken = mockup_end.answer(pick, said, words_in(now, reply))
    if taken is None:
        return unanswered(now, ask, sent, pick)
    return stepped(now, ask, reply, taken)


def step_of(now: Taking, ask: Ask, message: ThreadMessage) -> Stepped:
    """The Inbox's answer to the version `ask` shows, whose message is `message`, and the step
    that records it, by the version's rule."""
    read = inbox_read.read_ask(ask, message)
    question = ask.questions[0]
    if question.state != answering.OPEN or read.explain:
        return read, now.step(ask, read)
    found = inbox_read.sent(message, question)
    if found is None or found.answer is None:
        return stepped(now, ask, None, ())
    said = inbox_read.said_of(found.answer)
    return on_card(now, ask, read, (found.sent_reply_id, said))
