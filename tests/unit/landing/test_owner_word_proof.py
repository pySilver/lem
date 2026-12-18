"""The proofs of the owner's word on a merge in his name and on his answer to the review's stop
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2; criteria 2 to 6):
one whole sentence of a message he typed in the session (`--typed`), after the pull request was
proposed in a task's session, or any time before in a session that holds no task and that Lem's
session-start hook marked as one with no task at its first start, which is then his standing
word; or his reply in the task's Inbox thread that picks Merge on Lem's merge
question (`--reply`). The merged pull request, its one commit and the task's record show his
whole message, or his reply, and its time. Each case first imports the record of his word that
the change adds (`lem.records.owner_word`), which it reads on the task's record: on the code
before the change it fails there, and not on the flags `--typed` and `--reply` that the change
adds to commands that exist."""

import json
from typing import TYPE_CHECKING, Any

from fakes.owner_turns import Session
from fakes.plannotator import FakePlannotator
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

    import pytest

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


def test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from lem.records import owner_word

    made = shop(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    message = "I read the diff. ok, merge it please"
    talk.typed(minutes(20), message)
    talk.typed(minutes(25), "please don't merge it yet")
    for part in ("merge it", "I read the diff. ok", "ok, merge it"):
        refused(made, lem(capsys, made.checkout, *owner_merge("--typed", part)))
    said = lem(capsys, made.checkout, *owner_merge("--typed", "ok, merge it please"))
    assert said["ok"] is True, said
    shown(made, message, "10:20")
    proof = proven(made)
    assert (proof.source, proof.quote, proof.message, proof.standing) == (
        "typed",
        "ok, merge it please",
        message,
        False,
    )
    assert owner_word.shown(proof.at) == owner_word.shown(minutes(20))


def test_criterion_3_words_he_typed_before_the_proposal_do_not_count(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from lem.records import owner_word

    proposed = owner_word.shown(PROPOSED)
    made = shop(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(-60), "merge it when it is green")
    talk.typed(minutes(-20), "yes")
    for words in ("yes", "merge it when it is green"):
        said = lem(capsys, made.checkout, *owner_merge("--typed", words))
        refused(made, said)
        assert said["refusal"]["code"] == "owner-word-typed", said
        assert proposed in said["refusal"]["why"], said
    landing = made.record().landing or Landing()
    assert (landing.intent, landing.standing) == (None, None)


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


def test_criterion_4_his_reply_that_picks_merge_on_lems_question_merges_and_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from lem.records import owner_word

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


def test_criterion_5_his_standing_word_in_a_session_of_no_task_merges_and_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from lem.records import owner_word

    made = shop(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, None)
    talk.marked(minutes(-80), "startup", None)
    message = (
        "You are in charge now. Monitor the board for merges and approve in my name."
    )
    talk.typed(minutes(-75), message)
    words = "Monitor the board for merges and approve in my name."
    said = lem(capsys, made.checkout, *owner_merge("--typed", words))
    assert said["ok"] is True, said
    shown(made, message, "08:45")
    added = [line for line in made.pull().body.splitlines() if message in line]
    assert any("standing" in line.lower() for line in added), made.pull().body
    proof = proven(made)
    assert (proof.source, proof.message, proof.standing) == ("typed", message, True)
    assert owner_word.shown(proof.at) == owner_word.shown(minutes(-75))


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
