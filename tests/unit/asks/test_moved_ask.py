"""The moved ask: the open questions of a talk carried to the task's thread in the owner's Inbox
while he is away from the Mac, one message for each task, kept on record before its send, and
settled by its receipt (task 2 of `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
criteria 1 to 6, and the five cases a to e of question 1 of its plan talk).

The Mac's idle time and the board server's pass are other tasks': a case here freezes, sends and
receives a task's moved ask with the functions the pass calls (`app/asks/moving.py`), against the
fake Inbox."""

import json
from functools import partial
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.app.asks import moving, send, took_inbox, took_typed
from lem.app.asks.took_out import Took, Typed
from lem.app.criteria import answer_yes, approve
from lem.app.decisions.writing import updated
from lem.app.tasks import shape as shaping
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import kept, made, moved_line, place_kept
from lem.model.task.read import Queue
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from lem.records.holds import OwnerHold
from lem.records.task import Shape
from lem.store import places
from unit.asks import pages, world
from unit.criteria.world import SMALL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent

FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"
# The order's question, as the session asks it in the terminal (`stages/new.md`, step 1).
ORDER = (
    "Fast track, and queued after gift-note-in-export, after another task (name it), or no "
    "order?"
)
YES = ThreadAnswer(selected=("Yes",))
PICKED_A = Annotated(
    feedback=world.feedback(world.answer(1, FORM, "Answer: A (your recommendation)"))
)
# His own words for the second question of the page, with no pick.
HIS_WORDS = "only when the note is empty"
PICKED_A_AND_WORDS = Annotated(
    feedback=world.feedback(
        world.answer(1, FORM, "Answer: A (your recommendation)"),
        world.answer(2, CELL, f"Answer: Other: {HIS_WORDS}"),
    )
)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk: its asks wait in the session."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac."""
    return FakePlannotator(session=world.SESSION)


def where(checkout: Path) -> tuple[Path, str]:
    """The task's state folder and its slug."""
    return checkout / places.STATE, world.SLUG


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str) -> Ask:
    """An ask of the talk that waits in the session: a line the session put, or a talk's page
    as Lem 0.4.27 put it (`world.session_page`)."""
    path = world.ask_file(tmp_path / "session", text, f"ask-{len(fake.pages)}.md")
    if world.is_page(path):
        return world.session_page(checkout, path)
    world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    assert ask.place == "session"
    return ask


def moved_now(checkout: Path, fake: FakePlannotator) -> Ask:
    """The task's moved ask, frozen, sent as the server and received now."""
    done = moving.sent(fake, where(checkout), clock.now())
    assert done is not None
    return now_of(checkout, done.id)


def now_of(checkout: Path, ask_id: str) -> Ask:
    """The ask `ask_id` as the task's record holds it now."""
    return next(one for one in world.read(checkout).task.asks if one.id == ask_id)


def sent_of(fake: FakePlannotator) -> list[tuple[Sent, str]]:
    """Each message of the fake Inbox that asks questions, with its body."""
    return [(sent, message.body) for sent, message in fake.messages if sent.questions]


def typed(checkout: Path, fake: FakePlannotator, question: str, words: str) -> object:
    """His words typed in the session as the answer to `question` (`ASK/N`)."""
    given = Typed(question=question, words=words)
    return took_typed.took(checkout, world.SLUG, given, fake)


# Criteria 1, 3 and 4.
def test_a_move_puts_the_open_questions_of_the_page_in_one_message_and_closes_the_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.INTERVIEW_ASK)
    world.opened(checkout, ask)
    moved = moved_now(checkout, fake)
    ((sent, body),) = sent_of(fake)
    assert len(sent.questions) == 3
    assert moved.moved_from == (f"{ask.id}/1", f"{ask.id}/2", f"{ask.id}/3")
    assert [one.key for one in moved.questions] == ["q-1", "q-2", "q-3"]
    assert (moved.place, moved.receipt is not None) == ("inbox", True)
    assert body.startswith(f"# The questions of {world.SLUG}\n")
    assert "## The export of notes in order" in body
    # The explainer of the page goes with the message.
    assert moved.attachments == ("explainer/question-1.html",)
    assert "\nExplainer: `" in body
    # One place: the questions leave the session, and the page over it is stopped.
    carried = now_of(checkout, ask.id)
    assert [one.state for one in carried.questions] == ["withdrawn"] * 3
    assert carried.pages[0].ended == "stopped"
    assert [due.effect for due in carried.due] == ["stop"]


