"""`lem land repair`, the owner's repair at the merge call in his name (criteria 1, 2 and 5 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, tasks 2 and 3), run in this
process through the command's own tree, as the task's session runs it.

The task is the plain landing's open one (`unit.landing.owner_word`): proposed at 10:00, and the
merge agent's read of the proposed tip calls the owner at 10:10. His word after that call starts
one builder of his repair, whose job is his own words; a word from before it, and a Repair pick
with no note on a question that showed no fix, start none (the pick asks him what to repair). A
bare Repair on a question that showed the merge agent's fix starts one builder with that fix,
only while the question's review counts (`docs/plans/2026-12-18-repairs-carry-their-fix.md`,
criteria 5 and 11). When that builder commits nothing,
`--none` ends the repair with its reason, and the merge question of the tip goes to him again
with that reason. On the code before the change the command does not exist: each case fails on
its exit code, but the case of criterion 5, which fails on his merge question with no reason in
it."""

import json
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.addons.inbox import body, rules, store
from lem.addons.inbox import merges as inbox_merges
from lem.addons.inbox.messages import Door, Sent
from lem.addons.inbox.records import Entry, Wait
from lem.addons.inbox.records import Look as InboxLook
from lem.addons.inbox.records import Record as InboxRecord
from lem.addons.inbox.source import RowFacts
from lem.app import wiring
from lem.app.landing.pull_identity import seen
from lem.app.owner.said import where_of
from lem.board.views import where
from lem.board.views.world import Seen
from lem.cli import lazy
from lem.model.owner import merges
from lem.model.owner.looks import Look, MergeBasis
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.landing.propose import MergeRead
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.merges import MOVED, MOVED_TREE, facing, opened
from unit.landing.owner_word import (
    PROPOSED,
    SLUG,
    Shop,
    lem,
    minutes,
    owner_merge,
    seen_as,
    shop,
)
from unit.landing.test_owner_word_proof import QUESTION, in_session, inbox_of, picked
from unit.landing.worlds import BASE, MOMENT, PULL, READ, TIP, TREE

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.model.landing.world import World
    from lem.ports.place import Place
    from lem.ports.plannotator_inbox import Sent as Posted
    from lem.records.landing.repair import OwnerRepair
    from lem.records.record import Record

# The merge agent's read that calls the owner on the proposed tip, ten minutes after the proposal.
CALLED_AT = minutes(10)
CALL = replace(READ, verdict="call", at=CALLED_AT)
# His sentence of criterion 2, in the whole message he typed.
SENTENCE = "repair it: the map shows two copies of the legend"
MESSAGE = f"I read the diff. {SENTENCE}"
# The job of the span of the builder of his repair (task 1, `span_forms`).
JOB = "the owner's repair at the merge"
# The builder's reason for no commit (criterion 5).
NO_COMMIT = "the map already shows one copy of the legend on this tip"
# The board's address of a task's thread in the owner's Inbox, before the task's name.
THREAD = "http://board.test/inbox/"
# The fixes the merge agent proposed in its review A of the proposed tip and, after origin's base
# moved, in its review B of the same tip (criteria 1 and 5 of the plan of 2026-12-18).
FIX_A = "remove the 14 references to surfaces.md"
FIX_B = "remove the 14 references; check the other plan files by their short names"
# The second fix of a call about two must-fix, and the merge agent's review of that call, with
# the lines of each must-fix in turn (review 1, must-fix 3).
FIX_C = "add the plan files of 2026-11 to the check of short names"
TWO_FIXES = f"""Verdict: call. Round 2 ended out of scope: the fix of must-fix 2 adds a new risk.
Failure: criterion 2 fails: 14 comments still name surfaces.md.
Risk: the docstrings point to files that no longer exist.
Fix: {FIX_A}
Failure: criterion 4 fails: the plan files of 2026-11 are not checked.
Risk: a short name of a plan of 2026-11 stays wrong.
Fix: {FIX_C}
Recommended: Repair. Both fixes change only comments, inside the approved criteria.
"""
# The refusal of a Repair on the question of a review that no longer counts (criterion 5.3).
OLDER = "repair-older-offer"


