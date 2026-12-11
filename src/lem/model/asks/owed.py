"""The effects an answer owes, written into the ask in the same write as the answer and run after
it: the withdrawal of the answered questions in the Inbox, and the stop of each page of the ask
that still runs (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it
comes from").

A withdrawal is one message in the ask's thread with each `MESSAGE/KEY` in `supersedes`, not one
call for each question. Its idempotency key names the ask and the answer, and its words are kept
with it, so a second send of it, after a failure, is the same message and changes nothing
(`plannotator inbox --help`, `idempotency_key`). A page Lem stops is marked `stopped` before its
process ends, so the wait on that page reads no decision and no fault. A talk's page in the
Inbox (`Ask.at_mac`) is stopped only once no question of its ask waits, and by that mark alone,
which its own `lem ask page` reads (`app/asks/due.py`, `run`). A withdrawal of an ask the
Inbox has not taken yet waits for its receipt (`held.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.ask_steps import Due, HeldWithdrawal

if TYPE_CHECKING:
    from lem.records.asks import Ask, State
    from lem.records.base import Moment

# The questions a withdrawal names, by their numbers in the ask.
type Numbers = tuple[int, ...]
# No question that stays as it is.
KEEP_NONE: frozenset[int] = frozenset()


def supersedes_of(ask: Ask, numbers: Numbers) -> tuple[str, ...]:
    """Each `MESSAGE/KEY` of the questions `numbers` of `ask` in its message; none for an ask
    never sent. An ask whose message the Inbox gave keys that Lem could not bind has no key
    on any question (`app/asks/send.py`, `keys_differ`): its withdrawal names the whole
    message, every open question of it (`plannotator inbox --help`, `supersedes`)."""
    if ask.receipt is None:
        return ()
    message = ask.receipt.message_id
    if not any(one.key for one in ask.questions):
        return (message,)
    asked = (one for one in ask.questions if one.number in numbers)
    return tuple(f"{message}/{one.key}" for one in asked if one.key)


def withdrawal(
    ask: Ask, numbers: Numbers, words: tuple[str, str], now: Moment
) -> Due | None:
    """The withdrawal of the questions `numbers` of `ask` in the Inbox, with the message's
    words and the part of its key that names the answer (`words`); None when the ask was
    never sent or none of them has a key in its message."""
    said, named = words
    supersedes = supersedes_of(ask, numbers)
    if not supersedes:
        return None
    listed = "-".join(map(str, sorted(numbers)))
    return Due(
        effect="withdraw",
        supersedes=supersedes,
        idempotency_key=f"{ask.idempotency_key}-{named}-{listed}",
        body=said,
        since=now,
    )


def stopped(ask: Ask, now: Moment, but: int | None = None) -> Ask:
    """`ask` with each page that still runs, but the page `but`, marked `stopped` and its stop
    due. A talk's page in the Inbox (`at_mac`) shows every question of its ask in the thread,
    so its page ends only when no question of the ask waits after this write
    (`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, task 3); an annotate page
    ends at the first answer."""
    if ask.at_mac and any(one.state == "open" for one in ask.questions):
        return ask
    ended = {page.number for page in ask.pages if page.ended is not None}
    running = {page.number for page in ask.pages} - ended - {but}
    pages = tuple(
        replace(page, ended="stopped", ended_at=now) if page.number in running else page
        for page in ask.pages
    )
    stops = [stop_of(one, now) for one in sorted(running)]
    return replace(ask, pages=pages, due=(*ask.due, *stops))


def stop_of(page: int, now: Moment) -> Due:
    """The stop of the page `page`, due since `now`."""
    return Due(effect="stop", page=page, since=now)


def owing(ask: Ask, due: Due | None) -> Ask:
    """`ask` with `due` owed, when there is one."""
    if due is None:
        return ask
    return replace(ask, due=(*ask.due, due))


def done(ask: Ask, due: Due) -> Ask:
    """`ask` with `due` run: it is no longer owed."""
    kept = list(ask.due)
    if due in kept:
        kept.remove(due)
    return replace(ask, due=tuple(kept))


def settled(
    ask: Ask,
    state: State,
    words: tuple[str, str],
    now: Moment,
    keep: frozenset[int] = KEEP_NONE,
) -> Ask:
    """`ask` with each question that waits put in `state`, with no answer of the owner, and
    what that owes: their withdrawal, of the message's words and the key's part `words`, and
    the stop of each page that runs. A question withdrawn keeps the moment `now`, which ends its
    wait in the weekly digest's count. An ask of the Inbox that the Inbox has not taken yet keeps
    the withdrawal's words instead (`held_withdrawal`): its send may be under way, and its receipt
    puts the withdrawal due with the keys it gives (`model/asks/held.py`). A line or the criteria
    of a talk (`place` `session`) are never sent, so they owe no withdrawal at all
    (`docs/plans/2026-12-05-one-question-one-place.md`, task 2). The questions `keep` stay as
    they are, and an ask with no other question that waits is as it was."""
    numbers = tuple(
        one.number
        for one in ask.questions
        if one.state == "open" and one.number not in keep
    )
    if not numbers:
        return ask
    ended = now if state == "withdrawn" else None
    questions = tuple(
        replace(one, state=state, withdrawn=ended) if one.number in numbers else one
        for one in ask.questions
    )
    held = ask.held_withdrawal
    if ask.receipt is None and ask.place == "inbox":
        held = HeldWithdrawal(body=words[0], named=words[1], since=now)
    kept = replace(ask, questions=questions, held_withdrawal=held)
    return stopped(owing(kept, withdrawal(ask, numbers, words, now)), now)
