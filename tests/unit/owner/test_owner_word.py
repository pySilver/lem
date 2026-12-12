"""The proof of the owner's word, through the functions of its module
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1; criteria 2 to 5).
The cases of the commands (`tests/unit/landing/test_owner_word_proof.py`) run one path of each
proof; these hold the rest of each rule:

- the whole sentence of criterion 2.5: a split at a line end and at an end mark before a space,
  none inside "v1.2" and none after a title such as "Dr." (decision 28);
- which session holds a task, by its record or by `LEM_TASK` (decision 24), and the moment of
  each act: a word before it counts only as a standing word of a session of no task, and only for
  a merge (criteria 3 and 5);
- his reply, which proves only his own message in the thread of Lem's question, after Lem put the
  act to him (criterion 4);
- the question his reply answers, bound to the tip of the merge, the round of the review's stop,
  or the breaker, as the board's record of the Inbox holds it (criterion 4, decision 30).
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.owner_turns import Session
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.addons.inbox import asked_for, store
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.app.owner import word_reply, word_typed
from lem.app.owner.word import Act
from lem.kernel.errors import Refusal
from lem.model.owner.sentences import sentence_of
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_messages import Put
from lem.ports.plannotator_threads import ThreadAnswer
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.addons.inbox.records import Stored
    from lem.app.owner.word import Kind

SLUG = "gift-note-in-export"
OTHER = "invoice-dates"
TIP = "4f2a91c" + "0" * 33
NEWER = "50040a6" + "1" * 33
WORDS = "ok, merge it please"


def minutes(count: int) -> datetime:
    """The moment `count` minutes after Lem put the act to the owner."""
    return MOMENT + timedelta(minutes=count)


@pytest.mark.parametrize(
    ("message", "quote", "found"),
    [
        ("I read the diff. ok, merge it please", "ok, merge it please", WORDS),
        ("I read the diff. ok, merge it please", "OK,  merge it please.", WORDS),
        ("I read the diff. ok, merge it please", "merge it", None),
        ("I read the diff. ok, merge it please", "I read the diff. ok", None),
        ("please don't merge it yet", "merge it", None),
        ("Looks good!\nmerge it", "merge it", "merge it"),
        (
            "Keep v1.2 in the export.",
            "Keep v1.2 in the export",
            "Keep v1.2 in the export.",
        ),
        ("Keep v1.2 in the export.", "Keep v1", None),
        ("Merge it after Dr. Lee says ok.", "Merge it after Dr.", None),
        (
            "Merge it after Dr. Lee says ok.",
            "merge it after dr. lee says ok",
            "Merge it after Dr. Lee says ok.",
        ),
        ("ok, merge it please", "", None),
    ],
)
def test_criterion_2_a_quote_proves_only_one_whole_sentence_of_his_message(
    message: str, quote: str, found: str | None
) -> None:
    assert sentence_of(message, quote) == found


def act(kind: Kind = "merge", task: str = SLUG, pick: str | None = "Merge") -> Act:
    """The act Lem put to the owner at `MOMENT`."""
    return Act(
        task=task, kind=kind, since=MOMENT, what=f"the {kind} of {task}", pick=pick
    )


# How the session names its task (by its record, `LEM_TASK`, both, or neither), the act, the
# minute he typed his words at, and the refusal's code, or the word taken: `standing`, or
# `word` for his word since the act's moment.
SESSIONS = [
    pytest.param("record", act(), -20, "owner-word-typed", id="record-only-before"),
    pytest.param("lem-task", act(), -20, "owner-word-typed", id="lem-task-only-before"),
    pytest.param("both", act(), 20, "word", id="task-after"),
    pytest.param(
        "record", act(task=OTHER), 20, "owner-word-other-task", id="other-task"
    ),
    pytest.param("neither", act(), -20, "standing", id="no-task-merge-standing"),
    pytest.param(
        "neither", act("stop"), -20, "owner-word-typed", id="no-task-stop-before"
    ),
    pytest.param("neither", act("stop"), 20, "word", id="no-task-stop-after"),
]


@pytest.mark.parametrize(("names", "done", "typed_at", "then"), SESSIONS)
def test_criteria_3_and_5_his_typed_word_counts_by_the_task_the_session_holds_and_its_moment(
    tmp_path: Path, names: str, done: Act, typed_at: int, then: str
) -> None:
    state = workspace(tmp_path / "shop").state
    talk = Session(config=tmp_path / "claude", cwd=tmp_path / "shop", task=SLUG)
    talk.launched(minutes(-60))
    talk.typed(minutes(typed_at), f"I read the diff. {WORDS}")
    if names in {"record", "both"}:
        talk.recorded(state, minutes(-60))
    environ = talk.environ()
    if names not in {"lem-task", "both"}:
        del environ["LEM_TASK"]
    if then not in {"standing", "word"}:
        with pytest.raises(Refusal) as refused:
            word_typed.typed_word(done, WORDS, state=state, environ=environ)
        assert refused.value.code == then
        return
    word = word_typed.typed_word(done, WORDS, state=state, environ=environ)
    assert (word.source, word.quote, word.at, word.standing) == (
        "typed",
        WORDS,
        minutes(typed_at),
        then == "standing",
    )
    assert word.message == f"I read the diff. {WORDS}"


QUESTION = f":::question\nMerge the pull request of {SLUG}?\n\n- [ ] Merge\n- [ ] Not now\n:::\n"


def asked(fake: FakePlannotator, task: str, number: int) -> Put:
    """Lem's merge question `number` in the thread of `task`."""
    key = f"lem-{task}-merge-{number}"
    sent = fake.send(Message(thread=task, body=QUESTION, idempotency_key=key))
    return Put(thread_id=sent.thread_id, message_id=sent.message_id)