def called(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Shop:
    """The open task whose merge agent's read calls the owner on the proposed tip."""
    return shop(tmp_path, monkeypatch, opened(reads=(CALL,)))


def repair(
    capsys: pytest.CaptureFixture[str], made: Shop, *words: str
) -> tuple[int, dict[str, object]]:
    """`lem land repair SLUG WORDS` in this process: its exit code and its envelope (none
    when the command printed nothing)."""
    code = lazy.main(["--repo", str(made.checkout), "land", "repair", SLUG, *words])
    out = capsys.readouterr().out
    return code, (json.loads(out) if out else {})


def repairs_of(made: Shop) -> tuple[OwnerRepair, ...]:
    """His repairs on the task's record now."""
    return (made.record().landing or Landing()).repairs


def builders(record: Record) -> list[tuple[str | None, bool]]:
    """The spans of the builder of his repair on `record`: each with whether it is open."""
    return [
        (span.job, span.end is None)
        for span in record.task.spans
        if span.name == "builder" and span.job == JOB
    ]


def look_at(record: Record) -> Look:
    """The board's look at `record`, with origin's base as the checks saw it."""
    return Look(record=record, basis=MergeBasis(tree=TREE, base=BASE, land="agent"))


def offered(fix: str, minute: int) -> MergeRead:
    """The merge agent's read at `minute` that calls the owner and proposes `fix`, with Lem's
    recommendation of Repair (`MergeRead.offer`), read through its JSON as Lem reads a record
    on disk."""
    offer = {
        "failure": "criterion 2 fails: 14 comments still name surfaces.md",
        "risk": "the docstrings point to files that no longer exist",
        "fix": fix,
        "recommended": "Repair",
        "why": "the fix changes only comments, inside the approved criteria",
    }
    raw = msgspec.to_builtins(replace(CALL, at=minutes(minute)))
    assert isinstance(raw, dict)
    return msgspec.json.decode(
        msgspec.json.encode({**raw, "offer": offer}), type=MergeRead
    )


def moved_on(made: Shop) -> None:
    """Review A read origin's base before it moved, and review B reads it as it is now: the
    first of the two reads on record names the old base."""
    record = made.record()
    landing = record.landing or Landing()
    older, newer = landing.reads
    reads = (replace(older, base=MOVED, base_tree=MOVED_TREE), newer)

    def change(one: Record) -> Record:
        return replace(one, landing=replace(landing, reads=reads))

    tasks.update(made.space.state, SLUG, change, record.revision)


def merge_facts(record: Record) -> RowFacts:
    """The facts of the Inbox's merge question of `record`, as the Inbox's look reads them."""
    look = look_at(record)
    row = next(row for row in merges.merge_rows(look) if row.kind == "merge")
    return RowFacts(row=row, look=look, claude=None, now=row.since)


def shown_digest(record: Record) -> str | None:
    """The identity of the merge agent's read that the Inbox's merge question of `record`
    shows, as the Inbox's look computes it (`inbox_merges.review_of`)."""
    return inbox_merges.identity(inbox_merges.review_of(merge_facts(record)))


def asked(
    made: Shop, monkeypatch: pytest.MonkeyPatch, *names: str
) -> tuple[FakePlannotator, Entry, tuple[Posted, ...]]:
    """The owner's Inbox with Lem's merge question of each of `names` in the task's thread, in
    turn; the board's record of the Inbox keeps the last, sent in the session `claude-1` with
    the identity of the read its look shows (`shown_digest`). The owner's next message is at
    10:46."""
    fake = FakePlannotator(clock=minutes(1))
    adapter = wiring.adapter

    def bound(module: str, place: Place) -> object:
        return fake if module == "lem.adapters.plannotator" else adapter(module, place)

    monkeypatch.setattr(wiring, "adapter", bound)
    posted = tuple(
        fake.send(Message(thread=SLUG, body=QUESTION, idempotency_key=f"lem-{name}"))
        for name in names
    )
    record = made.record()
    wait = Wait(
        key=f"merge:{SLUG}",
        task=SLUG,
        kind="merge",
        since=(record.landing or Landing()).reads[-1].at,
        asks=True,
        session="claude-1",
        tip=TIP,
        review_digest=shown_digest(record),
    )
    sent = Sent(message_id=posted[-1].message_id, thread_id=posted[-1].thread_id)
    entry = Entry(wait=wait, key=f"lem-{names[-1]}", sent=sent)
    store.write(
        made.space.state, InboxRecord(), InboxRecord(entries=(entry,)), PROPOSED
    )
    fake.clock = minutes(45)
    return fake, entry, posted


def answered(fake: FakePlannotator, question: Posted, label: str) -> str:
    """The owner's reply that picks `label` on the question of the message `question`, with
    no note: its id."""
    name = f"{question.message_id}/q-1"
    answer = ThreadAnswer(selected=(label,))
    return fake.owner_answers(question.thread_id or "", {name: answer}, label)


def test_criterion_1_his_repair_typed_after_the_merge_call_starts_one_builder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """His sentence typed after the merge call writes his repair of the proposed tip, with
    his whole message as what to repair, and starts one builder with that job; the same word
    again, while that repair runs, is refused and starts no second builder."""
    made = called(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(20), MESSAGE)
    code, said = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    assert code == 0, said
    (found,) = repairs_of(made)
    assert (found.tip, found.what, found.ended) == (TIP, MESSAGE, None)
    assert builders(made.record()) == [(JOB, True)]
    following = said.get("next")
    assert isinstance(following, dict), said
    assert following.get("do") == "spawn", said
    assert MESSAGE in json.dumps(following), said
    code, said = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    assert code == 1, said
    assert len(repairs_of(made)) == 1
    assert builders(made.record()) == [(JOB, True)]
    # on a call that proposed FIX_A, his message is his note beside the agent's fix, which
    # fills none of his words (criterion 3.4 of 2026-12-18)
    made = shop(tmp_path / "noted", monkeypatch, opened(reads=(offered(FIX_A, 10),)))
    in_session(made, monkeypatch, SLUG).typed(minutes(20), MESSAGE)
    code, said = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    assert code == 0, said
    (kept,) = json.loads(made.raw())["landing"]["repairs"]
    assert (kept.get("fix"), kept.get("note")) == (FIX_A, MESSAGE), kept
    assert FIX_A not in json.dumps(kept["proof"]), kept
    told = json.dumps(said.get("next"))
    assert FIX_A in told, said
    assert MESSAGE in told, said
    two_must_fix(tmp_path / "two", monkeypatch, capsys)


def two_must_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A call after a round ended out of scope offers two must-fix, each with its own lines
    (review 1, must-fix 3): the offer keeps every line of a label, his Repair sends both
    fixes to its one builder, and a `Check:` beside a fix recommends nothing, sends no fix,
    and offers the Repair of his note, not the one of the fix shown (review 2, must-fix 2)."""
    from lem.model.landing import merge_offer, repair_offer

    two = merge_offer.offer_of(TWO_FIXES)
    assert two is not None
    assert (two.fix, two.check, two.recommended) == (
        f"{FIX_A}; {FIX_C}",
        None,
        "Repair",
    )
    assert two.failure is not None
    assert "criterion 4" in two.failure
    mixed = merge_offer.offer_of(TWO_FIXES.replace("Fix: ", "Check: ", 1))
    assert mixed is not None
    assert (mixed.fix, mixed.check, mixed.recommended) == (FIX_C, FIX_A, None)
    assert repair_offer.fix_of(replace(CALL, offer=mixed)) is None
    repairs = [
        body.choices_of(merge_facts(opened(reads=(replace(CALL, offer=one),))))[1]
        for one in (two, mixed)
    ]
    assert repairs == [body.FIX_REPAIR, body.MERGE_REPAIR]
    made = shop(tmp_path, monkeypatch, opened(reads=(replace(CALL, offer=two),)))
    in_session(made, monkeypatch, SLUG).typed(minutes(20), "repair")
    code, said = repair(capsys, made, "--tip", TIP, "--typed", "repair")
    assert code == 0, said
    told = json.dumps(said.get("next"))
    assert (FIX_A in told, FIX_C in told) == (True, True), said


def test_criterion_2_a_word_from_before_the_merge_call_starts_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """His sentence typed after the proposal but before the merge agent's read called him is
    refused, and no repair and no builder is on record. So is a bare "repair" typed after the
    call in a session that holds no task, on a question that showed a fix: a typed Repair
    proves his word only in the task's session (criterion 3 of 2026-12-18)."""
    for folder, (session, minute, typed, refused) in {
        "before": (SLUG, 5, SENTENCE, "owner-word-typed"),
        "no-task": (None, 20, "repair", "owner-word-no-task"),
    }.items():
        made = shop(tmp_path / folder, monkeypatch, opened(reads=(offered(FIX_A, 10),)))
        monkeypatch.delenv("LEM_TASK", raising=False)
        talk = in_session(made, monkeypatch, session)
        talk.typed(minutes(minute), MESSAGE if session else typed)
        code, said = repair(capsys, made, "--tip", TIP, "--typed", typed)
        assert code == 1, (folder, said)
        refusal = said.get("refusal")
        assert isinstance(refusal, dict), said
        assert refusal.get("code") == refused, said
        assert repairs_of(made) == ()
        assert builders(made.record()) == []


def test_a_bare_repair_asks_what_with_no_fix_and_starts_only_the_shown_fix_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A bare Repair on a merge question that showed no fix starts no builder: the question of
    what to repair waits in his thread (criterion 4). On a question that showed a fix, it
    starts nothing for an older review, and one builder with the fix while the question's
    review counts, also after a new session (criteria 5 and 11); see `bare_on_a_shown_fix`."""
    made = called(tmp_path / "plain", monkeypatch)
    fake = inbox_of(made, monkeypatch)
    reply = picked(fake, SLUG, "Repair")
    at_now(made, monkeypatch, minutes(31))
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    assert code == 0, said
    (found,) = repairs_of(made)
    assert (found.tip, found.what) == (TIP, None)
    assert builders(made.record()) == []
    look = look_at(made.record())
    rows = merges.merge_rows(look)
    assert [(row.kind, row.key) for row in rows] == [("merge", f"repair:{SLUG}")]
    place = where_of(rows[0], look, lambda slug: f"{THREAD}{slug}")
    assert (f"{THREAD}{SLUG}" in place, PULL.url in place) == (True, False)
    assert where.where(Seen(record=made.record()), rows[0]) == where.REPAIRING
    back_to_merge(made, fake, monkeypatch, capsys)
    kept_for_the_release_before(tmp_path / "kept", monkeypatch, capsys)
    # a task he marked for his review, whose merge agent said merge: the question shows the
    # read with Lem's reason why the merge is his, and his bare Repair on it asks what to
    # repair, never refused as an answer to an older review (review 1, must-fix 1)
    plain = opened(reads=(replace(READ, at=CALLED_AT),))
    marked = replace(plain, task=replace(plain.task, owner_review=MOMENT))
    made = shop(tmp_path / "marked", monkeypatch, marked)
    fake, _, (question,) = asked(made, monkeypatch, "merge")
    reply = answered(fake, question, "Repair")
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    assert code == 0, said
    assert [(one.what, one.fix) for one in repairs_of(made)] == [(None, None)]
    bare_on_a_shown_fix(tmp_path / "offered", monkeypatch, capsys)


def back_to_merge(
    made: Shop,
    fake: FakePlannotator,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Back on the repair question asks about the merge again. It authorizes neither
    a builder nor a merge, even with an earlier merge instruction in the session."""
    from lem.app.landing import pr_his_repairs

    facts = merge_facts(made.record())
    question = body.question(facts)
    sent = fake.send(Message(thread=SLUG, body=question, idempotency_key="what"))
    wait = Wait(
        key=facts.row.key, task=SLUG, kind="merge", since=facts.row.since, tip=TIP
    )
    posted = Sent(message_id=sent.message_id, thread_id=sent.thread_id)
    entry = Entry(wait=wait, key="what", sent=posted)
    state = made.space.state
    store.write(state, store.read(state), InboxRecord(entries=(entry,)), minutes(32))
    fake.clock = minutes(33)
    answer = {f"{sent.message_id}/q-1": ThreadAnswer(text="Back")}
    reply = fake.owner_answers(sent.thread_id, answer, "Back")
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(32), "merge it")
    at_now(made, monkeypatch, minutes(35))
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    assert code == 0, said
    assert builders(made.record()) == []
    assert "Back" in question
    again = merge_facts(made.record())
    assert (again.row.key, again.row.since) == (f"merge:{SLUG}", minutes(35))
    assert "made no commit" not in body.question(again)
    public = pr_his_repairs.lines(made.record().landing)
    assert len(public) == 1 and "No builder started" in public[0]
    stale = lem(capsys, made.checkout, *owner_merge("--typed", "merge it"))
    assert stale["refusal"]["code"] == "owner-word-typed"
    assert made.forge.merge_calls == []
    talk.typed(minutes(40), "merge it now")
    assert lem(capsys, made.checkout, *owner_merge("--typed", "merge it now"))["ok"]


