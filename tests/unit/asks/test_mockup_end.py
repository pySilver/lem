"""The end of a version's ask is read by its own rule (`model/asks/mockup_end.py`; criterion 5 of
`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`): his notes on the version with no
pick read as "Change it" with those notes, on the page and in an Inbox reply alike, and never as
"It is right"; a pick of "It is right" is that answer, with his notes beside it; and "Change it"
with no note is no answer, so the question still waits.

The ask is the version's of the Update task, `mockup-1.html`, with its one question and its three
options; the page's feedback holds only his note on the confirm, "name the version", as
Plannotator exports a review with no part of answers.

His bare "Change it" picked in the Inbox is no answer, which `lem ask took --inbox` tells the
session, and his notes typed in the session then complete that pick, though the Inbox holds his
sent answer, with no withdrawal owed of the question the Inbox closed at his pick (must-fix 1 of
the task's review 1). His words typed for a version that waits are read by the same rule: "change
it" alone is refused, and his free words are "Change it" with them (should 1 of its review 2).

His words with no pick in the Inbox decide nothing by themselves: the session reads them, and its
read (`--pick`, `--no-answer`) records the answer. The cases after the first six take each row of
the plan's table "His answer on a version, way by way", the repair after round 5 of the landing."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import late_listed, put, recorded, took_inbox, took_typed, woken
from lem.app.asks.took_out import Read, Typed
from lem.kernel.errors import Refusal
from lem.model.asks import mockup_end, page_end, page_read, picked
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "board-update-button"
NOTE = "name the version"
# The ask of the version `mockup-1.html`, open, with the page it showed.
VERSION = msgspec.json.decode(
    msgspec.json.encode(
        {
            "id": "q1-20261214T200000Z",
            "kind": "page",
            "path": "ask/q1-20261214T200000Z/question.md",
            "digest": "abc",
            "title": "The mockup of the Update button",
            "thread": SLUG,
            "idempotency_key": f"lem-{SLUG}-q1-20261214T200000Z",
            "asked": "2026-12-14T20:00:00Z",
            "questions": [
                {
                    "number": 1,
                    "block": "question",
                    "prompt": "Is the mockup right?",
                    "options": list(mockup_end.OPTIONS),
                    "key": "q-1",
                }
            ],
            "pages": [
                {
                    "number": 1,
                    "keys": ["1"],
                    "pid": 4243,
                    "address": "http://localhost:61201",
                    "path": "ask/q1-20261214T200000Z/page-1/question.md",
                    "opened": "2026-12-14T20:00:02Z",
                }
            ],
            "mockup": "mockup-1.html",
        }
    ),
    type=Ask,
)
# A review's feedback with his note on the confirm of the version, and no part of answers.
NOTED = (
    f'# Annotation Feedback\n\n## Feedback on: "Install the update?"\n> {NOTE}\n\n---\n'
)


def test_his_notes_with_no_pick_read_as_change_it_and_change_it_with_no_note_is_no_answer() -> (
    None
):
    question = VERSION.questions[0]
    seen = page_read.read_page(NOTED, page_end.keys_of(VERSION, 1), VERSION)

    on_page = mockup_end.on_page(question, seen)
    in_inbox = mockup_end.read(question, None, (NOTE,), "msg_2")

    # on the page and in the Inbox, his note alone is "Change it" with that note
    assert [(one.picked, NOTE in (one.note or "")) for one in on_page.picks] == [
        ((mockup_end.CHANGE,), True)
    ]
    assert on_page.faults == ()
    assert in_inbox is not None
    assert (in_inbox.picked, in_inbox.note, in_inbox.reply) == (
        (mockup_end.CHANGE,),
        NOTE,
        "msg_2",
    )
    # "It is right" is only his pick, and keeps his notes beside it
    right = picked.Pick(number=1, picked=(mockup_end.RIGHT,), words=mockup_end.RIGHT)
    taken = mockup_end.read(question, right, (NOTE,))
    assert taken is not None
    assert (taken.picked, taken.note) == ((mockup_end.RIGHT,), NOTE)
    # "Change it" with nothing to change answers nothing: the question still waits
    bare = picked.Pick(number=1, picked=(mockup_end.CHANGE,), words=mockup_end.CHANGE)
    assert mockup_end.read(question, bare, ()) is None


# The version's ask as the session writes it (`stages/mockup.md`, step 3).
VERSION_ASK = """# Is the mockup of the Update button right?

