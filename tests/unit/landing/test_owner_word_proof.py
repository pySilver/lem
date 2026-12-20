"""The proofs of the owner's word on a merge in his name and on his answer to the review's stop
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2; criteria 2 to 6):
one whole sentence of a message he typed in the session (`--typed`), after the pull request was
proposed in a task's session, or any time before in a session that holds no task and that Lem's
session-start hook marked as one with no task at its first start, which is then his standing
word; or his reply in the task's Inbox thread that picks Merge on Lem's merge
question (`--reply`). The merged pull request and its one commit show his quoted sentence, or his
pick, and its time, and the task's record his whole message. Each case first imports the record of
his word that the change adds (`lem.records.owner_word`), which it reads on the task's record: on
the code before the change it fails there, and not on the flags `--typed` and `--reply` that the
change adds to commands that exist."""

import json
from typing import TYPE_CHECKING, Any

import pytest

from fakes.owner_turns import Session
from fakes.plannotator import FakePlannotator
from lem.addons.inbox import merges as inbox_merges
from lem.addons.inbox import store
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.app import wiring
from lem.app.landing import review_repair
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.landing.record import Landing
from lem.store import places, tasks
from unit.landing import test_stop_merge as stop
from unit.landing.owner_word import (
    PROPOSED,
    SLUG,
    Shop,
    hermetic,
    lem,
    minutes,
    owner_merge,
    shop,
)
from unit.landing.worlds import TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.place import Place
    from lem.records.owner_word import OwnerWord

QUESTION = f":::question\nMerge the pull request of {SLUG}?\n\n- [ ] Merge\n- [ ] Not now\n:::\n"


def in_session(
    made: Shop, monkeypatch: pytest.MonkeyPatch, task: str | None
) -> Session:
    """The Claude Code session the merge runs from: the task's own, launched by Lem and on
    record, or (`task` None) a session that holds no task."""
    talk = Session(config=made.checkout.parent / "claude", cwd=made.checkout, task=task)
    if task is not None:
        talk.launched(minutes(-30))
        talk.recorded(made.space.state, minutes(-30))
    for name, value in talk.environ().items():
        monkeypatch.setenv(name, value)
    return talk


def refused(made: Shop, said: dict[str, Any]) -> None:
    """A refusal, exit 1, with nothing merged."""
    assert (said["code"], said["ok"]) == (1, False), said
    assert made.forge.merge_calls == []
    assert made.pull().state == "open"


def proven(made: Shop) -> OwnerWord:
    """The owner's word that the merge on the task's record went on."""
    from lem.records.owner_word import OwnerWord

    merged = (made.record().landing or Landing()).merged
    assert merged is not None
    assert isinstance(merged.proof, OwnerWord), merged
    return merged.proof


def shown(made: Shop, *values: str) -> None:
    """The merge went once, and each of `values` is in the task's record, the merged pull
    request's text and the one commit's body."""
    assert made.pull().state == "merged"
    assert len(made.calls) == 1
    for value in values:
        assert value in made.raw(), value
        assert value in made.pull().body, (value, made.pull().body)
        assert value in made.calls[0].body, (value, made.calls[0].body)


def kept_local(made: Shop, sentence: str) -> None:
    """`sentence` of his message is in the task's record, and in neither the merged pull
    request's text nor the one commit's body."""
    assert sentence in made.raw(), sentence
    assert sentence not in made.pull().body, made.pull().body
    assert sentence not in made.calls[0].body, made.calls[0].body


# His standing word: the sentence of his message in a session of no task that his merge quotes.
STANDING = "Monitor the board for merges and approve in my name."


