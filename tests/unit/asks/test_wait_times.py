"""The times of a wait on a question of the owner's, as an ask keeps them for the weekly digest's
count (criterion 10 and task 6 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`;
decisions 10 and 13 of the task): when the ask reached his Inbox, whether that was after his own
yes, when he answered as the Inbox dates his reply, and when Lem withdrew a question.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Any

import msgspec
import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT, record
from lem.addons.inbox import waited
from lem.app.asks import close, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import after_yes, kept, owed
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.approvals import Approval
from lem.records.asks import Ask, CriteriaWait, Question, Receipt, Sender
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.store import places
from unit.asks import world
from unit.owner import alone_world

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.approvals import ApprovedBy
    from lem.records.record import Record


# Two questions past the owner's yes, with the whole picture each needs then.
PAST_YES = """# The export after the yes

Agreed: the export keeps each note in the order the owner wrote it.

1. The export of 2026-12-04 has a note with no date.
2. Lem cannot tell where it goes.

:::question
Which export form?

- [ ] A — the owner gets one file for every note
- [ ] B — the owner gets one file for each day

Recommended: A

Holds up: the export
:::

:::question
Keep an empty cell for a missing note?

- [ ] Yes — the owner sees an empty cell
- [ ] No — the owner sees no cell

Recommended: Yes

Holds up: the export
:::
"""


def approval(by: ApprovedBy = "owner") -> Approval:
    return Approval(
        number=1,
        at=MOMENT,
        by=by,
        size="full",
        why="the export changes",
        digest="d",
        criteria=(Criterion(number=1, text="The export keeps the order."),),
    )


def past_yes(checkout: Path, by: ApprovedBy | None = "owner") -> Record:
    """The task in its build, its criteria approved by `by` (none when None)."""
    approvals = () if by is None else (approval(by),)
    return world.task(
        checkout, status="building", hold=None, criteria=Criteria(approvals=approvals)
    )


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def put(checkout: Path, inbox: FakePlannotator, text: str = PAST_YES) -> Ask:
    world.put_ask(checkout, inbox, world.ask_file(checkout.parent / "session", text))
    return world.ask_of(checkout)


class LosesTheReceipt(FakePlannotator):
    """An Inbox that takes the message and whose reply is lost: the session stopped before it
    wrote the receipt."""

    def send(self, message: Message) -> Sent:
        super().send(message)
        raise Refusal("plannotator-lost", "the reply was lost", "lem ask show")


def answered(
    fake: FakePlannotator, at: datetime, name: str, answer: ThreadAnswer
) -> str:
    """His reply at `at` that sends `answer` to the question `MESSAGE/KEY` `name`: its id."""
    fake.clock = at - timedelta(minutes=1)
    return fake.owner_answers(
        name.split("/", maxsplit=1)[0], {name: answer}, "Answered 1 question."
    )


def test_each_answer_of_one_take_keeps_the_inbox_time_of_its_own_reply(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    """His two answers to one ask, in two replies 12 and 50 minutes after the ask reached his
    Inbox, read by one take: each answer keeps its own reply's time, Lem's moment stays `at`,
    and the ask's wait ends with the later reply."""
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout)
    ask = put(checkout, fake)
    assert ask.after_yes
    assert ask.receipt is not None
    reached = ask.receipt.at
    first = reached + timedelta(minutes=12)
    second = reached + timedelta(minutes=50)
    replies = [
        answered(fake, moment, name, ThreadAnswer(selected=(label,)))
        for moment, name, label in (
            (first, "msg_1/q-1", "A"),
            (second, "msg_1/q-2", "Yes"),
        )
    ]
    took_inbox.took(checkout, world.SLUG, None, fake)
    answers = [one.answer for one in world.ask_of(checkout).questions]
    assert [(one.reply, one.sent_at) for one in answers if one] == list(
        zip(replies, (first, second), strict=True)
    )
    assert all(one.at not in {first, second} for one in answers if one)
    found = waited.wait_of(world.SLUG, world.ask_of(checkout))
    assert found is not None
    assert found.length == timedelta(minutes=50)


def test_words_typed_from_a_reply_keep_its_inbox_time_and_words_typed_in_the_session_none(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout)
    ask = put(checkout, fake)
    assert ask.receipt is not None
    replied = ask.receipt.at + timedelta(hours=6)
    reply = fake.owner_reply("msg_1", "B", at=replied)
    took_typed.took(
        checkout,
        world.SLUG,
        Typed(question=f"{ask.id}/1", words="B", reply=reply),
        fake,
    )
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/2", words="No"), fake
    )
    typed, said = (one.answer for one in world.ask_of(checkout).questions)
    assert typed is not None
    assert said is not None
    assert (typed.reply, typed.sent_at) == (reply, replied)
    assert (said.reply, said.sent_at) == (None, None)
    found = waited.wait_of(world.SLUG, world.ask_of(checkout))
    assert found is not None
    assert found.length == timedelta(hours=6)
    assert found.learned == said.at