:::question
Is the mockup right? mockup-1.html

Click it, and note on it; your notes with no pick are "Change it".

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


def version_put(
    checkout: Path, fake: FakePlannotator, name: str = "mockup-1.html"
) -> Ask:
    """The version `name` of the task in its interview, put to the owner as
    `lem ask put SLUG --file FILE --mockup NAME` puts it: in the task's Inbox thread."""
    (world.folder_of(checkout) / name).write_text(MOCKUP, encoding="utf-8")
    path = world.ask_file(checkout.parent / "session", VERSION_ASK)
    asked = recorded.Asked(path=path, claude=world.SESSION, mockup=name)
    assert isinstance(put.put(checkout, world.SLUG, asked, fake), put.Put)
    return world.ask_of(checkout)


def notes_read(version: Ask, label: str | None = mockup_end.CHANGE) -> Read:
    """The session's read of his words with no pick on `version`: the option `label` they
    plainly pick, "Change it" for his notes, or None for no answer."""
    return Read(question=f"{version.id}/1", pick=label)


# Must-fix 1 of review 1: his bare "Change it" picked in the Inbox is no answer, which the take
# tells the session, and his notes typed in the session then complete it, with no withdrawal
# owed of the question the Inbox closed at his pick.
def test_a_bare_change_it_in_the_inbox_is_told_and_his_typed_notes_complete_it(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    reply = fake.owner_answers(version.receipt.thread_id, {sent: bare}, "")

    told = took_inbox.took(checkout, world.SLUG, reply, fake)

    assert told.recorded == ()
    assert len(told.unread) == 1
    assert f"--question {version.id}/1" in told.unread[0]
    typed = Typed(question=f"{version.id}/1", words=NOTE)
    took = took_typed.took(checkout, world.SLUG, typed, fake)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert [one.number for one in took.recorded] == [1]
    assert (answer.picked, answer.note, answer.reply) == (
        (mockup_end.CHANGE,),
        NOTE,
        reply,
    )
    assert world.ask_of(checkout).due == ()
    assert reply in world.ask_of(checkout).handled


# Should 1 of the task's review 2, a must-fix by the maintaining session's word: his words typed
# in the session for a version that waits are read by the version's rule, as his Inbox reply is:
# "change it" with no note is refused and records nothing, and his free words are "Change it" with
# that note, which withdraws the question the Inbox still holds open.
def test_his_typed_words_on_a_version_are_read_by_the_version_s_rule(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words="change it"), fake
        )
    left = world.ask_of(checkout)
    took = took_typed.took(checkout, world.SLUG, Typed(question=key, words=NOTE), fake)

    assert refused.value.code == "mockup-notes"
    assert (left.questions[0].state, left.questions[0].answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert [one.number for one in took.recorded] == [1]
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)
    assert fake.states[sent] == "superseded"


# Must-fix 1 of the landing's review 1: his note with no pick on a version in the Inbox is his first
# answer, though the Inbox holds the question open; so his words typed in the session before the
# session took that reply are refused with the reply's id, and record nothing, and the take of the
# reply with the session's read of it, his notes, then records "Change it" with his note.
def test_his_typed_words_wait_for_his_earlier_note_on_the_version_in_the_inbox(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    reply = fake.owner_reply(version.receipt.thread_id, NOTE)
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words=mockup_end.RIGHT), fake
        )
    left = world.ask_of(checkout).questions[0]
    took_inbox.took(checkout, world.SLUG, reply, fake, notes_read(version))

    assert refused.value.code == "inbox-answer-first"
    assert f"--inbox {reply}" in refused.value.fix
    assert (left.state, left.answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)


