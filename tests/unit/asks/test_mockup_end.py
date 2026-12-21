"""The owner answers a version of the mockup one way only (criterion 5 of
`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, "His answer on a version: one way
in"): his pick on the version's card in the Inbox, with his notes in the same reply, which one
take records once. "Change it" with no note, his words with no pick, a skip, and his words typed
in the session answer nothing: Lem records nothing and says where he answers. No reply after his
answer is a note on that version, so a restart and a retry of the next version's send find his
answer and its note on record, and nothing more. Lem's lines for a version name its card alone,
never his typed answer, while another ask's still offer it.

The task is the Update task in its interview, with `mockup-1.html` put to him in its thread, as
`lem ask put SLUG --file FILE --mockup NAME` puts it."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import WAITING, FakePlannotator
from lem.app.asks import close, page, put, recorded, took_inbox, took_typed, woken
from lem.app.asks.took_out import Typed
from lem.kernel.errors import Refusal
from lem.model.asks import mockup_end
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import pages, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.asks import Ask

NOTE = "name the version"
BLUE = "and make the button blue"
# His note on the attached version itself, as the Inbox writes it in his reply.
FEEDBACK = f'### 1. Feedback on: "Install the update?"\n> {BLUE}\n'
# The version's ask as the session writes it (`stages/mockup.md`, step 3).
VERSION_ASK = """# Is the mockup of the Update button right?

:::question
Is the mockup right? mockup-1.html

Click it; pick one answer on this card, with your notes in the same reply.

1. You click "Update to 0.4.34" on the board.
2. The confirm asks "Install the update?".

- [ ] It is right — pro: the questions start; cost: a later change of the look changes a criterion
- [ ] Change it — pro: your notes make the next version; cost: one more round before the questions
- [ ] Cancel the task — pro: nothing is built; cost: the task ends, as your drop

Recommended: It is right

Why: step 2 opens the confirm
:::
"""
# The version itself, as the session makes it.
MOCKUP = "<!DOCTYPE html><html><body><p>Mockup, not the product</p></body></html>\n"


@dataclass
class Failing(FakePlannotator):
    """The fake Inbox, which refuses the next `fails` sends."""

    fails: int = 0

    def send(self, message: Message) -> Sent:
        if self.fails:
            self.fails -= 1
            raise Refusal(
                "plannotator-unreachable", "the Inbox took no message", "lem doctor"
            )
        return super().send(message)


def put_version(
    checkout: Path, fake: FakePlannotator, name: str = "mockup-1.html"
) -> put.Put:
    """`lem ask put SLUG --file FILE --mockup NAME` of the version `name` of the task."""
    (world.folder_of(checkout) / name).write_text(MOCKUP, encoding="utf-8")
    path = world.ask_file(checkout.parent / "session", VERSION_ASK)
    asked = recorded.Asked(path=path, claude=world.SESSION, mockup=name)
    done = put.put(checkout, world.SLUG, asked, fake)
    assert isinstance(done, put.Put)
    return done


def version_put(
    checkout: Path, fake: FakePlannotator, name: str = "mockup-1.html"
) -> Ask:
    """The version `name` of the task, put to the owner in the task's Inbox thread."""
    put_version(checkout, fake, name)
    return world.ask_of(checkout)


def put_either(checkout: Path, fake: FakePlannotator, *, version: bool) -> put.Put:
    """The put of `mockup-1.html`, or of another page of two questions."""
    if version:
        return put_version(checkout, fake)
    path = world.ask_file(checkout.parent / "session", world.TWO_ASK)
    return world.put_ask(checkout, fake, path)


def started(
    tmp_path: Path, fake: FakePlannotator | None = None
) -> tuple[Path, FakePlannotator, Ask]:
    """A task in its interview with `mockup-1.html` put to the owner."""
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    inbox = fake or FakePlannotator(session=world.SESSION)
    return checkout, inbox, version_put(checkout, inbox)


def card_of(version: Ask) -> tuple[str, str]:
    """The version's thread, and the Inbox's name `MESSAGE/KEY` of its question."""
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    return version.receipt.thread_id, sent