@pytest.mark.parametrize("by", [None, "lem", "read", "alone"])
def test_an_ask_of_a_task_with_no_yes_of_the_owners_own_is_no_wait_past_his_yes(
    tmp_path: Path, fake: FakePlannotator, by: ApprovedBy | None
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout, by)
    assert not put(checkout, fake).after_yes


def test_an_ask_written_before_his_yes_and_first_delivered_after_it_counts(
    tmp_path: Path,
) -> None:
    """Decision 13 of the task: the ask is on record before his yes and its send is lost; he
    approves the criteria; the next `lem ask show` delivers it, and its wait counts."""
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout, None)
    lost = LosesTheReceipt(session=world.SESSION)
    stopped = FakePlannotator(session=world.SESSION)
    stopped.inbox_runs = False
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal):
        world.put_ask(checkout, lost, path)
    assert world.ask_of(checkout).receipt is None

    def approved(before: Record) -> Record:
        criteria = Criteria(approvals=(approval(),))
        return replace(before, task=replace(before.task, criteria=criteria))

    updated(checkout / places.STATE, world.SLUG, approved)
    lost_at = lost.posts[0][1].created_at
    world.show_asks(checkout, FakeAgain.of(lost))
    ask = world.ask_of(checkout)
    assert ask.after_yes
    assert ask.receipt is not None
    assert ask.receipt.at == lost_at


class FakeAgain(FakePlannotator):
    """The same Inbox after the session stopped: it holds the message of the lost reply, and
    answers its send again with that message, the clock a day on."""

    @classmethod
    def of(cls, before: FakePlannotator) -> FakeAgain:
        again = cls(session=before.session)
        again.messages = list(before.messages)
        again.posts = list(before.posts)
        again.states = dict(before.states)
        again.prompts = dict(before.prompts)
        again.clock = before.clock + timedelta(days=1)
        return again


def test_a_send_the_inbox_returned_from_before_starts_at_its_first_messages_time(
    tmp_path: Path,
) -> None:
    """Decision 10 of the task: the Inbox took the ask at 07:01 and the session stopped before
    its receipt; the next send, a day later by the Inbox's clock and today by Lem's, gets the
    first message back, and the wait starts at 07:01, read from the thread."""
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout)
    lost = LosesTheReceipt(session=world.SESSION)
    with pytest.raises(Refusal):
        world.put_ask(
            checkout, lost, world.ask_file(tmp_path / "session", world.LINE_ASK)
        )
    first = lost.posts[0][1].created_at
    again = FakeAgain.of(lost)
    world.show_asks(checkout, again)
    ask = world.ask_of(checkout)
    assert ask.receipt is not None
    assert ask.receipt.at == first
    assert len(again.messages) == 1
    assert ask.after_yes


def test_the_criteria_ask_is_no_wait_past_his_yes() -> None:
    made = past_yes_record()
    criteria = replace(
        sent_ask(), criteria=CriteriaWait(question="criteria:1", shown="mark")
    )
    assert not after_yes.after_yes(made, criteria, replayed=False)
    assert after_yes.after_yes(made, sent_ask(), replayed=False)


def test_a_replayed_send_whose_first_message_came_before_his_yes_is_no_wait() -> None:
    made = past_yes_record()
    before = MOMENT - timedelta(hours=1)
    again = kept.kept(made, sent_ask())
    first = kept.received(
        again, sent_ask().id, ("q-1",), receipt_at(before), replayed=True
    )
    (ask,) = first.task.asks
    assert not ask.after_yes
    after = kept.received(
        again, sent_ask().id, ("q-1",), receipt_at(MOMENT), replayed=True
    )
    assert after.task.asks[0].after_yes


def past_yes_record() -> Record:
    return record(
        world.SLUG, status="building", criteria=Criteria(approvals=(approval(),))
    )


def sent_ask(*questions: Question) -> Ask:
    asked = questions or (
        Question(number=1, block="question", prompt="Keep the empty cell?"),
    )
    return Ask(
        id="q1-20261205T080000Z",
        kind="line",
        path="ask/q1-20261205T080000Z/question.md",
        digest="d",
        title="The empty cell",
        thread=world.SLUG,
        idempotency_key="lem-export-notes-in-order-q1-20261205T080000Z",
        asked=MOMENT,
        questions=asked,
    )


def receipt_at(at: datetime) -> Receipt:
    return Receipt(
        message_id="msg_1",
        thread_id="thr_1",
        url="/t",
        at=at,
        sender=Sender(by="session"),
    )