def kept_for_the_release_before(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Criterion 11: his bare Repair on a question that showed `FIX_A` keeps the keys of a
    repair that Lem 0.4.35 reads, with his pick in `what`, so that release reads a started
    repair that waits for no words of his, and the fix apart. The record is checked before
    the exit code: on the code before the change this repair waits with no `what`."""
    made = shop(tmp_path, monkeypatch, opened(reads=(offered(FIX_A, 10),)))
    fake, _, (question,) = asked(made, monkeypatch, "merge")
    reply = answered(fake, question, "Repair")
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    (kept,) = json.loads(made.raw())["landing"]["repairs"]
    assert {"tip", "what", "at", "proof"} <= kept.keys(), kept
    assert kept["what"], kept
    assert FIX_A not in kept["what"]
    assert (kept.get("fix"), kept.get("note")) == (FIX_A, None)
    assert code == 0, said


def bare_on_a_shown_fix(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Review A proposed `FIX_A`; origin's base moved, and review B of the same tip proposed
    `FIX_B`, whose question replaced A's. His Repair on A's question starts nothing, and names
    B's question; the Inbox keeps B's question across a new session; his bare Repair on it
    starts one builder with `FIX_B`, read twice still one, and the record keeps `FIX_B`."""
    made = shop(
        tmp_path, monkeypatch, opened(reads=(offered(FIX_A, 10), offered(FIX_B, 40)))
    )
    moved_on(made)
    fake, entry, (older, newer) = asked(made, monkeypatch, "merge-a", "merge-b")
    on_a = answered(fake, older, "Repair")
    code, said = repair(capsys, made, "--tip", TIP, "--reply", on_a)
    refusal = said.get("refusal")
    assert isinstance(refusal, dict), said
    assert (code, refusal.get("code")) == (1, OLDER), said
    assert newer.message_id in f"{refusal.get('why')} {refusal.get('fix')}", refusal
    assert (repairs_of(made), builders(made.record())) == ((), [])
    # the board replaces A's question by B's between two reads of its record: the command
    # takes the question and the read it showed from one read, so his reply on A still
    # starts nothing (review 1, should 6)
    first = (made.record().landing or Landing()).reads[0]
    sent_a = Sent(message_id=older.message_id, thread_id=older.thread_id)
    wait_a = replace(
        entry.wait, since=first.at, review_digest=inbox_merges.identity(first)
    )
    entry_a = replace(entry, wait=wait_a, key="lem-merge-a", sent=sent_a)
    replaced = iter((InboxRecord(entries=(entry_a,)),))
    real = store.read
    monkeypatch.setattr(
        store, "read", lambda state: next(replaced, None) or real(state)
    )
    code, said = repair(capsys, made, "--tip", TIP, "--reply", on_a)
    monkeypatch.setattr(store, "read", real)
    refusal = said.get("refusal")
    assert isinstance(refusal, dict), said
    assert (code, refusal.get("code")) == (1, OLDER), said
    assert (repairs_of(made), builders(made.record())) == ((), [])
    # the task's session changes: the Inbox keeps B's question, and sends no new one
    door = Door(running=True, url="http://127.0.0.1:19080")
    waits = (replace(entry.wait, session="claude-2"),)
    kept = rules.decide(InboxLook(now=minutes(45), door=door, waits=waits), (entry,))
    assert (kept.withdraw, kept.send) == ((), ())
    # a note sent while no session ran asks nothing: when a session runs again, the question
    # with its choices takes its place (review 1, must-fix 2)
    noted = replace(entry, wait=replace(entry.wait, session=None))
    sent = rules.decide(InboxLook(now=minutes(45), door=door, waits=waits), (noted,))
    assert (sent.forget, sent.send) == ((noted,), waits)
    reply = answered(fake, newer, "Repair")
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    assert code == 0, said
    assert builders(made.record()) == [(JOB, True)]
    assert FIX_B in json.dumps(said.get("next")), said
    # the next session reads the same reply again: no second builder
    code, said = repair(capsys, made, "--tip", TIP, "--reply", reply)
    assert code == 1, said
    assert (len(repairs_of(made)), builders(made.record())) == (1, [(JOB, True)])
    (kept_repair,) = json.loads(made.raw())["landing"]["repairs"]
    assert (kept_repair.get("fix"), kept_repair.get("note")) == (FIX_B, None)


def test_criterion_5_a_repair_with_no_commit_gives_his_merge_question_back_with_the_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The builder of his repair committed nothing: `--none` ends the repair with its reason
    and the builder's span in one write; the merge of the tip is his again, and his merge
    question comes back since that end, with the builder's reason in it. What the end gives
    him is asserted first, and the exit codes after it: on the code before the change the
    command does not exist, and the case fails on his merge question, which carries no
    reason."""
    made = called(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(20), MESSAGE)
    begun = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    ended = repair(capsys, made, "--none", NO_COMMIT)
    look = look_at(made.record())
    rows = [row for row in merges.merge_rows(look) if row.key != f"repair:{SLUG}"]
    merge = [row for row in rows if row.kind == "merge"]
    assert len(merge) == 1, rows
    facts = RowFacts(row=merge[0], look=look, claude=None, now=merge[0].since)
    assert NO_COMMIT in body.question(facts), (begun, ended)
    assert begun[0] == 0, begun
    assert ended[0] == 0, ended
    (found,) = repairs_of(made)
    assert found.ended is not None, found
    assert found.ended.why == NO_COMMIT
    assert merge[0].since == found.ended.at
    assert builders(made.record()) == [(JOB, False)]


def at_now(made: Shop, monkeypatch: pytest.MonkeyPatch, moment: datetime) -> None:
    """Every read of the world in the landing gives the open pull request of `made` on
    origin's base, as `shop` gives it, at the moment `moment`."""
    tree = made.git.tree(made.checkout, made.base)

    def gathered(*_: object, **__: object) -> World:
        pull = seen(made.pull())
        return facing(pull=pull, base=made.base, base_tree=tree, now=moment)

    seen_as(monkeypatch, gathered)


def test_a_merge_word_from_before_his_repair_merges_nothing_after_it_ended_with_no_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Review 1, must-fix 1: he typed "ok, merge it" after the merge call, then his repair at
    10:25, whose builder committed nothing (`--none` at 10:35). His Repair answered that merge
    word, so `lem land merge --by owner --typed` on it is refused and merges nothing; a word he
    typed after the end merges the tip."""
    made = called(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(15), "ok, merge it")
    talk.typed(minutes(20), MESSAGE)
    at_now(made, monkeypatch, minutes(25))
    begun = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    at_now(made, monkeypatch, minutes(35))
    ended = repair(capsys, made, "--none", NO_COMMIT)
    assert (begun[0], ended[0]) == (0, 0), (begun, ended)
    said = lem(capsys, made.checkout, *owner_merge("--typed", "ok, merge it"))
    assert (said["code"], said["ok"]) == (1, False), said
    assert said["refusal"]["code"] == "owner-word-typed", said
    assert made.forge.merge_calls == []
    assert made.pull().state == "open"
    talk.typed(minutes(40), "merge it now")
    said = lem(capsys, made.checkout, *owner_merge("--typed", "merge it now"))
    assert said["ok"] is True, said
    assert made.pull().state == "merged"