def answers(
    fake: FakePlannotator, version: Ask, answer: ThreadAnswer, body: str = ""
) -> str:
    """His answer `answer` sent on the version's card, in a reply of the words `body`."""
    thread, sent = card_of(version)
    return fake.owner_answers(thread, {sent: answer}, body)


def answered(checkout: Path, index: int = -1) -> tuple[tuple[str, ...], str | None]:
    """The labels and the note of the answer on record of the version at `index`."""
    answer = world.ask_of(checkout, index=index).questions[0].answer
    assert answer is not None
    return answer.picked, answer.note


# The one way: his pick on the card is his answer, with his notes in the same reply, the answer's
# box first, then his note on the attached version; the Inbox closed the card at his send. A pick
# with no note is his answer with none, but "Change it". No ask then names its version to put
# again (`mockup_end.again`): not his valid answer (criterion 4), nor, in the last row, the version
# whose card a take withdrew, once the version is put again (criterion 3).
@pytest.mark.parametrize(
    ("pick", "note", "void"),
    [
        pytest.param(mockup_end.CHANGE, NOTE, None, id="change-it-with-a-note"),
        pytest.param(
            mockup_end.RIGHT,
            "but make the button red",
            None,
            id="it-is-right-with-a-note",
        ),
        pytest.param(mockup_end.RIGHT, None, None, id="it-is-right-with-no-note"),
        pytest.param(
            mockup_end.CANCEL, "the old one was fine", None, id="cancel-with-a-note"
        ),
        pytest.param(mockup_end.CANCEL, None, None, id="cancel-with-no-note"),
        pytest.param(
            mockup_end.RIGHT,
            None,
            ThreadAnswer(selected=(mockup_end.CHANGE,)),
            id="it-is-right-on-the-version-put-again",
        ),
    ],
)
def test_his_pick_on_the_card_is_his_answer_with_his_notes_in_the_same_reply(
    tmp_path: Path, pick: str, note: str | None, void: ThreadAnswer | None
) -> None:
    checkout, fake, version = started(tmp_path)
    if void is not None:
        took_inbox.took(checkout, world.SLUG, answers(fake, version, void), fake)
        # The close that the base's line asked for, so that the base puts the version again too.
        close.close(checkout, world.SLUG, (version.id, "no answer on the card"), fake)
        version = version_put(checkout, fake)
    body = FEEDBACK if note else ""
    reply = answers(fake, version, ThreadAnswer(selected=(pick,), note=note), body)

    took = took_inbox.took(checkout, world.SLUG, reply, fake)

    picked_now, said = answered(checkout)
    assert [one.number for one in took.recorded] == [1]
    assert picked_now == (pick,)
    if note:
        assert said is not None
        assert said.index(note) < said.index(BLUE)
    else:
        assert said is None
    assert card_of(version)[1] in fake.states
    assert fake.states[card_of(version)[1]] == "sent"
    assert world.ask_of(checkout).due == ()
    assert reply in world.ask_of(checkout).handled
    # Imported here, the unit the change adds, so that the base runs every check above first.
    from lem.model.asks.mockup_end import again

    asks = world.read(checkout).task.asks
    named = [again(one, asks[at + 1 :]) for at, one in enumerate(asks)]
    assert named == [None] * len(asks)


