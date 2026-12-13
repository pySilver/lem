"""Where a question of a task goes, once, and what reads as the owner's answer: the rows C170,
C171 with X033, C172, C176, C177 and X081 of the merged list's area "11 Questions and sessions"
(`docs/plans/2026-12-10-suite-questions-and-sessions.md`, task 1).

The table test `questions` holds one row of each rule of a question's place and its send: in a
talk it waits in the task's session and nothing sends it; otherwise it goes to the task's Inbox
thread once, by its key; his answer typed in the session withdraws that one question in the
Inbox; and his first answer stays. The
fake counts each call of its `send` (`FakePlannotator.sends`), since a second send of the same
key gives back the first message and `messages` alone cannot tell the two apart."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import (
    page_made,
    put,
    recorded,
    send,
    took_inbox,
    took_page,
    took_typed,
)
from lem.app.asks.page_where import Where
from lem.app.asks.took_out import PageEnd, Typed
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_pages import Annotated, AnnotateEnd, Approved, Dismissed
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.asks import world
from unit.criteria.world import FULL
from unit.plannotator.stand_in import StandIn, status_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.asks.answering import Taken
    from lem.records.asks import Ask

FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"
LINE = "Keep the empty cell for a missing note?"
CRITERIA = f"Approve the criteria of {world.SLUG}?"
# The owner's note on the criteria that names a criterion: his No, by the session's read.
SCOPE = "criterion 2 must also cover empty rows"
# The receipt `inbox call send_message` prints, so that a call made in spite of a stopped Inbox
# reads as a send, not as a fault of its output.
RECEIPT = (
    '{"message_id":"msg_1","thread_id":"msg_1","new_thread":true,'
    '"url":"http://localhost:4600/t/msg_1","questions":[],"replayed":false}'
)


def asked(checkout: Path, fake: FakePlannotator, text: str) -> Ask:
    """`lem ask put` of the session with `text`: the ask as the record holds it after."""
    world.put_ask(checkout, fake, world.ask_file(checkout.parent / "session", text))
    return world.ask_of(checkout)


def withdrawals(fake: FakePlannotator) -> list[Message]:
    """Each message of the Inbox that withdraws questions."""
    return [message for _, message in fake.messages if message.supersedes]


def in_a_talk(tmp_path: Path, fake: FakePlannotator) -> None:
    """C170: in a talk (the interview) the question waits in the task's session: nothing is
    sent, it is on record in the session's place, and the session's `lem ask show` gives it as
    waiting."""
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    said = world.put_ask(
        checkout, fake, world.ask_file(tmp_path / "session", world.LINE_ASK)
    )
    ask = world.ask_of(checkout)
    assert (ask.place, ask.receipt, said.say) == ("session", None, LINE)
    shown = world.show_asks(checkout, fake)
    assert [(one.id, one.open) for one in shown.asks] == [(ask.id, (f"{ask.id}/1",))]
    assert shown.sent == ()
    assert fake.sends == []


def in_the_inbox(tmp_path: Path, fake: FakePlannotator) -> None:
    """C170: past a talk (a wait on one more fact) the question goes to the task's Inbox
    thread alone, in one message."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    asked(checkout, fake, world.LINE_ASK)
    ask = world.ask_of(checkout)
    assert ask.place == "inbox"
    assert ask.receipt is not None
    assert [message.thread for message in fake.sends] == [world.SLUG]
    assert len(fake.messages) == 1


def sent_once(tmp_path: Path, fake: FakePlannotator) -> None:
    """C171: an Inbox question is sent once, with its key `lem-SLUG-ID`; two later looks of
    the session send nothing again."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    ask = asked(checkout, fake, world.LINE_ASK)
    world.show_asks(checkout, fake)
    world.show_asks(checkout, fake)
    assert [message.idempotency_key for message in fake.sends] == [
        f"lem-{world.SLUG}-{ask.id}"
    ]


def never_sent(tmp_path: Path, fake: FakePlannotator) -> None:
    """C171: a question of a talk is sent by no path: a send of it is refused before any call
    of the Inbox."""
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    ask = asked(checkout, fake, world.LINE_ASK)
    where = (checkout / places.STATE, world.SLUG)
    with pytest.raises(Refusal) as refused:
        send.sent(fake, where, ask, made.SERVER, clock.now())
    assert refused.value.code == "ask-in-session"
    assert fake.sends == []


def typed_withdraws(tmp_path: Path, fake: FakePlannotator) -> None:
    """X033: his answer to question 1 typed in the session withdraws question 1 alone in the
    Inbox, by `MESSAGE/KEY`; question 2 stays open there."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    ask = asked(checkout, fake, world.TWO_ASK)
    typed = Typed(question=f"{ask.id}/1", words="A")
    took_typed.took(checkout, world.SLUG, typed, fake)
    assert [message.supersedes for message in withdrawals(fake)] == [("msg_1/q-1",)]
    assert fake.states == {"msg_1/q-1": "superseded", "msg_1/q-2": "open"}