def picked(fake: FakePlannotator, put: Put, label: str, at: datetime) -> str:
    """The owner's reply at `at` that sends his pick `label` on Lem's question `put`: its
    id."""
    fake.clock = at - timedelta(minutes=1)
    answer = {f"{put.message_id}/q-1": ThreadAnswer(selected=(label,))}
    return fake.owner_answers(put.thread_id, answer, label)


def test_criterion_4_his_reply_proves_only_his_pick_on_lems_question_after_it() -> None:
    fake = FakePlannotator(clock=minutes(-30))
    early, other, later, put = (
        asked(fake, task, number)
        for number, task in enumerate((SLUG, OTHER, SLUG, SLUG))
    )
    merge = picked(fake, put, "Merge", minutes(30))
    refusals = {
        "no question": (merge, None),
        "before the act": (picked(fake, early, "Merge", minutes(-5)), early),
        "another thread": (picked(fake, other, "Merge", minutes(5)), put),
        "Lem's own message": (put.message_id, put),
        "another pick": (picked(fake, later, "Not now", minutes(6)), later),
    }
    for why, (reply, question) in refusals.items():
        with pytest.raises(Refusal) as refused:
            word_reply.replied_word(act(), reply, question, fake)
        assert refused.value.code == "owner-word-reply", why
    word = word_reply.replied_word(act(), merge, put, fake)
    assert (word.source, word.quote, word.at, word.reply, word.thread) == (
        "reply",
        "Merge",
        minutes(30),
        merge,
        put.thread_id,
    )


def entry(task: str, wait: Wait, number: int, *, sent: bool = True) -> Entry:
    """The board's entry of Lem's question for `wait`, taken by the Inbox as message
    `msg-NUMBER` of the task's thread, or not yet sent."""
    posted = (
        Sent(message_id=f"msg-{number}", thread_id=f"thread-{task}") if sent else None
    )
    return Entry(wait=wait, key=f"lem-{task}-{number}", sent=posted)


def test_criterion_4_his_reply_binds_to_the_question_lem_sent_for_that_tip_round_or_breaker(
    tmp_path: Path,
) -> None:
    def wait(
        task: str,
        kind: Stored,
        number: int,
        *,
        tip: str | None = None,
        stop_round: int | None = None,
    ) -> Wait:
        key = f"{kind}:{task}:{number}"
        return Wait(
            key=key, task=task, kind=kind, since=MOMENT, tip=tip, stop_round=stop_round
        )

    entries = (
        entry(SLUG, wait(SLUG, "merge", 1, tip=TIP), 1),
        entry(OTHER, wait(OTHER, "merge", 2, tip=NEWER), 2),
        entry(SLUG, wait(SLUG, "blocked", 3, stop_round=3), 3),
        entry(SLUG, wait(SLUG, "blocked", 4, stop_round=4), 4, sent=False),
        entry(SLUG, wait(SLUG, "breaker", 5), 5),
        entry(OTHER, wait(OTHER, "breaker", 6), 6),
        entry(OTHER, wait(OTHER, "breaker", 7), 7),
    )
    state = workspace(tmp_path / "shop").state
    store.write(state, Record(), Record(entries=entries), MOMENT)
    found = {
        "merge at its tip": asked_for.merge_put(state, SLUG, TIP),
        "merge at a newer tip": asked_for.merge_put(state, SLUG, NEWER),
        "stop of round 3": asked_for.stop_put(state, SLUG, 3),
        "stop of round 2": asked_for.stop_put(state, SLUG, 2),
        "stop not yet sent": asked_for.stop_put(state, SLUG, 4),
        "breaker": asked_for.breaker_put(state, SLUG),
        "two breakers": asked_for.breaker_put(state, OTHER),
    }
    assert {name: put and put.message_id for name, put in found.items()} == {
        "merge at its tip": "msg-1",
        "merge at a newer tip": None,
        "stop of round 3": "msg-3",
        "stop of round 2": None,
        "stop not yet sent": None,
        "breaker": "msg-5",
        "two breakers": None,
    }