# "Change it" with no note, his words with no pick and a skip, sent on the card, answer nothing:
# the take records nothing, keeps the reply as read and withdraws the card the Inbox closed at his
# send. A session that stops after the take (criterion 1), or after it also ran the `lem ask close`
# that the base's line asked for, on the question the take withdrew already (criterion 2), is
# followed by one whose `lem ask show` waits on no closed card and names the version to put again;
# its put makes the one open card, where his pick is his answer, and a restart after it names
# nothing to put again (criterion 3). A record that the release before closed carries no mark, and
# no row recovers it.
@pytest.mark.parametrize(
    "closed",
    [
        pytest.param(False, id="stopped-after-the-take"),
        pytest.param(True, id="stopped-after-the-close"),
    ],
)
@pytest.mark.parametrize(
    ("answer", "why"),
    [
        pytest.param(
            ThreadAnswer(selected=(mockup_end.CHANGE,)), "no note", id="no-note"
        ),
        pytest.param(
            ThreadAnswer(other="Why is it blue?"), "pick no option", id="no-pick"
        ),
        pytest.param(ThreadAnswer(skipped=True), "skipped", id="skipped"),
    ],
)
def test_a_sent_answer_that_answers_nothing_records_nothing_and_the_version_is_put_again(
    tmp_path: Path, answer: ThreadAnswer, why: str, *, closed: bool
) -> None:
    checkout, fake, version = started(tmp_path)
    reply = answers(fake, version, answer)

    told = took_inbox.took(checkout, world.SLUG, reply, fake)
    left = world.ask_of(checkout)
    if closed:
        close.close(checkout, world.SLUG, (version.id, "no answer on the card"), fake)
    shown = world.show_asks(checkout, fake)

    assert told.recorded == ()
    assert len(told.unread) == 1
    assert why in told.unread[0]
    assert "--mockup mockup-1.html" in told.unread[0]
    assert mockup_end.NOTE_LINE in told.unread[0]
    assert reply in left.questions[0].late
    assert reply in left.handled
    # Criterion 1: the new session waits on no card the Inbox closed.
    assert [one.open for one in shown.asks] == [()]
    # Criteria 1 and 2: it is told to put the version again, in its line and by name.
    [line] = [one.say for one in shown.asks]
    assert line is not None
    assert "--mockup mockup-1.html" in line
    assert mockup_end.NOTE_LINE in line
    assert [one.again for one in shown.asks] == ["mockup-1.html"]

    again = version_put(checkout, fake)
    restarted = world.show_asks(checkout, fake)
    waiting = [name for name, state in fake.states.items() if state in WAITING]
    right = answers(fake, again, ThreadAnswer(selected=(mockup_end.RIGHT,)))
    took_inbox.took(checkout, world.SLUG, right, fake)

    assert again.mockup == "mockup-1.html"
    assert waiting == [card_of(again)[1]]
    # Criterion 3: a restart after the put again names nothing to put and waits on the new card.
    assert [one.again for one in restarted.asks] == [None, None]
    assert [one.open for one in restarted.asks] == [(), (f"{again.id}/1",)]
    assert answered(checkout) == ((mockup_end.RIGHT,), None)