def first_answer_stays(tmp_path: Path, fake: FakePlannotator) -> None:
    """C172: his answer typed in the session stays with its source when a later reply of his
    in the Inbox says another option: the reply records nothing."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    ask = asked(checkout, fake, world.TWO_ASK)
    typed = Typed(question=f"{ask.id}/1", words="A")
    took_typed.took(checkout, world.SLUG, typed, fake)
    reply = fake.owner_reply("msg_1", "B")
    late = Typed(question=f"{ask.id}/1", words="B", reply=reply)
    took = took_typed.took(checkout, world.SLUG, late, fake)
    assert took.recorded == ()
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.words, answer.source) == ("A", "typed")


ROWS: tuple[tuple[str, Callable[[Path, FakePlannotator], None]], ...] = (
    ("C170-session", in_a_talk),
    ("C170-inbox", in_the_inbox),
    ("C171-sent-once", sent_once),
    ("C171-session-never-sent", never_sent),
    ("X033-typed-withdraws", typed_withdraws),
    ("C172-first-answer-stays", first_answer_stays),
)


@pytest.mark.parametrize(
    "row", [row for _, row in ROWS], ids=[name for name, _ in ROWS]
)
def test_questions(
    row: Callable[[Path, FakePlannotator], None], tmp_path: Path
) -> None:
    row(tmp_path, FakePlannotator(session=world.SESSION))


def test_a_stopped_inbox_is_refused_before_any_call_that_could_start_it(
    tmp_path: Path,
) -> None:
    """C176: the adapter reads the status alone, which starts nothing, and calls no `inbox
    call`, which would start an Inbox the owner stopped."""
    stand_in = StandIn(tmp_path / "stand-in")
    stand_in.play(
        {
            "inbox status": {"out": status_of("stopped"), "code": 1},
            "inbox call": {"out": RECEIPT},
        }
    )
    with pytest.raises(Refusal) as refused:
        stand_in.adapter().send(Message(thread=world.SLUG, body="Which one?"))
    assert refused.value.code == "plannotator-no-inbox"
    assert [call["args"] for call in stand_in.calls()] == [
        ["inbox", "status", "--json"]
    ]


def test_a_put_to_a_stopped_inbox_writes_nothing(tmp_path: Path) -> None:
    """C176: `lem ask put` of an Inbox question while the Inbox is stopped is refused before
    the ask is written or sent."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    stopped = FakePlannotator(inbox_runs=False)
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal) as refused:
        put.put(
            checkout,
            world.SLUG,
            recorded.Asked(path=path, claude=world.SESSION),
            stopped,
        )
    assert refused.value.code == "plannotator-no-inbox"
    assert world.read(checkout).task.asks == ()
    assert not (world.folder_of(checkout) / "ask").exists()
    assert stopped.sends == []


def criteria_page(answer: str, note: str | None = None) -> str:
    """The criteria's page as the owner answered it: his pick, and his note on it."""
    lines = [f"Answer: {answer}", *((f"Note: {note}",) if note else ())]
    return world.feedback(world.answer(1, CRITERIA, *lines))


# A page Lem cannot read: a Yes under a heading whose prompt is no question of the page.
UNREAD = world.feedback(world.answer(1, "Approve the plan?", "Answer: Yes"))


def approvals(checkout: Path) -> tuple[int, ...]:
    """The numbers of the criteria's approvals on record."""
    return tuple(one.number for one in world.read(checkout).task.criteria.approvals)


@pytest.mark.parametrize(
    ("end", "reading"),
    [
        pytest.param(
            Approved(feedback=criteria_page("Yes", SCOPE)), "note", id="a-note"
        ),
        pytest.param(Dismissed(), None, id="a-dismissed-page"),
        pytest.param(
            Approved(feedback=UNREAD),
            "note",
            id="a-page-lem-cannot-read",
        ),
    ],
)
def test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes(
    tmp_path: Path, end: AnnotateEnd, reading: str | None
) -> None:
    """C177: on the criteria's page of a talk, his Yes and his Approve with a note, his close
    with no answer, and a page Lem cannot read approve nothing, and the criteria still wait."""
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL)
    fake = FakePlannotator(session=world.SESSION)
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    ask = world.ask_of(checkout)
    world.opened(checkout, ask)
    took = took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake
    )
    assert (took.criteria.reading if took.criteria else None) == reading
    assert approvals(checkout) == ()
    assert [one.state for one in world.ask_of(checkout).questions] == ["open"]