# Must-fix 2 of the landing's review 1: his typed label with a final period names that option, on a
# version that waits and after his bare "Change it" in the Inbox alike.
def test_his_typed_label_with_a_final_period_is_that_answer(tmp_path: Path) -> None:
    waits = world.workspace(tmp_path / "waits")
    world.task(waits)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(waits, fake)
    took_typed.took(
        waits,
        world.SLUG,
        Typed(question=f"{version.id}/1", words=f"{mockup_end.RIGHT}."),
        fake,
    )
    after_bare = world.workspace(tmp_path / "after-bare")
    world.task(after_bare)
    other = FakePlannotator(session=world.SESSION)
    bared = version_put(after_bare, other)
    assert bared.receipt is not None
    sent = f"{bared.receipt.message_id}/{bared.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    reply = other.owner_answers(bared.receipt.thread_id, {sent: bare}, "")
    took_inbox.took(after_bare, world.SLUG, reply, other)
    took_typed.took(
        after_bare,
        world.SLUG,
        Typed(question=f"{bared.id}/1", words=f"{mockup_end.CANCEL}."),
        other,
    )

    right = world.ask_of(waits).questions[0].answer
    cancel = world.ask_of(after_bare).questions[0].answer
    assert right is not None
    assert cancel is not None
    assert (right.picked, right.note) == ((mockup_end.RIGHT,), None)
    assert (cancel.picked, cancel.note) == ((mockup_end.CANCEL,), None)


# Must-fix 1 of the landing's review 2: after his bare "Change it" in the Inbox, his note in a later
# reply is his answer; so his words typed in the session before the session took that reply are
# refused with the reply's id, and record nothing, and the take of the reply with the session's
# read of it, his notes, then records "Change it" with his note.
def test_after_a_bare_change_it_his_typed_words_wait_for_his_later_note_in_the_inbox(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    picked_bare = fake.owner_answers(version.receipt.thread_id, {sent: bare}, "")
    took_inbox.took(checkout, world.SLUG, picked_bare, fake)
    noted = fake.owner_reply(version.receipt.thread_id, NOTE)
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words=mockup_end.RIGHT), fake
        )
    left = world.ask_of(checkout).questions[0]
    took_inbox.took(checkout, world.SLUG, noted, fake, notes_read(version))

    assert refused.value.code == "inbox-answer-first"
    assert f"--inbox {noted}" in refused.value.fix
    assert (left.state, left.answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)


# The repair after round 5 of the landing (the plan's "His answer on a version, way by way"): each
# row of a way his words reach Lem, at the unit level. Row A is rows B to D (the page over the
# session is the Inbox thread), and row H cannot occur.
RIGHT_WORDS = "looks good, go on"
AGAINST = "but make the button red"


def sent_of(version: Ask) -> str:
    """The Inbox's name `MESSAGE/KEY` of the version's question."""
    assert version.receipt is not None
    return f"{version.receipt.message_id}/{version.questions[0].key}"


def thread_of(version: Ask) -> str:
    """The id of the version's thread."""
    assert version.receipt is not None
    return version.receipt.thread_id


def started(tmp_path: Path, name: str = "shop") -> tuple[Path, FakePlannotator, Ask]:
    """A task in its interview with `mockup-1.html` put to the owner."""
    checkout = world.workspace(tmp_path / name)
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    return checkout, fake, version_put(checkout, fake)


def answered(checkout: Path, index: int = -1) -> tuple[tuple[str, ...], str | None]:
    """The labels and the note of the answer on record of the version at `index`."""
    answer = world.ask_of(checkout, index=index).questions[0].answer
    assert answer is not None
    return answer.picked, answer.note