def test_lem_ask_close_keeps_the_moment_it_withdrew_each_question(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    past_yes(checkout)
    ask = put(checkout, fake)
    before = clock.now()
    close.close(checkout, world.SLUG, (ask.id, "asked again"), fake)
    after = clock.now()
    closed = world.ask_of(checkout)
    moments = [one.withdrawn for one in closed.questions]
    assert all(one is not None and before <= one <= after for one in moments)
    found = waited.wait_of(world.SLUG, closed)
    assert found is not None
    assert found.learned == moments[0]


@pytest.mark.parametrize("said", ["alone", "busy"])
def test_go_alone_and_busy_keep_the_moment_they_withdrew_each_question(
    tmp_path: Path, said: str
) -> None:
    found = alone_world.world_of(tmp_path / "shop")
    world.task(found.checkout)
    found.put()
    before = clock.now()
    found.said("alone" if said == "alone" else "busy")
    after = clock.now()
    questions = found.read().task.asks[0].questions
    assert [one.state for one in questions] == ["withdrawn"] * 3
    assert all(
        one.withdrawn is not None and before <= one.withdrawn <= after
        for one in questions
    )


def test_a_withdrawal_during_the_first_send_keeps_its_moment_and_is_no_wait() -> None:
    """Decision 4 of the task: "go alone" lands while the ask's first send is under way. The
    question keeps the moment of its withdrawal; the receipt finds nothing that waits, its
    withdrawal runs in the same command, so the ask is no wait. A send the Inbox returned from
    before stood in his Inbox from its first message, so that one is a wait."""
    made = past_yes_record()
    withdrew = MOMENT + timedelta(hours=1)
    held = owed.settled(
        sent_ask(), "withdrawn", ("No longer asked: x", "alone"), withdrew
    )
    assert held.questions[0].withdrawn == withdrew
    assert held.held_withdrawal is not None
    made = kept.kept(made, held)
    first = kept.received(
        made,
        held.id,
        ("q-1",),
        receipt_at(withdrew - timedelta(seconds=1)),
        replayed=False,
    )
    (ask,) = first.task.asks
    assert not ask.after_yes
    assert ask.questions[0].withdrawn == withdrew
    assert ask.due
    assert waited.wait_of(world.SLUG, ask) is None
    again = kept.received(made, held.id, ("q-1",), receipt_at(MOMENT), replayed=True)
    (replayed,) = again.task.asks
    assert replayed.after_yes
    found = waited.wait_of(world.SLUG, replayed)
    assert found is not None
    assert (found.length, found.learned) == (timedelta(hours=1), withdrew)


# An ask as Lem 0.4.24 wrote it: an answer from the Inbox, and a question withdrawn.
OLD_ASK: dict[str, Any] = {
    "id": "q1-20261205T080000Z",
    "kind": "line",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "d",
    "title": "The export form",
    "thread": "export-notes-in-order",
    "idempotency_key": "lem-export-notes-in-order-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Which export form?",
            "options": ["A", "B"],
            "recommended": "A",
            "key": "q-1",
            "state": "answered",
            "answer": {
                "words": "A",
                "picked": ["A"],
                "source": "inbox",
                "at": "2026-12-05T08:20:00Z",
                "reply": "msg_2",
            },
        },
        {
            "number": 2,
            "block": "question",
            "prompt": "Keep an empty cell?",
            "options": ["Yes", "No"],
            "key": "q-2",
            "state": "withdrawn",
        },
    ],
    "receipt": {
        "message_id": "msg_1",
        "thread_id": "thr_1",
        "url": "/t",
        "at": "2026-12-05T08:00:00Z",
        "sender": {"by": "session"},
    },
}


def test_an_ask_of_lem_0_4_24_reads_and_a_new_one_keeps_each_of_its_keys() -> None:
    """The two-release rule of AGENTS.md: an ask of Lem 0.4.24 has no `sent_at`, no
    `withdrawn` and no `after_yes`; it reads with none of them and no wait, and the ask the new
    code writes keeps each key that 0.4.24 reads."""
    old = msgspec.convert(OLD_ASK, Ask)
    answered, closed = old.questions
    assert answered.answer is not None
    assert answered.answer.sent_at is None
    assert closed.withdrawn is None
    assert not old.after_yes
    assert waited.wait_of(world.SLUG, old) is None
    answer = replace(answered.answer, sent_at=MOMENT)
    new = replace(
        old,
        after_yes=True,
        questions=(replace(answered, answer=answer), replace(closed, withdrawn=MOMENT)),
    )
    written = msgspec.to_builtins(new)
    assert set(OLD_ASK) <= set(written)
    for before, after in zip(OLD_ASK["questions"], written["questions"], strict=True):
        assert set(before) <= set(after)
    assert set(OLD_ASK["questions"][0]["answer"]) <= set(
        written["questions"][0]["answer"]
    )
    assert set(OLD_ASK["receipt"]) <= set(written["receipt"])
    again = msgspec.convert(written, Ask)
    assert again == new