@pytest.mark.parametrize(
    ("note", "reading", "approved"),
    [
        pytest.param(SCOPE, "note", (), id="a-note-then-a-yes"),
        pytest.param(None, "yes", (1,), id="a-yes-alone"),
    ],
)
def test_a_note_in_one_reply_is_not_dropped_by_a_yes_sent_in_a_later_one(
    tmp_path: Path, note: str | None, reading: str, approved: tuple[int, ...]
) -> None:
    """C177, partial: in the Inbox, his note in a reply, then his Yes sent on the criteria's
    question, approves nothing and keeps the note; the same Yes alone approves."""
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL, shape=world.SOMEONE)
    fake = FakePlannotator(session=world.SESSION)
    world.past_criteria_ask(checkout, fake, world.criteria_named(checkout))
    first = fake.owner_reply("msg_1", note) if note else None
    yes = {"msg_1/q-1": ThreadAnswer(selected=("Yes",))}
    second = fake.owner_answers("msg_1", yes, "Answered 1 question.")
    took = took_inbox.took(checkout, world.SLUG, second, fake)
    assert took.criteria is not None
    assert took.criteria.reading == reading
    assert [(one.reply, one.words) for one in took.notes] == (
        [(first, note)] if note else []
    )
    assert approvals(checkout) == approved


# One question of the export's form, which the page at the Mac answers first.
ONE_FORM = "Which export form?"
ONE_FORM_ASK = f"""# The export form

:::question
{ONE_FORM}

The export writes the notes of one day to disk.

1. The owner exports the 3 notes of 5 December.
2. He opens the export to read the second note.

- [ ] A — one file for every note; pro: each note opens alone; cost: 3 files to send
- [ ] B — one file for each day; pro: one file to send; cost: he scrolls to the note

Recommended: A
Why: he reads one note at a time.
:::
"""
# The owner's own words in his late Inbox answer, beside his pick B.
DROP = "and drop the empty rows too"


def said(taken: Taken) -> tuple[str, str | None, str | None]:
    """A question as a take says it: its key, the words of its answer on record and their
    source."""
    answer = taken.answer
    if answer is None:
        return (taken.question, None, None)
    return (taken.question, answer.words, answer.source)


def test_his_words_in_a_late_inbox_answer_reach_the_session_once(
    tmp_path: Path,
) -> None:
    """Criterion 1 of `docs/plans/2026-12-13-a-late-inbox-answer-delivers-its-note-once.md`:
    after his pick A on the page, while the Inbox is stopped and the withdrawal of the question
    stays due, his Inbox reply that picks B and says DROP gives A from the page in `before`,
    records nothing, and gives DROP once as the take's note. A second take of that reply, and
    the take of his plain "thanks" after it, give no note."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    ask = asked(checkout, fake, ONE_FORM_ASK)
    assert ask.receipt is not None
    world.opened(checkout, ask)
    fake.inbox_runs = False
    feedback = world.feedback(world.answer(1, ONE_FORM, "Answer: A"))
    page = PageEnd(ask=ask.id, page=1, end=Approved(feedback=feedback))
    with pytest.raises(Refusal) as refused:
        took_page.took(checkout, world.SLUG, page, fake)
    assert refused.value.code == "ask-effect-due"
    fake.inbox_runs = True
    thread = ask.receipt.thread_id
    picked = {f"{ask.receipt.message_id}/q-1": ThreadAnswer(selected=("B",))}
    late = fake.owner_answers(thread, picked, DROP)
    took = took_inbox.took(checkout, world.SLUG, late, fake)
    assert [said(one) for one in took.before] == [(f"{ask.id}/1", "A", "page")]
    assert took.recorded == ()
    assert [(one.reply, one.words) for one in took.notes] == [(late, DROP)]
    again = took_inbox.took(checkout, world.SLUG, late, fake)
    assert again.notes == ()
    assert late not in [one.id for one in world.show_asks(checkout, fake).replies]
    thanks = fake.owner_reply(thread, "thanks")
    assert took_inbox.took(checkout, world.SLUG, thanks, fake).notes == ()


@pytest.mark.parametrize(
    ("prompt", "answered"),
    [
        pytest.param(CELL, "No", id="its-own-prompt"),
        pytest.param(FORM, None, id="another-questions-prompt"),
    ],
)
def test_a_page_opened_again_maps_q1_to_its_one_open_question(
    tmp_path: Path, prompt: str, answered: str | None
) -> None:
    """X081: after his answer to question 1, the page opened again shows question 2 alone, and
    its "Q1" is question 2; a "Q1" with a prompt that is not question 2's is unread."""
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    ask = asked(checkout, fake, world.TWO_ASK)
    folder = world.folder_of(checkout)
    where = Where(state=checkout / places.STATE, slug=world.SLUG, folder=folder)
    page_made.started(where, ask, fake, (False, False))
    typed = Typed(question=f"{ask.id}/1", words="A")
    took_typed.took(checkout, world.SLUG, typed, fake)
    again = page_made.started(where, world.ask_of(checkout), fake, (False, False))
    feedback = world.feedback(world.answer(1, prompt, "Answer: No"))
    asked_end = PageEnd(
        ask=ask.id, page=again.page.number, end=Annotated(feedback=feedback)
    )
    if answered is None:
        with pytest.raises(Refusal) as refused:
            took_page.took(checkout, world.SLUG, asked_end, fake)
        assert refused.value.code == "ask-unread"
    else:
        took_page.took(checkout, world.SLUG, asked_end, fake)
    second = world.ask_of(checkout).questions[1]
    assert (second.answer.words if second.answer else None) == answered