# Criterion 2.
def test_a_question_answered_before_the_move_stays_out_of_the_message(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    typed(checkout, fake, f"{ask.id}/1", "A")
    moved = moved_now(checkout, fake)
    ((sent, body),) = sent_of(fake)
    assert moved.moved_from == (f"{ask.id}/2",)
    assert [one.prompt for one in sent.questions] == [CELL]
    assert FORM not in body


# Criterion 3.
def test_two_open_asks_of_a_task_go_as_one_message_and_a_second_pass_sends_none(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    first = asked(checkout, fake, tmp_path, world.LINE_ASK)
    second = asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    assert moved.moved_from == (
        f"{first.id}/1",
        f"{second.id}/1",
        f"{second.id}/2",
    )
    again = moving.sent(fake, where(checkout), clock.now())
    assert again is not None
    assert again.id == moved.id
    assert len(sent_of(fake)) == 1


# Criteria 4 and 6.
def test_after_the_move_the_question_waits_in_the_inbox_and_nothing_moves_back(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    assert place_kept.in_session(world.read(checkout).task) is False
    moving.withdrawn_unsent(where(checkout), clock.now(), back=True)
    after = now_of(checkout, moved.id)
    assert [one.state for one in after.questions] == ["open", "open"]
    assert kept.read_now(world.read(checkout)) == (after,)


# A send the Inbox does not take leaves each question in the session, and the next send of the
# same moved ask, with its key, moves them.
def test_a_failed_send_leaves_the_questions_in_the_session_until_the_next_send(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    fake.inbox_runs = False
    with pytest.raises(Refusal):
        moving.sent(fake, where(checkout), clock.now())
    assert [one.state for one in now_of(checkout, ask.id).questions] == ["open"] * 2
    assert place_kept.in_session(world.read(checkout).task) is True
    fake.inbox_runs = True
    moved = moved_now(checkout, fake)
    assert [one.state for one in now_of(checkout, ask.id).questions] == [
        "withdrawn"
    ] * 2
    assert len(sent_of(fake)) == 1
    assert moved.receipt is not None


# Criterion 5: an answer typed in the session while the send is under way is taken once, and
# its question leaves the Inbox at the receipt.
def test_an_answer_typed_between_the_freeze_and_the_receipt_withdraws_its_inbox_question(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    frozen = moving.frozen(where(checkout), clock.now())
    assert frozen is not None
    assert frozen.receipt is None
    typed(checkout, fake, f"{ask.id}/2", "No")
    send.sent(fake, where(checkout), frozen, made.SERVER, clock.now())
    moved = now_of(checkout, frozen.id)
    message = moved.receipt.message_id if moved.receipt else ""
    assert moved.questions[1].state == "answered"
    assert moved.questions[1].answer is not None
    assert moved.questions[1].answer.source == "typed"
    assert fake.states[f"{message}/q-2"] == "superseded"
    assert fake.states[f"{message}/q-1"] == "open"
    carried = now_of(checkout, ask.id)
    assert [one.state for one in carried.questions] == ["withdrawn", "answered"]


# Criterion 5: after the move, words typed for a question of the session go to the moved one.
def test_words_typed_for_a_moved_question_are_refused_with_the_key_that_carries_it(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    with pytest.raises(Refusal) as refused:
        typed(checkout, fake, f"{ask.id}/1", "A")
    assert refused.value.code == "ask-moved"
    assert f"--question {moved.id}/1" in refused.value.fix


# Case a: a moved ask whose receipt was lost, then withdrawn unsent, leaves no open question in
# the owner's Inbox.
def test_a_moved_ask_withdrawn_after_a_lost_receipt_withdraws_its_message(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    frozen = moving.frozen(where(checkout), clock.now())
    assert frozen is not None
    lost = fake.send(send.message_of(where(checkout), frozen))
    moving.withdrawn_unsent(where(checkout), clock.now(), back=True)
    (again,) = kept.unsent(world.read(checkout))
    assert again.id == frozen.id
    send.sent(fake, where(checkout), again, made.SERVER, clock.now())
    assert fake.states[f"{lost.message_id}/q-1"] == "superseded"
    assert fake.states[f"{lost.message_id}/q-2"] == "superseded"
    # Its questions never left the session.
    assert [one.state for one in now_of(checkout, ask.id).questions] == ["open"] * 2


def withdrawn_and_sent_again(checkout: Path, fake: FakePlannotator) -> Ask:
    """The task's moved ask, withdrawn unsent when the owner came back before its send, then
    sent again for its receipt, as the board server's next pass sends it."""
    frozen = moving.frozen(where(checkout), clock.now())
    assert frozen is not None
    moving.withdrawn_unsent(where(checkout), clock.now(), back=True)
    (again,) = kept.unsent(world.read(checkout))
    assert again.id == frozen.id
    send.sent(fake, where(checkout), again, made.SERVER, clock.now())
    return now_of(checkout, frozen.id)


# Criterion 8 (must-fix 1 of review 1): the receipt of a moved ask withdrawn unsent moves
# nothing, so the questions it carried are the session's alone.
def test_a_moved_ask_withdrawn_unsent_moves_nothing_at_the_receipt_of_its_send_again(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    withdrawn = withdrawn_and_sent_again(checkout, fake)
    assert withdrawn.receipt is not None
    assert [one.state for one in withdrawn.questions] == ["withdrawn"] * 2
    typed(checkout, fake, f"{ask.id}/1", "A")
    task = world.read(checkout).task
    # A page of the question that waits opens over the session: no move took the ask.
    assert moved_line.moved_of(task, now_of(checkout, ask.id)) is None
    # His second answer to the first question says the first, and is sent to no moved one.
    again = typed(checkout, fake, f"{ask.id}/1", "B")
    assert isinstance(again, Took)
    assert [one.question for one in again.before] == [f"{ask.id}/1"]


# Criterion 8 (must-fix 1 of review 1): once the owner is away again, the next move carries the
# same questions, which a move the Inbox read otherwise than Lem would refuse.
def test_the_move_after_a_moved_ask_withdrawn_unsent_carries_the_same_questions(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    withdrawn = withdrawn_and_sent_again(checkout, fake)
    moved = moved_now(checkout, fake)
    assert moved.id != withdrawn.id
    assert moved.moved_from == withdrawn.moved_from
    assert [one.state for one in now_of(checkout, ask.id).questions] == [
        "withdrawn"
    ] * 2


# Criterion 5 (must-fix 2 of review 1): the ask of a change of his stays in the session, where
# his Yes or No sets the criterion back by its own rule.
def test_the_ask_of_a_change_of_his_stays_in_the_session(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    change = asked(checkout, fake, tmp_path, world.LINE_ASK)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    marked = replace(change, change=1)
    updated(*where(checkout), partial(kept.kept, ask=marked))
    moved = moved_now(checkout, fake)
    assert moved.moved_from == (f"{ask.id}/1", f"{ask.id}/2")
    assert [one.state for one in now_of(checkout, change.id).questions] == ["open"]


# Criterion 5 (must-fix 3 of review 1): his own words on a page the move stopped are left for
# the session, with the line that takes them on the moved question.
def test_his_words_on_a_page_the_move_stopped_reach_the_session(
    checkout: Path, tmp_path: Path
) -> None:
    fake = pages.pages()
    tree = pages.tree()
    mac = pages.mac_of(fake, tree, tmp_path)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    fake.rounds = 1
    fake.annotate_ends["page"] = PICKED_A_AND_WORDS
    tree.then = lambda: moving.sent(fake, where(checkout), clock.now())
    paged = pages.shown(checkout, ask.id, mac)
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    assert paged.took is not None
    (line,) = paged.took.unread
    assert f'--typed "{HIS_WORDS}" --question {moved.id}/2' in line
    assert moved.questions[1].state == "open"


# Criterion 5: his typed words for a moved question read its thread first, so with the Inbox
# stopped they are refused and nothing is recorded (should 4 of review 1).
def test_words_typed_for_a_moved_question_wait_for_an_inbox_that_runs(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    fake.inbox_runs = False
    with pytest.raises(Refusal) as refused:
        typed(checkout, fake, f"{moved.id}/1", "A")
    assert refused.value.code == "plannotator-no-inbox"
    assert [one.state for one in now_of(checkout, moved.id).questions] == ["open"] * 2


# Case b: the page printed his decision before the receipt's write stopped it.
def test_a_page_decision_printed_before_the_move_is_taken_on_the_moved_question(
    checkout: Path, tmp_path: Path
) -> None:
    fake = pages.pages()
    tree = pages.tree()
    mac = pages.mac_of(fake, tree, tmp_path)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    fake.rounds = 1
    fake.annotate_ends["page"] = PICKED_A
    tree.then = lambda: moving.sent(fake, where(checkout), clock.now())
    pages.shown(checkout, ask.id, mac)
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    answer = moved.questions[0].answer
    assert answer is not None
    assert (answer.source, answer.words) == ("page", "A")
    assert moved.questions[1].state == "open"
    message = moved.receipt.message_id if moved.receipt else ""
    assert fake.states[f"{message}/q-1"] == "superseded"


class FewerKeys(FakePlannotator):
    """An Inbox that reads one question block fewer in each message than Lem wrote."""

    def posted(self, message: Message) -> Sent:
        sent = super().posted(message)
        return replace(sent, questions=sent.questions[:-1])


# Case d: a receipt with too few keys moves nothing.
def test_a_receipt_with_too_few_keys_moves_nothing_and_withdraws_the_message(
    checkout: Path, tmp_path: Path
) -> None:
    fake = FewerKeys(session=world.SESSION)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    with pytest.raises(Refusal) as refused:
        moving.sent(fake, where(checkout), clock.now())
    assert refused.value.code == "ask-keys"
    assert [one.state for one in now_of(checkout, ask.id).questions] == ["open"] * 2
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    assert [one.state for one in moved.questions] == ["withdrawn"] * 2
    message = moved.receipt.message_id if moved.receipt else ""
    withdrawals = [one for _, one in fake.messages if one.supersedes]
    assert [one.supersedes for one in withdrawals] == [(message,)]
    # The same questions would fail the same way: the next pass sends nothing.
    with pytest.raises(Refusal) as again:
        moving.sent(fake, where(checkout), clock.now())
    assert again.value.code == "ask-keys"
    assert len(sent_of(fake)) == 1


def ordered(checkout: Path, question: str | None, after: tuple[str, ...] = ()) -> None:
    """The read of the request with the owner's order in his words, `lem task read --order`,
    with the question on it, or queued after the tasks `after`."""
    shape = Shape(type="feat", why="a new export", track="full")
    queue = Queue(order="after the gift note task", after=after, question=question)
    shaping.shaped(checkout, world.SLUG, shape, queue, owner_wrote=True)


# Case c, and the order's words: the moved question asks what the terminal asked, and the read
# that answers the order answers the moved question.
def test_the_order_moves_in_its_own_words_and_its_read_answers_the_moved_question(
    fake: FakePlannotator, tmp_path: Path
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, "gift-note-in-export", hold=None, status="queued")
    world.task(checkout, world.SLUG, hold=None)
    ordered(checkout, ORDER)
    hold = world.read(checkout).task.hold
    assert isinstance(hold, OwnerHold)
    assert hold.line == f"the order waits for the owner: {ORDER}"
    moved = moved_now(checkout, fake)
    ((sent, body),) = sent_of(fake)
    assert moved.moved_from == ("order",)
    assert [one.prompt for one in sent.questions] == [ORDER]
    assert f"## The order of {world.SLUG}" in body
    assert place_kept.in_session(world.read(checkout).task) is False
    ordered(checkout, None, after=("gift-note-in-export",))
    after = now_of(checkout, moved.id)
    answer = after.questions[0].answer
    assert answer is not None
    assert answer.source == "typed"
    assert "queued after gift-note-in-export" in answer.words
    message = after.receipt.message_id if after.receipt else ""
    assert [due.supersedes for due in after.due] == [(f"{message}/q-1",)]


def criteria_and_line(fake: FakePlannotator, tmp_path: Path) -> tuple[Path, Ask]:
    """The task's criteria of the fast track wait for his yes in a talk, and a question of
    the session waits beside them: the checkout, and the criteria's ask."""
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, SMALL)
    asked(checkout, fake, tmp_path, world.LINE_ASK)
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    criteria = world.ask_of(checkout)
    assert (criteria.place, criteria.criteria is not None) == ("session", True)
    return checkout, criteria


# Case e: the moved ask carries the criteria and another question; each answer goes its way.
def test_a_moved_ask_of_the_criteria_and_a_question_takes_each_answer_by_its_own_rule(
    fake: FakePlannotator, tmp_path: Path
) -> None:
    checkout, criteria = criteria_and_line(fake, tmp_path)
    moved = moved_now(checkout, fake)
    assert moved.criteria == criteria.criteria
    assert moved.kind == "page"
    message = moved.receipt.message_id if moved.receipt else ""
    thread = moved.receipt.thread_id if moved.receipt else ""
    answers = {f"{message}/q-1": YES, f"{message}/q-2": YES}
    fake.owner_answers(thread, answers, "")
    took = took_inbox.took(checkout, world.SLUG, None, fake)
    assert took.criteria is not None
    assert took.criteria.reading == "yes"
    assert [one.question for one in took.recorded] == [f"{moved.id}/1"]
    after = now_of(checkout, moved.id)
    assert [one.state for one in after.questions] == ["answered", "answered"]


# Case e: words typed for the moved criteria's question are refused, and his yes typed in the
# session settles that question alone.
def test_his_typed_yes_to_moved_criteria_leaves_the_other_moved_question_open(
    fake: FakePlannotator, tmp_path: Path
) -> None:
    checkout, criteria = criteria_and_line(fake, tmp_path)
    moved = moved_now(checkout, fake)
    wait = criteria.criteria
    assert wait is not None
    with pytest.raises(Refusal) as refused:
        typed(checkout, fake, f"{moved.id}/2", "yes")
    assert refused.value.code == "criteria-answer"
    asked_yes = approve.Asked(by="owner", shown=wait.shown)
    answer_yes.taken(checkout, world.SLUG, asked_yes, (wait.question, "typed"), fake)
    after = now_of(checkout, moved.id)
    assert [one.state for one in after.questions] == ["open", "answered"]
    message = after.receipt.message_id if after.receipt else ""
    assert fake.states[f"{message}/q-2"] == "superseded"
    assert fake.states[f"{message}/q-1"] == "open"


# Two releases: a record of the old form reads, and keeps each of its keys.
def test_an_ask_of_the_release_before_reads_and_keeps_its_keys() -> None:
    old = msgspec.json.decode(json.dumps(world.OLD_ASK).encode(), type=Ask)
    assert old.moved_from == ()
    written = json.loads(msgspec.json.encode(old))
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written)
    assert "moved_from" not in written