# Row B, column 4: his pick of "It is right" with a note against it is his pick, with his note
# beside it, and owes no withdrawal: the Inbox closed the question at his send.
def test_b_his_pick_with_a_note_against_it_is_his_pick_with_his_note(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    right = ThreadAnswer(selected=(mockup_end.RIGHT,), note=AGAINST)
    reply = fake.owner_answers(thread_of(version), {sent_of(version): right}, "")

    took = took_inbox.took(checkout, world.SLUG, reply, fake)

    assert [one.number for one in took.recorded] == [1]
    assert answered(checkout) == ((mockup_end.RIGHT,), AGAINST)
    assert fake.states[sent_of(version)] == "sent"
    assert reply in world.ask_of(checkout).handled


# Row B, columns 6 and 2: after his bare "Change it", his words in a later reply that plainly mean
# "It is right" record nothing by themselves; the session's read of them records "It is right"
# with his words, and no withdrawal, since the Inbox closed the question at his pick.
def test_b_after_a_bare_change_it_his_later_words_wait_for_the_session_s_read(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    first = fake.owner_answers(thread_of(version), {sent_of(version): bare}, "")
    told = took_inbox.took(checkout, world.SLUG, first, fake)
    later = fake.owner_reply(thread_of(version), RIGHT_WORDS)

    unread = took_inbox.took(checkout, world.SLUG, later, fake)
    took = took_inbox.took(
        checkout, world.SLUG, later, fake, notes_read(version, mockup_end.RIGHT)
    )

    assert (told.recorded, unread.recorded) == ((), ())
    assert "--pick" in unread.unread[-1]
    assert [one.number for one in took.recorded] == [1]
    assert answered(checkout) == ((mockup_end.RIGHT,), RIGHT_WORDS)
    assert world.ask_of(checkout).due == ()
    assert {first, later} <= set(world.ask_of(checkout).handled)


# Row B, column 8: his skip of a version is no answer, which the take tells the session, and his
# notes typed in the session then answer it "Change it", with no withdrawal owed.
def test_b_a_skip_is_no_answer_and_his_typed_notes_then_answer_it(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    skip = ThreadAnswer(skipped=True)
    reply = fake.owner_answers(thread_of(version), {sent_of(version): skip}, "")

    told = took_inbox.took(checkout, world.SLUG, reply, fake)
    took = took_typed.took(
        checkout, world.SLUG, Typed(question=f"{version.id}/1", words=NOTE), fake
    )

    assert told.recorded == ()
    assert "skipped" in told.unread[0]
    assert [one.number for one in took.recorded] == [1]
    assert answered(checkout) == ((mockup_end.CHANGE,), NOTE)
    assert world.ask_of(checkout).due == ()


# Row C, columns 2 and 6, and the hand-over: his reply with words and no pick records nothing by
# itself, and `lem ask show` lists it; the session's read records its option with his words,
# withdraws the question the Inbox holds open, and `lem ask show` then lists his answer and its
# note for a session after a hand-over. A read of "Change it" with nothing to change is refused.
def test_c_his_words_with_no_pick_wait_for_the_session_s_read(tmp_path: Path) -> None:
    checkout, fake, version = started(tmp_path)
    reply = fake.owner_reply(thread_of(version), RIGHT_WORDS)

    unread = took_inbox.took(checkout, world.SLUG, reply, fake)
    listed = world.show_asks(checkout, fake)
    took = took_inbox.took(
        checkout, world.SLUG, reply, fake, notes_read(version, mockup_end.RIGHT)
    )
    shown = world.show_asks(checkout, fake)

    assert unread.recorded == ()
    assert f"--inbox {reply} --question {version.id}/1 --pick" in unread.unread[0]
    assert [one.id for one in listed.replies] == [reply]
    assert [one.number for one in took.recorded] == [1]
    assert answered(checkout) == ((mockup_end.RIGHT,), RIGHT_WORDS)
    assert fake.states[sent_of(version)] == "superseded"
    assert shown.replies == ()
    assert [(one.mockup, one.answer, one.note) for one in shown.asks] == [
        ("mockup-1.html", mockup_end.RIGHT, RIGHT_WORDS)
    ]


# Row C, columns 6 and 7: "change it" with nothing to change is refused as the session's read of
# "Change it"; his question back records nothing, keeps his reply as read, and his notes typed in
# the session then answer the version, no longer held back by that reply.
def test_c_a_question_back_records_nothing_and_keeps_his_reply_as_read(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    bare = fake.owner_reply(thread_of(version), "change it")
    with pytest.raises(Refusal) as refused:
        took_inbox.took(checkout, world.SLUG, bare, fake, notes_read(version))
    took_inbox.took(checkout, world.SLUG, bare, fake, notes_read(version, None))
    asked = fake.owner_reply(thread_of(version), "why is it blue?")

    back = took_inbox.took(checkout, world.SLUG, asked, fake, notes_read(version, None))
    left = world.ask_of(checkout)
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{version.id}/1", words=NOTE), fake
    )

    assert refused.value.code == "mockup-notes"
    assert back.recorded == ()
    assert (left.questions[0].state, {bare, asked} <= set(left.handled)) == (
        "open",
        True,
    )
    assert answered(checkout) == ((mockup_end.CHANGE,), NOTE)


# Row D: his note on the attached version itself ("Feedback on: ...") is his words with no pick:
# the session's read of them as his notes records "Change it" with the part they sit on.
def test_d_his_feedback_on_the_attached_version_is_read_by_the_session(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    body = f'### 1. Feedback on: "Install the update?"\n> {NOTE}\n'
    reply = fake.owner_reply(thread_of(version), body)

    unread = took_inbox.took(checkout, world.SLUG, reply, fake)
    took_inbox.took(checkout, world.SLUG, reply, fake, notes_read(version))
    picked_now, note = answered(checkout)

    assert unread.recorded == ()
    assert picked_now == (mockup_end.CHANGE,)
    assert note is not None
    assert 'Feedback on: "Install the update?"' in note
    assert NOTE in note
    assert fake.states[sent_of(version)] == "superseded"


# Row E, part 3 of the repair: R1 is taken as "Change it"; R2, a plain note after it, is listed for
# that version and wakes the session, and the put of mockup-2 is refused while no take read it;
# after the take of R2, which gives his words in its notes, the put passes. The put of a version
# while the one before still waits is refused too.
def test_e_his_note_after_the_answer_holds_the_next_version_until_a_take_reads_it(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    with pytest.raises(Refusal) as waits:
        version_put(checkout, fake, "mockup-2.html")
    noted = ThreadAnswer(selected=(mockup_end.CHANGE,), note=NOTE)
    first = fake.owner_answers(thread_of(version), {sent_of(version): noted}, "")
    took_inbox.took(checkout, world.SLUG, first, fake)
    second = fake.owner_reply(thread_of(version), "and make the button blue")
    record = world.read(checkout)

    woke = woken.found_in(
        fake, record.task.asks, (), late_listed.versions_of(record.task.asks)
    )
    with pytest.raises(Refusal) as unread:
        version_put(checkout, fake, "mockup-2.html")
    took = took_inbox.took(checkout, world.SLUG, second, fake)
    after = version_put(checkout, fake, "mockup-2.html")

    assert waits.value.code == "mockup-waits"
    assert answered(checkout, 0) == ((mockup_end.CHANGE,), NOTE)
    assert woke == {version.id: (second,)}
    assert unread.value.code == "mockup-reply-unread"
    assert f"--inbox {second}" in unread.value.fix
    assert took.recorded == ()
    assert [(one.reply, one.words) for one in took.notes] == [
        (second, "and make the button blue")
    ]
    assert second in world.ask_of(checkout, index=0).handled
    assert after.mockup == "mockup-2.html"


# Row F, columns 2, 3 and 4: his typed words that plainly mean "It is right" or "Cancel the task"
# are that answer once the session reads them so (`--pick`), with his words as its note.
def test_f_his_typed_words_take_the_option_the_session_read_in_them(
    tmp_path: Path,
) -> None:
    right, fake, version = started(tmp_path, "right")
    cancel, other, dropped = started(tmp_path, "cancel")
    words = f"It is right, {AGAINST}"

    took_typed.took(
        right,
        world.SLUG,
        Typed(question=f"{version.id}/1", words=words, pick=mockup_end.RIGHT),
        fake,
    )
    took_typed.took(
        cancel,
        world.SLUG,
        Typed(
            question=f"{dropped.id}/1",
            words="Cancel the task, we don't need it",
            pick=mockup_end.CANCEL,
        ),
        other,
    )

    assert answered(right) == ((mockup_end.RIGHT,), words)
    assert answered(cancel) == (
        (mockup_end.CANCEL,),
        "Cancel the task, we don't need it",
    )
    assert fake.states[sent_of(version)] == "superseded"


# Row G, column 2: after his bare "Change it" in the Inbox, his typed words that plainly mean "It is
# right" are "It is right" once the session reads them so, with his words beside it, keeping the
# reply of his pick, with no withdrawal owed.
def test_g_after_a_bare_change_it_his_typed_words_take_the_session_s_read(
    tmp_path: Path,
) -> None:
    checkout, fake, version = started(tmp_path)
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    reply = fake.owner_answers(thread_of(version), {sent_of(version): bare}, "")
    took_inbox.took(checkout, world.SLUG, reply, fake)

    took_typed.took(
        checkout,
        world.SLUG,
        Typed(question=f"{version.id}/1", words=RIGHT_WORDS, pick=mockup_end.RIGHT),
        fake,
    )

    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.picked, answer.note, answer.reply) == (
        (mockup_end.RIGHT,),
        RIGHT_WORDS,
        reply,
    )
    assert world.ask_of(checkout).due == ()


# Row I: his note on the old version's file, sent after the next version's message, counts for the
# version that waits alone: the old version records nothing more, and the new one waits for the
# session's read of it.
def test_i_his_note_on_an_old_version_counts_for_the_version_that_waits(
    tmp_path: Path,
) -> None:
    checkout, fake, first = started(tmp_path)
    noted = ThreadAnswer(selected=(mockup_end.CHANGE,), note=NOTE)
    fake.owner_answers(thread_of(first), {sent_of(first): noted}, "")
    took_inbox.took(checkout, world.SLUG, None, fake)
    second = version_put(checkout, fake, "mockup-2.html")
    body = f'### 1. Feedback on: "mockup-1.html"\n> {AGAINST}\n'
    reply = fake.owner_reply(thread_of(second), body)

    listed = world.show_asks(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, reply, fake)

    assert [one.asks for one in listed.replies] == [(second.id,)]
    assert took.recorded == ()
    assert answered(checkout, 0) == ((mockup_end.CHANGE,), NOTE)
    assert world.ask_of(checkout).questions[0].state == "open"
    assert f"--question {second.id}/1" in took.unread[0]


# Row J: his pick in the Inbox, then his typed line: the typed line waits for the Inbox's answer,
# which stands, and records nothing after it.
def test_j_his_inbox_pick_stands_before_his_typed_line(tmp_path: Path) -> None:
    checkout, fake, version = started(tmp_path)
    right = ThreadAnswer(selected=(mockup_end.RIGHT,))
    reply = fake.owner_answers(thread_of(version), {sent_of(version): right}, "")
    typed = Typed(question=f"{version.id}/1", words=NOTE)

    with pytest.raises(Refusal) as refused:
        took_typed.took(checkout, world.SLUG, typed, fake)
    took_inbox.took(checkout, world.SLUG, reply, fake)
    again = took_typed.took(checkout, world.SLUG, typed, fake)

    assert refused.value.code == "inbox-answer-first"
    assert again.recorded == ()
    assert [one.answer.words for one in again.before if one.answer] == [
        mockup_end.RIGHT
    ]
    assert answered(checkout) == ((mockup_end.RIGHT,), None)