@pytest.mark.parametrize(
    ("task", "typed", "quote", "hidden", "parts"),
    [
        pytest.param(
            SLUG,
            (
                (20, "I read the diff. ok, merge it please"),
                (25, "please don't merge it yet"),
            ),
            "ok, merge it please",
            "I read the diff.",
            ("merge it", "I read the diff. ok", "ok, merge it"),
            id="in the task's session after the proposal",
        ),
        pytest.param(
            None,
            ((-75, f"You are in charge now. {STANDING}"),),
            STANDING,
            "You are in charge now.",
            (),
            id="his standing word in a session of no task",
        ),
    ],
)
def test_criterion_2_a_whole_sentence_he_typed_merges_and_shows_only_its_quote(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    task: str | None,
    typed: tuple[tuple[int, str], ...],
    quote: str,
    hidden: str,
    parts: tuple[str, ...],
) -> None:
    """His sentence `quote` of the first message he `typed` (each turn its minute after the
    proposal and its text) merges in the task's session after the proposal, or as his
    standing word in a session of no task (`task` None); a part of a sentence (`parts`) does
    not. The pull request and the one commit show the quote and its time, marked standing for
    a standing word, and not `hidden`, which the task's record keeps."""
    from lem.records import owner_word

    made = shop(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, task)
    if task is None:
        talk.marked(minutes(-80), "startup", None)
    for when, words in typed:
        talk.typed(minutes(when), words)
    minute, message = typed[0]
    for part in parts:
        refused(made, lem(capsys, made.checkout, *owner_merge("--typed", part)))
    said = lem(capsys, made.checkout, *owner_merge("--typed", quote))
    assert said["ok"] is True, said
    shown(made, f'"{quote}"', f"{minutes(minute):%H:%M}")
    kept_local(made, hidden)
    if task is None:
        added = [line for line in made.pull().body.splitlines() if quote in line]
        assert any("standing" in line.lower() for line in added), made.pull().body
    proof = proven(made)
    assert (proof.source, proof.quote, proof.message, proof.standing) == (
        "typed",
        quote,
        message,
        task is None,
    )
    assert owner_word.shown(proof.at) == owner_word.shown(minutes(minute))


@pytest.mark.parametrize(
    "new_review",
    (
        pytest.param(False, id="before-proposal"),
        pytest.param(True, id="before-new-review-of-same-tip"),
    ),
)
def test_criterion_3_words_he_typed_before_the_merge_question_do_not_count(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    new_review: bool,
) -> None:
    from lem.records import owner_word
    from unit.landing import test_owner_repair_word as repair
    from unit.landing.merges import opened

    if new_review:
        first = repair.offered(repair.FIX_A, 10)
        second = repair.offered(repair.FIX_B, 40)
        made = shop(tmp_path, monkeypatch, opened(reads=(first, second)))
        repair.moved_on(made)
        since = second.at
    else:
        made = shop(tmp_path, monkeypatch)
        since = PROPOSED
    talk = in_session(made, monkeypatch, SLUG)
    words = "merge it" if new_review else "merge it when it is green"
    talk.typed(minutes(20 if new_review else -60), words)
    talk.typed(since, "yes")
    for quote in (words, "yes"):
        said = lem(capsys, made.checkout, *owner_merge("--typed", quote))
        refused(made, said)
        assert said["refusal"]["code"] == "owner-word-typed", said
        assert owner_word.shown(since) in said["refusal"]["why"], said
    landing = made.record().landing or Landing()
    assert (landing.intent, landing.standing) == (None, None)
    talk.typed(minutes(50), words)
    assert lem(capsys, made.checkout, *owner_merge("--typed", words))["ok"]
    assert proven(made).at == minutes(50)