# His replies with words and no pick answer nothing, "Cancel the task" too: the take records
# nothing, says he answers on the card, and reads each once; his pick on the card then stands with
# the notes of its own reply alone (must-fix 1 of round 6: no later reply joins an answer).
def test_his_words_with_no_pick_record_nothing_and_say_where_he_answers(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    thread, _ = card_of(version)
    first = fake.owner_reply(thread, "looks good")
    second = fake.owner_reply(thread, "Cancel the task")

    told = took_inbox.took(checkout, world.SLUG, first, fake)
    listed = world.show_asks(checkout, fake)
    left = world.ask_of(checkout)
    right = answers(fake, version, ThreadAnswer(selected=(mockup_end.RIGHT,)))
    took_inbox.took(checkout, world.SLUG, right, fake)

    assert told.recorded == ()
    assert len(told.unread) == 1
    assert "only on its card" in told.unread[0]
    assert listed.replies == ()
    assert left.questions[0].state == "open"
    assert {first, second} <= set(left.handled)
    assert answered(checkout) == ((mockup_end.RIGHT,), None)


# His words typed in the session answer no version, also after his question back on the card
# (must-fix 2 of round 6): refused with the line that says where he answers, nothing recorded.
def test_his_typed_words_on_a_version_are_refused_with_the_line(tmp_path: Path) -> None:
    checkout, fake, version = started(tmp_path)
    typed = Typed(question=f"{version.id}/1", words=mockup_end.RIGHT)

    with pytest.raises(Refusal) as first:
        took_typed.took(checkout, world.SLUG, typed, fake)
    asked = answers(fake, version, ThreadAnswer(other="Why is it blue?"))
    took_inbox.took(checkout, world.SLUG, asked, fake)
    with pytest.raises(Refusal) as after:
        took_typed.took(checkout, world.SLUG, typed, fake)

    assert (first.value.code, after.value.code) == ("mockup-card", "mockup-card")
    assert "only on its card in the Inbox" in after.value.why
    assert world.ask_of(checkout).questions[0].answer is None


# No reply after "It is right" counts for the version: none is listed, none wakes the session,
# and a take of it records nothing on the version.
def test_no_reply_after_it_is_right_counts_for_the_version(tmp_path: Path) -> None:
    checkout, fake, version = started(tmp_path)
    right = answers(fake, version, ThreadAnswer(selected=(mockup_end.RIGHT,)))
    took_inbox.took(checkout, world.SLUG, right, fake)
    later = fake.owner_reply(card_of(version)[0], "Use CSV")
    record = world.read(checkout)

    woke = woken.found_in(fake, record.task.asks, ())
    listed = world.show_asks(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, later, fake)

    assert woke == {}
    assert listed.replies == ()
    assert took.recorded == ()
    assert answered(checkout) == ((mockup_end.RIGHT,), None)


# Astra's restart: a session that starts after the take of "Change it" finds the answer and its
# note in `lem ask show`, and his later reply is no note on that version; the next version, refused
# while the first waited, is put at once.
def test_a_restart_after_the_take_finds_his_answer_and_its_note(tmp_path: Path) -> None:
    checkout, fake, version = started(tmp_path)
    with pytest.raises(Refusal) as waits:
        version_put(checkout, fake, "mockup-2.html")
    noted = answers(
        fake, version, ThreadAnswer(selected=(mockup_end.CHANGE,), note=NOTE)
    )
    took_inbox.took(checkout, world.SLUG, noted, fake)
    fake.owner_reply(card_of(version)[0], BLUE)

    shown = world.show_asks(checkout, fake)
    after = version_put(checkout, fake, "mockup-2.html")

    assert waits.value.code == "mockup-waits"
    assert [(one.mockup, one.answer, one.note) for one in shown.asks] == [
        ("mockup-1.html", mockup_end.CHANGE, NOTE)
    ]
    assert shown.replies == ()
    assert after.mockup == "mockup-2.html"


# Astra's retry: the next version's send fails, he writes again after his answer, and the send of
# `lem ask show` puts the next version, with his answer and its note on the first one as they were
# and no note listed.
def test_a_retry_of_the_next_version_s_send_finds_his_answer_as_it_was(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path, Failing(session=world.SESSION))
    assert isinstance(fake, Failing)
    noted = answers(
        fake, version, ThreadAnswer(selected=(mockup_end.CHANGE,), note=NOTE)
    )
    took_inbox.took(checkout, world.SLUG, noted, fake)
    fake.fails = 1
    with pytest.raises(Refusal):
        version_put(checkout, fake, "mockup-2.html")
    fake.owner_reply(card_of(version)[0], BLUE)

    shown = world.show_asks(checkout, fake)

    assert shown.sent == (world.ask_of(checkout).id,)
    assert world.ask_of(checkout).mockup == "mockup-2.html"
    assert shown.replies == ()
    assert answered(checkout, 0) == ((mockup_end.CHANGE,), NOTE)


# The repair after round 7: Lem's lines for a version name its card and the thread's link alone,
# never his typed answer, which it refuses (`mockup-card`): the line `put` says of an ask outside a
# talk, and the line of a talk's page he closed with no answer. Another ask's lines still offer it.
@pytest.mark.parametrize("version", [True, False], ids=["a-version", "another-ask"])
def test_lem_s_lines_for_a_version_name_its_card_and_no_typed_answer(
    tmp_path: Path, *, version: bool
) -> None:
    fake = pages.pages()
    away = world.workspace(tmp_path / "away")
    world.inbox_task(away)
    talk = world.workspace(tmp_path / "talk")
    world.task(talk)
    said = put_either(away, pages.pages(), version=version)
    shown = put_either(talk, fake, version=version)
    tree = pages.tree()
    shown_over = tree.overlaid.setdefault(pages.SESSION, [])
    tree.then = shown_over.clear

    paged = pages.shown(talk, shown.ask, pages.mac_of(fake, tree, tmp_path))

    line = put.CARD if version else put.INBOX
    closed = page.VERSION_CLOSED if version else page.THREAD_CLOSED
    again = f"lem ask page {world.SLUG} {shown.ask} --again"
    assert said.say == line.format(put.questions_of(world.ask_of(away)), said.thread)
    assert paged.ended == "dismissed"
    assert paged.say == closed.format(link=shown.thread, again=again)
