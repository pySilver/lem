"""The records: every struct writes the JSON it reads back, a union is told apart by its
`kind`, a key a newer release adds is read past, and a default is left out of the file."""

import msgspec
import pytest

from fakes.records import MOMENT, record
from lem.model.landing import green_words
from lem.records.approvals import Approval
from lem.records.decisions import Answered, Breaker, Taken
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked, ReleaseHold
from lem.records.journal.entry import Entry
from lem.records.journal.landing import CheckWait
from lem.records.journal.merge import RefusalNoted
from lem.records.journal.task import StateNoted, Summary
from lem.records.landing.checks import Lowered
from lem.records.landing.merge import MergeIntent, Refused
from lem.records.landing.record import Landing, Pull
from lem.records.landing.review import Named, Reviewed
from lem.records.record import Record

SHA = "a" * 40


def test_every_hold_reads_back_as_its_own_kind() -> None:
    holds = (
        OwnerHold(on="criteria", line="the criteria wait for the owner", since=MOMENT),
        BreakerHold(number=2, since=MOMENT),
        Blocked(why="the base is red", fix="wait", after="repair-base", since=MOMENT),
        Parked(since=MOMENT),
        ReleaseHold(
            began="0.9.0", running="1.1.0", say="drop, then resume", since=MOMENT
        ),
    )
    for hold in holds:
        written = msgspec.json.encode(record(hold=hold))
        assert msgspec.json.decode(written, type=Record).task.hold == hold


def test_a_decision_and_a_journal_entry_carry_their_kind() -> None:
    taken = Taken(id=1, at=MOMENT, what="w", chose="c", why="y", by="lead")
    breaker = Breaker(
        id=2,
        at=MOMENT,
        cause="criteria",
        what="t",
        document="breaker-2.md",
        handoff="handoff.md",
    )
    wait = CheckWait(at=MOMENT, reason="load", load=12.5, start_below=8.0)
    refusal = Refused(
        tip=SHA, source="github", kind="rule", line="no", by="merger", at=MOMENT
    )
    noted = RefusalNoted(at=MOMENT, refusal=refusal)
    whole = msgspec.structs.replace(
        record(decisions=(taken, breaker)), journal=(wait, noted)
    )
    written = msgspec.json.encode(whole)
    assert b'"kind":"taken"' in written
    assert b'"kind":"check-wait"' in written
    assert msgspec.json.decode(written, type=Record) == whole
    assert (
        msgspec.json.decode(
            b'{"kind":"refused","at":"2026-11-25T10:00:00Z","refusal":'
            + msgspec.json.encode(refusal)
            + b"}",
            type=Entry,
        )
        == noted
    )


def test_an_unknown_kind_of_entry_is_a_refusal_to_read() -> None:
    with pytest.raises(msgspec.ValidationError, match="Invalid value 'gone'"):
        msgspec.json.decode(b'{"kind":"gone","at":"2026-11-25T10:00:00Z"}', type=Entry)


def test_a_landing_with_a_merge_intent_reads_back_whole() -> None:
    intent = MergeIntent(tip=SHA, by="owner", via="board", at=MOMENT)
    landing = Landing(
        round=2,
        phase="open",
        pull=Pull(number=7, url="https://example.com/7", title="Fix the login"),
        pushed=SHA,
        intent=intent,
    )
    whole = msgspec.structs.replace(record(), landing=landing)
    assert msgspec.json.decode(msgspec.json.encode(whole), type=Record) == whole


def test_a_default_is_left_out_of_the_file() -> None:
    written = msgspec.json.decode(msgspec.json.encode(record()))
    assert sorted(written["task"]) == ["ask", "opened", "since", "slug", "status"]
    assert sorted(written) == [
        "journal",
        "landing",
        "release",
        "revision",
        "schema",
        "task",
    ]


def test_a_record_is_a_value_that_no_one_changes_in_place() -> None:
    made = record()
    field = "status"
    with pytest.raises(AttributeError):
        setattr(made.task, field, "dropped")


def test_an_abbreviated_commit_is_refused_on_reading() -> None:
    whole = b'"by":"owner","via":"board"'
    with pytest.raises(msgspec.ValidationError, match=r"\$\.tip"):
        msgspec.json.decode(
            b'{"tip":"abc",' + whole + b',"at":"2026-11-25T10:00:00Z"}',
            type=MergeIntent,
        )