def inbox_of(made: Shop, monkeypatch: pytest.MonkeyPatch) -> FakePlannotator:
    """The owner's Inbox, as every command of Lem binds it, and Lem's merge question in the
    thread of each task, `SLUG` and `invoice-dates`, on the board's record of the Inbox: the
    entry of kind `merge` at the proposed tip. The owner's next message is at 10:30."""
    fake = FakePlannotator(clock=minutes(1))
    adapter = wiring.adapter

    def bound(module: str, place: Place) -> object:
        return fake if module == "lem.adapters.plannotator" else adapter(module, place)

    monkeypatch.setattr(wiring, "adapter", bound)
    entries = []
    for task in (SLUG, "invoice-dates"):
        key = f"lem-{task}-merge"
        sent = fake.send(Message(thread=task, body=QUESTION, idempotency_key=key))
        wait = Wait(
            key=f"merge:{task}", task=task, kind="merge", since=PROPOSED, tip=TIP
        )
        posted = Sent(message_id=sent.message_id, thread_id=sent.thread_id)
        entries.append(Entry(wait=wait, key=key, sent=posted))
    store.write(made.space.state, Record(), Record(entries=tuple(entries)), PROPOSED)
    fake.clock = minutes(29)
    return fake


def picked(fake: FakePlannotator, task: str, label: str) -> str:
    """The owner's reply in the thread of `task` that sends his pick `label` on Lem's merge
    question: its id."""
    sent = next(one for one, message in fake.messages if message.thread == task)
    answer = ThreadAnswer(selected=(label,))
    name = f"{sent.message_id}/q-1"
    return fake.owner_answers(sent.thread_id, {name: answer}, label)


@pytest.mark.parametrize(
    "question",
    (
        pytest.param("current", id="current"),
        pytest.param("before", id="new-review-before-inbox-refresh"),
        pytest.param("after", id="new-review-after-inbox-refresh"),
    ),
)
def test_criterion_4_his_reply_that_picks_merge_on_lems_question_merges_and_shows(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    question: str,
) -> None:
    from lem.records import owner_word

    if question != "current":
        older_review(tmp_path, monkeypatch, capsys, question)
        return
    waits = shop(tmp_path / "waits", monkeypatch)
    fake = inbox_of(waits, monkeypatch)
    lems = fake.messages[0][0].message_id
    not_now = picked(fake, SLUG, "Not now")
    others = picked(fake, "invoice-dates", "Merge")
    for reply in (not_now, lems, others):
        said = lem(capsys, waits.checkout, *owner_merge("--reply", reply))
        refused(waits, said)
    made = shop(tmp_path / "merges", monkeypatch)
    fake = inbox_of(made, monkeypatch)
    merge = picked(fake, SLUG, "Merge")
    said = lem(capsys, made.checkout, *owner_merge("--reply", merge))
    assert said["ok"] is True, said
    shown(made, "Merge", "10:30")
    proof = proven(made)
    assert (proof.source, proof.quote, proof.reply) == ("reply", "Merge", merge)
    assert owner_word.shown(proof.at) == owner_word.shown(minutes(30))


def older_review(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    question: str,
) -> None:
    """A second review reads the same tip. His Merge on the first review cannot approve it,
    even before the board replaces the question in the Inbox."""
    from msgspec.structs import replace

    from unit.landing import test_owner_repair_word as repair
    from unit.landing.merges import opened

    first = repair.offered(repair.FIX_A, 10)
    second = repair.offered(repair.FIX_B, 40)
    made = shop(tmp_path, monkeypatch, opened(reads=(first, second)))
    repair.moved_on(made)
    fake, entry, (older, newer) = repair.asked(made, monkeypatch, "merge-a", "merge-b")
    if question == "before":
        read = (made.record().landing or Landing()).reads[0]
        wait = replace(
            entry.wait, since=read.at, review_digest=inbox_merges.identity(read)
        )
        sent = Sent(message_id=older.message_id, thread_id=older.thread_id)
        waiting = replace(entry, wait=wait, sent=sent, key="lem-merge-a")
        state = made.space.state
        store.write(state, store.read(state), Record(entries=(waiting,)), minutes(41))
    reply = repair.answered(fake, older, "Merge")
    said = lem(capsys, made.checkout, *owner_merge("--reply", reply))
    refused(made, said)
    assert said["refusal"]["code"] == repair.OLDER, said
    if question == "after":
        assert newer.message_id in said["refusal"]["why"]
        current = repair.answered(fake, newer, "Merge")
        merged = lem(capsys, made.checkout, *owner_merge("--reply", current))
        assert merged["ok"], merged
        assert proven(made).reply == current