def test_a_silent_review_attempt_made_no_careful_call() -> None:
    silent = (
        b'{"attempt":2,"tip":"' + SHA.encode() + b'","of":"change","scope":"whole",'
        b'"floor":"read","kind":"read","silent":[{"name":"codex","why":"no answer"}],'
        b'"at":"2026-11-25T10:00:00Z"}'
    )
    assert msgspec.json.decode(silent, type=Reviewed).careful is None


def test_a_review_attempt_keeps_its_word_on_the_bar_in_a_form_the_release_before_reads() -> (
    None
):
    before = (
        b'{"attempt":1,"tip":"' + SHA.encode() + b'","of":"change","scope":"whole",'
        b'"floor":"read","kind":"read","answered":["claude"],'
        b'"at":"2026-11-25T10:00:00Z"}'
    )
    old = msgspec.json.decode(before, type=Reviewed)
    assert old.lowered == ()
    worded = msgspec.structs.replace(
        old, lowered=(Named(name="tests/test_login.py", why="the reason holds"),)
    )
    written = msgspec.json.decode(msgspec.json.encode(worded))
    assert written["lowered"] == [
        {"name": "tests/test_login.py", "why": "the reason holds"}
    ]
    # every key the release before reads is there, unchanged, beside the new one
    written.pop("lowered")
    assert written == msgspec.json.decode(before)


def test_a_lowered_bar_keeps_the_builders_reason_and_the_reviewers_answer() -> None:
    lowered = Lowered(
        path="tests/test_login.py",
        how="a test removed",
        reason="the test checked the old form",
        reviewer="the new form has its own test",
    )
    assert msgspec.json.decode(msgspec.json.encode(lowered), type=Lowered) == lowered


def test_a_folded_journal_keeps_why_the_task_ended() -> None:
    last = StateNoted(
        at=MOMENT, status="dropped", line="the owner dropped it: wrong ask"
    )
    summary = Summary(
        at=MOMENT,
        statuses=("queued", "building", "dropped"),
        last_state=last,
        first=MOMENT,
        last=MOMENT,
        entries=12,
    )
    read = msgspec.json.decode(msgspec.json.encode(summary), type=Entry)
    assert isinstance(read, Summary)
    assert read.last_state == last


def test_a_decision_of_the_experts_of_the_release_before_stays_one_no_two_families_settled() -> (
    None
):
    before = (
        b'{"kind":"taken","id":3,"at":"2026-11-25T10:00:00Z","what":"Which store",'
        b'"chose":"Redis","why":"both agree","by":"experts","advisers":["fable","astra"]}'
    )
    old = msgspec.json.decode(before, type=Taken)
    assert old.answered == ()
    assert green_words.without_him(old)
    answers = (
        Answered(family="claude", pick="Redis"),
        Answered(family="codex", pick="Redis"),
    )
    settled = msgspec.structs.replace(old, answered=answers)
    assert not green_words.without_him(settled)
    written = msgspec.json.decode(msgspec.json.encode(settled))
    assert written.pop("answered") == [
        {"family": "claude", "pick": "Redis"},
        {"family": "codex", "pick": "Redis"},
    ]
    assert written == msgspec.json.decode(before)


def test_a_lowered_bar_of_the_release_before_has_no_verdict_and_the_new_one_sits_beside_it() -> (
    None
):
    before = (
        b'{"path":"tests/test_login.py","how":"a test removed",'
        b'"reason":"the test checked the old form","reviewer":"holds: the form is gone"}'
    )
    old = msgspec.json.decode(before, type=Lowered)
    assert old.holds is None
    written = msgspec.json.decode(
        msgspec.json.encode(msgspec.structs.replace(old, holds=True))
    )
    assert written.pop("holds") is True
    assert written == msgspec.json.decode(before)
    word = b'{"name":"tests/test_login.py","why":"the reason holds"}'
    assert msgspec.json.decode(word, type=Named).holds is None


def test_an_approval_of_the_release_before_rests_on_no_words_and_his_words_sit_beside_it() -> (
    None
):
    before = (
        b'{"number":1,"at":"2026-11-25T10:00:00Z","by":"owner","size":"full",'
        b'"why":"a new column","digest":"d","criteria":[]}'
    )
    old = msgspec.json.decode(before, type=Approval)
    assert old.words is None
    worded = msgspec.structs.replace(old, words="C2 · The empty space must go too")
    written = msgspec.json.decode(msgspec.json.encode(worded))
    assert written.pop("words") == "C2 · The empty space must go too"
    assert written == msgspec.json.decode(before)