def stopped_at(
    folder: Path, monkeypatch: pytest.MonkeyPatch, *, as_task: bool = True
) -> tuple[stop.Landed, Session]:
    """The task stopped at round 3 in `folder`, with the ports over its model, and the Claude
    Code session the answer runs from: the task's own, or (`as_task` False) one of no task."""
    git, made = stop.landed(folder)
    stop.facing(monkeypatch, git)
    ports = stop.ports_of(git)
    monkeypatch.setattr(wiring, "bound", lambda place: ports)
    task = stop.SLUG if as_task else None
    talk = Session(config=folder / "claude", cwd=made.space.checkout, task=task)
    if as_task:
        talk.launched(stop.at(-30))
        talk.recorded(made.space.state, stop.at(-30))
    for name, value in talk.environ().items():
        monkeypatch.setenv(name, value)
    return made, talk


def test_criterion_6_his_merge_anyway_counts_only_when_he_gave_it_after_the_stop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """His merge anyway counts only when typed after the stop. A bare "repair" typed in a
    session of no task proves no Repair, which starts a builder; his Repair typed with a note
    keeps the note apart, and the fix builder's brief carries it as his words
    (`docs/plans/2026-12-18-repairs-carry-their-fix.md`, criteria 3 and 3.5)."""
    from lem.records.owner_word import OwnerWord

    hermetic(monkeypatch)
    monkeypatch.chdir(tmp_path)
    repair = ("land", "answer", stop.SLUG, "--round", "3", "repair", "--typed")
    made, elsewhere = stopped_at(tmp_path / "no-task", monkeypatch, as_task=False)
    elsewhere.typed(stop.at(5), "repair")
    said = lem(capsys, made.space.checkout, *repair, "repair")
    refusal = said.get("refusal") or {}
    assert (said["ok"], refusal.get("code")) == (False, "owner-word-no-task"), said
    assert (tasks.read(made.space.state, stop.SLUG).landing or Landing()).answers == ()
    made, talk = stopped_at(tmp_path, monkeypatch)
    checkout = made.space.checkout
    words = ("land", "answer", stop.SLUG, "--round", "3", "merge", "--typed")
    talk.typed(stop.at(1), "merge anyway")
    said = lem(capsys, checkout, *words, "merge anyway")
    assert (said["code"], said["ok"]) == (1, False), said
    assert said["refusal"]["code"] == "owner-word-typed", said
    assert (tasks.read(made.space.state, stop.SLUG).landing or Landing()).answers == ()
    message = "The findings can wait. merge anyway"
    talk.typed(stop.at(5), message)
    said = lem(capsys, checkout, *words, "merge anyway")
    assert said["ok"] is True, said
    landing = tasks.read(made.space.state, stop.SLUG).landing or Landing()
    assert [(one.round, one.answer) for one in landing.answers] == [(3, "merge")]
    (answered,) = landing.answers
    assert isinstance(answered.proof, OwnerWord), answered
    assert (answered.proof.source, answered.proof.message) == ("typed", message)
    raw = (places.task_folder(made.space.state, stop.SLUG) / "task.json").read_text()
    assert message in raw
    assert "10:05" in raw
    made, talk = stopped_at(tmp_path / "noted", monkeypatch)
    note = "Repair it. Also check the plan files of 2026-11."
    talk.typed(stop.at(5), note)
    said = lem(capsys, made.space.checkout, *repair, "Repair it.")
    assert said["ok"] is True, said
    folder = places.task_folder(made.space.state, stop.SLUG)
    (kept,) = json.loads((folder / "task.json").read_text())["landing"]["answers"]
    assert (kept["answer"], kept.get("note")) == ("repair", note), kept
    state = made.space.state
    brief = review_repair.following(state, tasks.read(state, stop.SLUG))
    assert brief is not None
    assert note in (brief.why or ""), brief
