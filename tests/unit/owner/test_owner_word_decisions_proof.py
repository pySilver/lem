"""The proof of the owner's word on his decisions (`docs/plans/2026-12-11-owner-word-and-builder-
reach-held-in-code.md`, task 3; criteria 7 and 8): his decision on breaker 1 ends the stop only
with his words typed after it, and the decision keeps his whole message, of which the squash
commit's list of decisions shows only his quote and its time; his yes to the criteria counts only when Lem asked him and
he typed it after the ask, and with no ask put it is refused whatever proof it gives, none too.
Each case fails first on the code before the change, and not on the flags `--typed` and
`--reply` that the change adds to commands that exist: criterion 7's and the reply's at the
import of the record of his word that the change adds (`lem.records.owner_word`), which they read
on the decision, and criterion 8's at an approval with no proof and no ask, which that code
records.

Criterion 9 (decision 42, job 3d of task 3): his decision of the talk with no breaker takes his
reply to the task's ask that Lem sent to the Inbox, which picks `--chose`, and no reply on
another task's ask or on another message of the thread, and his reply proves only the answer it
picks on the ask's question (`lem ask took --typed W --reply ID`); and the line Lem prints for
his own words on a page that `lem ask page` read is one the branch takes, with the page as the
proof.

His Start again on a breaker is no decision (`docs/plans/2026-12-14-start-again-with-what-was-
learned.md`, task 4; criterion 1): a decision would clear the breaker's hold and let the old build
go on, so `lem decisions log` refuses it, the stop stands, and the fix is `lem task again`. On the
code before that change the decision is logged and the hold is cleared."""

import json
import shlex
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.asks import explained, page_took, put, recorded
from lem.app.asks.took_out import PageEnd
from lem.app.decisions.writing import updated
from lem.app.tasks import shown_answer
from lem.cli import lazy
from lem.model.landing import merge_decided
from lem.model.task import repairs
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.ask_steps import PageAnswer
from lem.records.decisions import Taken
from lem.records.holds import BreakerHold
from lem.records.questions import Answer
from lem.records.record import Record
from lem.store import tasks
from unit.asks import pages, test_moved_session, world
from unit.asks.test_moved_ask import CELL, FORM
from unit.landing.test_owner_word_proof import QUESTION as MERGE_QUESTION
from unit.owner.test_owner_word_decisions import FULL
from unit.owner.test_owner_word_records import as_json, before_form
from unit.owner.word_world import (
    AFTER,
    ASKED,
    BEFORE,
    NOW,
    SLUG,
    WHAT,
    Shaped,
    criteria_wait,
    launched,
    put_at,
    shaped,
    stopped,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Receipt


def test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from lem.records.owner_word import OwnerWord

    made = stopped(tmp_path, monkeypatch)
    log = (
        *("decisions", "log", SLUG, "--by", "owner", "--breaker", "1"),
        *("--what", WHAT, "--chose", "drop the column", "--why", "his word"),
        *("--typed", "drop the column"),
    )
    made.talk.typed(BEFORE, "drop the column")
    said = made.run(capsys, *log)
    assert (said["code"], said["ok"]) == (1, False), said
    assert isinstance(made.record().task.hold, BreakerHold)
    message = "I read the breaker. drop the column"
    made.talk.typed(AFTER, message)
    said = made.run(capsys, *log)
    assert said["ok"] is True, said
    task = made.record().task
    assert task.hold is None
    (taken,) = [one for one in task.decisions if isinstance(one, Taken)]
    assert (taken.by, taken.chose) == ("owner", "drop the column")
    assert isinstance(taken.proof, OwnerWord), taken
    assert (taken.proof.source, taken.proof.message) == ("typed", message)
    assert message in made.raw()
    listed = merge_decided.block(task.decisions) or ""
    assert taken.proof.when() in listed, listed
    assert "I read the breaker." not in listed, listed


@pytest.mark.parametrize(
    ("chose", "typed"),
    [
        ("Start again", "Start again."),
        ("start it again", "Start it again."),
        ("Start over", "Start over."),
    ],
)
def test_his_start_again_on_a_breaker_is_no_decision_and_its_fix_is_lem_task_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    chose: str,
    typed: str,
) -> None:
    made = stopped(tmp_path, monkeypatch)
    made.talk.typed(AFTER, typed)
    said = made.run(
        capsys,
        *("decisions", "log", SLUG, "--by", "owner", "--breaker", "1"),
        *("--what", WHAT, "--chose", chose, "--why", "his word"),
        *("--typed", typed),
    )
    assert (said["code"], said["ok"]) == (1, False), said
    refusal = said["refusal"]
    assert refusal["code"] == "owner-word-again", refusal
    assert f"lem task again {SLUG}" in refusal["fix"], refusal
    task = made.record().task
    assert isinstance(task.hold, BreakerHold)
    assert not [one for one in task.decisions if isinstance(one, Taken)]


def test_criterion_8_his_yes_counts_only_after_lem_asked_him(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    unasked = criteria_wait(tmp_path / "unasked", monkeypatch, asked=False)
    unasked.talk.typed(AFTER, "yes")
    sheet = world.folder_of(unasked.checkout) / "criteria.md"
    bare = ("criteria", "approve", SLUG, "--file", str(sheet))
    for approve in (bare, (*bare, "--typed", "yes")):
        said = unasked.run(capsys, *approve)
        assert (said["code"], said["ok"]) == (1, False), (approve, said)
        assert said["refusal"]["code"] == "owner-word-unasked", said
        assert "lem ask put" in said["refusal"]["fix"], said
        assert unasked.record().task.criteria.approvals == ()

    made = criteria_wait(tmp_path / "asked", monkeypatch, asked=True)
    made.talk.typed(BEFORE, "yes")
    sheet = world.folder_of(made.checkout) / "criteria.md"
    approve = ("criteria", "approve", SLUG, "--file", str(sheet), "--typed", "yes")
    said = made.run(capsys, *approve)
    assert (said["code"], said["ok"]) == (1, False), said
    assert made.record().task.criteria.approvals == ()
    made.talk.typed(AFTER, "yes")
    said = made.run(capsys, *approve)
    assert said["ok"] is True, said
    (approval,) = made.record().task.criteria.approvals
    assert approval.by == "owner"


def test_only_his_yes_to_the_rebuilt_criteria_approves_them_under_the_repair_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True)
    blocked = partial(repairs.blocked, line="the approval was lost", now=ASKED)
    hold = updated(made.state, SLUG, blocked).task.hold
    sheet = world.folder_of(made.checkout) / "criteria.md"
    sheet.write_text(sheet.read_text().replace("README", "guide"))
    approve = ("criteria", "approve", SLUG, "--file", str(sheet), "--typed", "yes")
    made.talk.typed(AFTER, "yes")
    refused = made.run(capsys, *approve)
    assert refused["refusal"]["code"] == "owner-word-unasked", refused
    put = put_at(
        monkeypatch, ASKED, lambda: made.run(capsys, "ask", "put", SLUG, "--criteria")
    )
    assert put["ok"] is True, put
    said = made.run(capsys, *approve)
    assert said["ok"] is True, said
    task = made.record().task
    assert task.hold == hold
    (approval,) = task.criteria.approvals
    assert approval.by == "owner"
    assert "guide" in approval.criteria[0].text
    assert task.asks[-1].questions[0].state == "answered"


OTHER = "invoice-dates"


def inbox_asked(
    made: Shaped, slug: str, text: str = world.LINE_ASK, **fields: object
) -> Receipt:
    """The receipt of an ask sent to the Inbox thread of the task `slug`."""
    world.inbox_task(made.checkout, slug, **fields)
    path = world.ask_file(made.checkout.parent / slug, text)
    asked = recorded.Asked(
        path=path, replaces=None, claude=world.SESSION, explainer=explained.NONE
    )
    put.put(made.checkout, slug, asked, made.inbox)
    receipt = world.read(made.checkout, slug).task.asks[-1].receipt
    assert receipt is not None
    return receipt


def picked(made: Shaped, message: str, thread: str, label: str) -> str:
    """The owner's reply in `thread` that sends his pick `label` on the first question of
    Lem's message `message`: its id."""
    answer = ThreadAnswer(selected=(label,))
    return made.inbox.owner_answers(thread, {f"{message}/q-1": answer}, label)


FIRST = """# The first page

:::question-multi
Keep these settings?

Lem proposes an ordinary review, a build after the plan and an interview.

1. You asked for a gift note on the receipt.
2. The change adds one field to the receipt.

- [ ] Keep all three — pro: start promptly; cost: no pause
- [ ] Careful — pro: a full review; cost: more time for the checks
- [ ] Stop after the plan — pro: you read it first; cost: the builder waits
- [ ] Brainstorm first — pro: compare designs; cost: a separate session

Recommended: Keep all three
Why: one field changes.
:::
"""
KEEP = "Keep all three"
STOP = "Stop after the plan"
THINK = "Brainstorm first"
SETTINGS = (
    "whether the task is careful",
    "the stop after the plan",
    "brainstorm first, or the interview",
)
ORDINARY = ("Not careful", "Build", "Interview")
CHANGES = ("Careful", STOP, THINK)


@pytest.mark.parametrize(
    ("group", "expected"),
    (
        pytest.param(None, (), id="single-question"),
        pytest.param(ThreadAnswer(selected=(KEEP,)), ORDINARY, id="keep"),
        pytest.param(
            ThreadAnswer(selected=("Careful",)),
            ("Careful", "Build", "Interview"),
            id="change-one",
        ),
        pytest.param(
            ThreadAnswer(selected=(KEEP, "Careful")),
            ("careful", "build", "interview"),
            id="override-keep",
        ),
        pytest.param(ThreadAnswer(selected=CHANGES), CHANGES, id="change-all"),
        pytest.param(ThreadAnswer(selected=(KEEP,)), CHANGES, id="reversed-proposals"),
        pytest.param(
            ThreadAnswer(selected=("Keep both", STOP)),
            (STOP, "Interview"),
            id="already-careful",
        ),
        pytest.param(ThreadAnswer(), (), id="only-another-block"),
        pytest.param(
            ThreadAnswer(selected=(KEEP,), note="Make it careful."),
            (),
            id="note-against-keep",
        ),
        pytest.param(
            ThreadAnswer(selected=(KEEP,), other="But careful please."),
            (),
            id="other-against-keep",
        ),
        pytest.param(
            ThreadAnswer(selected=("Careful",), text="Wait for my plan review."),
            (),
            id="words-beside-a-change",
        ),
    ),
)
def test_criterion_9_his_reply_to_the_tasks_ask_in_the_inbox_proves_his_decision(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    group: ThreadAnswer | None,
    expected: tuple[str, ...],
) -> None:
    from lem.records.owner_word import OwnerWord

    made = shaped(tmp_path, monkeypatch)
    if group is not None:
        first_answer(made, capsys, group, expected)
        return
    ours = inbox_asked(made, SLUG)
    theirs = inbox_asked(made, OTHER)
    launched(made)
    merge = made.inbox.send(
        Message(thread=SLUG, body=MERGE_QUESTION, idempotency_key=f"lem-{SLUG}-merge")
    )
    refused = (
        picked(made, theirs.message_id, theirs.thread_id, "Yes"),
        picked(made, merge.message_id, merge.thread_id, "Yes"),
    )
    reply = picked(made, ours.message_id, ours.thread_id, "Yes")
    log = (
        *("decisions", "log", SLUG, "--by", "owner", "--what", "the empty cell"),
        *("--chose", "Yes", "--why", "his answer in the Inbox"),
    )
    for other in refused:
        said = made.run(capsys, *log, "--reply", other)
        assert (said["code"], said["ok"]) == (1, False), said
    assert not [one for one in made.record().task.decisions if isinstance(one, Taken)]
    said = made.run(capsys, *log, "--reply", reply)
    assert said["ok"] is True, said
    (taken,) = [one for one in made.record().task.decisions if isinstance(one, Taken)]
    assert isinstance(taken.proof, OwnerWord), taken
    assert (taken.by, taken.chose, taken.proof.source, taken.proof.reply) == (
        "owner",
        "Yes",
        "reply",
        reply,
    )
    # His reply proves his answer to the ask's question only in the words it gives.
    answers = shaped(tmp_path / "answers", monkeypatch)
    asked = inbox_asked(answers, SLUG)
    question = f"{world.read(answers.checkout, SLUG).task.asks[-1].id}/1"
    launched(answers)
    answers.inbox.clock = asked.at
    yes = picked(answers, asked.message_id, asked.thread_id, "Yes")
    took = ("ask", "took", SLUG, "--question", question, "--reply", yes, "--typed")
    said = answers.run(capsys, *took, "No")
    assert (said["code"], said["ok"]) == (1, False), said
    assert said["refusal"]["code"] == "owner-word-reply", said
    assert answers.record().task.asks[-1].questions[0].answer is None
    said = answers.run(capsys, *took, "Yes")
    assert said["ok"] is True, said
    answer = answers.record().task.asks[-1].questions[0].answer
    assert answer is not None
    assert answer.words == "Yes"

    # A reply outside the group can hold both labels. A restart cannot
    # use the second one to log the opposite setting on the same reply.
    separate = shaped(tmp_path / "separate", monkeypatch)
    text = FIRST.replace(KEEP, "Not careful")
    receipt = inbox_asked(separate, SLUG, text)
    launched(separate)
    picks = ThreadAnswer(selected=("Careful", "Not careful"))
    both = separate.inbox.owner_answers(
        receipt.thread_id, {f"{receipt.message_id}/q-1": picks}, "Both"
    )
    args = (
        "decisions",
        "log",
        SLUG,
        "--by",
        "owner",
        "--what",
        SETTINGS[0],
        "--reply",
        both,
        "--why",
        "his reply",
        "--chose",
    )
    assert separate.run(capsys, *args, "Careful")["ok"]
    conflict = separate.run(capsys, *args, "Not careful")
    assert conflict["refusal"]["code"] == "owner-word-ambiguous"
    assert len(separate.record().task.decisions) == 1


def first_answer(
    made: Shaped,
    capsys: pytest.CaptureFixture[str],
    answer: ThreadAnswer,
    expected: tuple[str, ...],
) -> None:
    """Each choice keeps its proof, even when a different change is his only pick."""
    selected = answer.selected
    text = FIRST
    alternatives = CHANGES
    marked = len(expected) == 2
    if expected == CHANGES and selected == (KEEP,):
        alternatives = ORDINARY
        text = text.replace(
            "an ordinary review, a build after the plan and an interview",
            "a full review, a stop after the plan and a brainstorm",
        )
        for change, ordinary in zip(CHANGES, ORDINARY, strict=True):
            text = text.replace(change, ordinary)
    if marked:
        text = text.replace(KEEP, "Keep both").replace("an ordinary review, ", "")
        text = "\n".join(
            line for line in text.splitlines() if "[ ] Careful" not in line
        )
    text += "\n" + world.LINE_ASK.split("\n", 1)[1]
    receipt = inbox_asked(made, SLUG, text, owner_careful=BEFORE if marked else None)
    launched(made)
    answers = {
        f"{receipt.message_id}/q-2": ThreadAnswer(selected=("Yes",), note="Careful.")
    }
    if selected:
        answers[f"{receipt.message_id}/q-1"] = answer
    reply = made.inbox.owner_answers(receipt.thread_id, answers, ", ".join(selected))
    log = (
        "decisions",
        "log",
        SLUG,
        "--by",
        "owner",
        "--reply",
        reply,
        "--why",
        "his reply",
    )
    start = len(SETTINGS) - len(expected)
    questions = SETTINGS
    if selected == ("Careful",):
        questions = ("Whether the task is careful?", *SETTINGS[1:])
    for what, chose, change in zip(
        questions[start:], expected, alternatives[start:], strict=True
    ):
        said = made.run(capsys, *log, "--what", what, "--chose", chose)
        assert said["ok"], said
        decision = made.record().task.decisions[-1]
        assert isinstance(decision, Taken) and decision.proof is not None
        assert decision.proof.quote == (change if change in selected else selected[0])
        before = made.record()
        retry = made.run(capsys, *log, "--what", what, "--chose", chose.upper())
        assert retry["ok"] and made.record() == before, retry
        assert retry["result"]["id"] == decision.id
    task = made.record().task
    careful = marked or "careful" in map(str.lower, expected)
    assert bool(task.owner_careful) == careful
    assert len(task.decisions) == len(expected)
    wrong = "Not careful" if careful else "Careful"
    code = "owner-word-reply"
    invalid_picks: tuple[str, ...] = (wrong, "Yes", "careful until its merge")
    if selected and not expected:
        code = "owner-word-ambiguous"
        invalid_picks = ("not careful", "careful")
    for invalid in invalid_picks:
        refused = made.run(capsys, *log, "--what", SETTINGS[0], "--chose", invalid)
        assert refused.get("refusal", {}).get("code") == code, refused
    assert made.record().task.decisions == task.decisions


@pytest.mark.parametrize(
    "pick, note, words, accepted",
    (
        ("Yes", None, "Drop the column.", False),
        ("No", None, "Drop the column.", False),
        ("No", None, "No, with no note", True),
        ("Yes", "Drop the column.", "Drop the column.", True),
    ),
)
def test_his_no_to_the_criteria_records_only_the_words_his_inbox_reply_gives(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    pick: str,
    note: str | None,
    words: str,
    *,
    accepted: bool,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=False, text=FULL)
    ask = world.past_criteria_ask(
        made.checkout, made.inbox, world.criteria_named(made.checkout)
    )
    receipt = ask.receipt
    assert receipt is not None and ask.criteria is not None
    made.inbox.clock = receipt.at
    change = (
        "criteria",
        "change",
        SLUG,
        "--typed",
        "--words",
        words,
        "--question",
        ask.criteria.question,
        "--source",
        "inbox",
        "--reply",
    )
    answer = ThreadAnswer(selected=(pick,), note=note)
    reply = made.inbox.owner_answers(
        receipt.thread_id, {f"{receipt.message_id}/q-1": answer}, pick
    )
    said = made.run(capsys, *change, reply)
    assert said["ok"] is accepted, said
    if accepted:
        recorded_no = made.record().task.questions[-1].answer
        assert recorded_no is not None and recorded_no.note == words
    else:
        assert said["refusal"]["code"] == "owner-word-reply", said
        assert words not in made.raw()


GROUP = "Group results by status."
GROUP_VARIANT = "group results BY status!"
WITHDRAW = "Remove the padding requirement."
RESULTS = """## Acceptance criteria

Size: full, because the search results have a new layout.

1. A result has 14 px of padding above and below it.
"""


def assert_ambiguous(
    made: Shaped,
    capsys: pytest.CaptureFixture[str],
    change: tuple[str, ...],
    *quotes: str,
) -> None:
    record = world.folder_of(made.checkout) / tasks.RECORD
    before = record.read_bytes()
    for quote in quotes:
        refused = made.run(capsys, *change, "--words", quote)
        assert refused["ok"] is False, refused
        assert refused["refusal"]["code"] == "owner-word-ambiguous"
        assert record.read_bytes() == before


@pytest.mark.parametrize("bound", [True, False])
@pytest.mark.parametrize(
    ("extra", "repeat"),
    [
        ("", None),
        ("", GROUP),
        ("", GROUP_VARIANT),
        (" Show counts.", f"{GROUP} Show counts."),
    ],
)
def test_his_typed_no_keeps_the_message_beside_the_proof_after_restart(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    extra: str,
    repeat: str | None,
    *,
    bound: bool,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    ask = world.ask_of(made.checkout)
    assert ask.criteria is not None
    change = ("criteria", "change", SLUG, "--typed")
    if bound:
        change += ("--question", ask.criteria.question, "--source", "typed")
    correction = f"{GROUP} {WITHDRAW}{extra}"
    message = correction if bound else f"{correction}\nWhat time is it?"
    made.talk.typed(BEFORE, f"{GROUP} Keep the padding requirement.")
    made.talk.typed(AFTER, message)
    made.talk.typed(AFTER, "Where is the build log?")
    if repeat:
        made.talk.typed(NOW, repeat)
    refused = made.run(capsys, *change, "--words", message)
    assert refused["refusal"]["code"] == "owner-word-typed"
    proof = GROUP
    if repeat == GROUP_VARIANT:
        assert_ambiguous(made, capsys, change, GROUP, GROUP_VARIANT)
        # The withdrawal identifies one message even when the quote differs in case and end mark.
        proof = "remove the padding requirement!"
    elif repeat == GROUP:
        assert_ambiguous(made, capsys, change, GROUP)
        proof = WITHDRAW
    elif extra:
        assert_ambiguous(made, capsys, change, GROUP, extra.strip())
        proof = WITHDRAW
    assert made.run(capsys, *change, "--words", proof)["ok"]
    answer = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert answer["note"] == proof
    assert answer.get("context") == message
    made.talk.typed(NOW, f"{GROUP} Keep 14 px.")
    retry = made.run(capsys, *change, "--words", GROUP)
    assert retry["result"]["recorded"] is False
    assert retry["result"]["answer"]["context"] == message
    written = made.record().task.questions[-1].answer
    assert written is not None
    old = {
        "option": "no",
        "label": "No",
        "source": "session",
        "came": "typed",
        "at": answer["at"],
        "note": proof,
    }
    before = before_form(Answer, "context")
    assert (
        as_json(msgspec.json.decode(msgspec.json.encode(written), type=before)) == old
    )
    assert as_json(msgspec.json.decode(msgspec.json.encode(old), type=Answer)) == old

    draft = tmp_path / "criteria-change.md"
    draft.write_text(
        RESULTS.replace(
            "A result has 14 px of padding above and below it.", GROUP + extra
        )
    )
    changed = made.run(
        capsys, "criteria", "change", SLUG, "--file", str(draft), "--words", correction
    )
    assert changed["result"]["words"] == correction
    assert "board_answer" not in made.run(capsys, "task", "show", SLUG)["result"]


PADDING = "Use 14 px."
REVISED = f"{PADDING} Make that 18 px instead."


@pytest.mark.parametrize(
    ("first", "second", "clarification"),
    [
        (REVISED, PADDING, "Set the padding to 14 px."),
        (PADDING, REVISED, "Set the padding to 18 px."),
        (REVISED, REVISED, None),
    ],
)
def test_a_repeated_quote_proves_only_identical_complete_messages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    first: str,
    second: str,
    clarification: str | None,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    made.talk.typed(AFTER, first)
    made.talk.typed(NOW, second)
    change = ("criteria", "change", SLUG, "--typed")
    if clarification:
        assert_ambiguous(made, capsys, change, PADDING)
        made.talk.typed(NOW, clarification)
    proof = clarification or PADDING
    said = made.run(capsys, *change, "--words", proof)
    assert said["result"]["recorded"] is True
    answer = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert answer["note"] == proof
    assert answer["context"] == (clarification or REVISED)


def test_a_shared_sentence_cannot_choose_between_different_corrections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    correction = f"{GROUP} {WITHDRAW}"
    made.talk.typed(AFTER, correction)
    made.talk.typed(NOW, f"{GROUP} Keep 14 px.")
    change = ("criteria", "change", SLUG, "--typed", "--words")
    before = made.raw()
    refused = made.run(capsys, *change, GROUP)
    assert refused["ok"] is False, refused
    assert refused["refusal"]["code"] == "owner-word-ambiguous"
    assert made.raw() == before

    made.talk.typed(NOW, "Use the correction that removes the requirement.")
    assert made.run(capsys, *change, WITHDRAW)["ok"]
    answer = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert answer["note"] == WITHDRAW
    assert answer["context"] == correction


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ('Use the hint "Search. Filter. Select."', 'Use the hint "Search. Select."'),
        ("Use the hint `Search. Select.`", "Use the hint `Search. Filter. Select.`"),
        ("Use the hint:\nSearch\nFilter\nSelect", "Use the hint:\nSearch\nSelect"),
    ],
)
def test_a_shared_proof_cannot_choose_between_edits_to_literal_text(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    first: str,
    second: str,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    made.talk.typed(AFTER, f"{GROUP} {first}")
    made.talk.typed(NOW, f"{GROUP} {second}")
    change = ("criteria", "change", SLUG, "--typed", "--words")
    before = made.raw()
    refused = made.run(capsys, *change, GROUP)
    assert refused["ok"] is False, refused
    assert refused["refusal"]["code"] == "owner-word-ambiguous"
    assert made.raw() == before

    clarification = 'Group by status and use the hint "Search then Select".'
    made.talk.typed(NOW, clarification)
    assert made.run(capsys, *change, clarification)["ok"]
    answer = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert answer["context"] == clarification


SAVE = 'Label the button "SAVE".'


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (f"{SAVE} {WITHDRAW}", 'Label the button "Save".'),
        (SAVE, 'Label the button "SAVE"?'),
        (SAVE, 'Label  the button "SAVE".'),
        (f"{SAVE} {WITHDRAW}", f"{SAVE}  {WITHDRAW}"),
        (f"{SAVE} {SAVE} {WITHDRAW}", f'{SAVE} Label the button "Save".'),
    ],
)
def test_a_folded_proof_cannot_choose_the_owners_correction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    first: str,
    second: str,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    made.talk.typed(AFTER, first)
    made.talk.typed(NOW, second)
    ask = world.ask_of(made.checkout)
    assert ask.criteria is not None
    change = (
        *("criteria", "change", SLUG, "--typed"),
        *("--question", ask.criteria.question, "--source", "typed", "--words"),
    )
    before = made.raw()
    refused = made.run(capsys, *change, SAVE)
    assert refused["ok"] is False, refused
    assert refused["refusal"]["code"] == "owner-word-ambiguous"
    assert made.raw() == before

    correction = 'Use the label "Save" and remove the padding requirement.'
    made.talk.typed(NOW, correction)
    assert made.run(capsys, *change, correction.lower().rstrip("."))["ok"]
    retry = made.run(capsys, *change, SAVE)
    assert retry["result"]["recorded"] is False
    answer = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert answer["context"] == correction


def test_an_exact_repeat_keeps_the_literal_label_through_the_rewrite(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    label = 'Use the label "Save  now".'
    correction = f"{label} {WITHDRAW} {label}"
    made.talk.typed(AFTER, correction)
    made.talk.typed(NOW, f"{label} {label}")
    change = ("criteria", "change", SLUG, "--typed")
    assert_ambiguous(made, capsys, change, label)
    said = made.run(capsys, *change, "--words", WITHDRAW)
    assert said["ok"], said
    assert said["result"]["answer"]["note"] == WITHDRAW
    assert said["result"]["answer"]["context"] == correction
    draft = tmp_path / "criteria-change.md"
    draft.write_text(
        RESULTS.replace("A result has 14 px of padding above and below it.", label)
    )
    changed = made.run(
        capsys, "criteria", "change", SLUG, "--file", str(draft), "--words", correction
    )
    assert changed["result"]["words"] == correction
    pairs = made.run(capsys, "criteria", "change", SLUG, "--pairs")
    assert pairs["result"]["words"] == correction


@pytest.mark.parametrize("quote", [GROUP, WITHDRAW])
def test_his_inbox_no_keeps_the_note_and_body_of_only_the_matching_reply(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    quote: str,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=False, text=RESULTS)
    ask = world.past_criteria_ask(
        made.checkout, made.inbox, world.criteria_named(made.checkout)
    )
    receipt = ask.receipt
    assert receipt is not None and ask.criteria is not None
    made.inbox.clock = receipt.at
    answer = ThreadAnswer(selected=("No",), note=GROUP)
    reply = made.inbox.owner_answers(
        receipt.thread_id,
        {f"{receipt.message_id}/q-1": answer},
        "## Answers to your questions\n\n### Another question\nAnswer: Keep the log.\n\n"
        f"---\nAnswered 2 questions.\n\n{WITHDRAW}",
    )
    made.inbox.owner_reply(receipt.thread_id, "Where is the build log?")
    change = (
        "criteria",
        "change",
        SLUG,
        "--typed",
        "--question",
        ask.criteria.question,
        "--source",
        "inbox",
        "--reply",
        reply,
        "--words",
    )
    refused = made.run(capsys, *change, f"{GROUP} {WITHDRAW}")
    assert refused["refusal"]["code"] == "owner-word-reply"
    assert made.run(capsys, *change, quote)["ok"]
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["note"] == quote
    assert pending.get("context") == f"{GROUP}\n\n{WITHDRAW}"


@pytest.mark.parametrize(
    ("moved", "note"), [(False, GROUP), (True, GROUP), (False, None)]
)
def test_a_separate_withdrawal_survives_the_inbox_no(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    moved: bool,
    note: str | None,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=moved, text=RESULTS)
    if moved:
        ask = test_moved_session.moved_now(made.checkout, made.inbox)
    else:
        ask = world.past_criteria_ask(
            made.checkout, made.inbox, world.criteria_named(made.checkout)
        )
    receipt = ask.receipt
    assert receipt is not None and ask.criteria is not None
    made.inbox.clock = receipt.at
    thread = receipt.thread_id
    withdrawal = "Remove the 14 px padding requirement."
    first = made.inbox.owner_reply(thread, withdrawal)
    proof = made.inbox.owner_answers(
        thread,
        {f"{receipt.message_id}/q-1": ThreadAnswer(selected=("No",), note=note)},
        "",
    )
    took = made.run(capsys, "ask", "took", SLUG, "--inbox", proof)
    expected = {withdrawal, note} if note else {withdrawal}
    assert {one["words"] for one in took["result"]["notes"]} == expected
    change = (
        *("criteria", "change", SLUG, "--typed"),
        *("--question", ask.criteria.question, "--source", "inbox", "--reply"),
    )
    for reply, quote in ((first, withdrawal), (proof, withdrawal)):
        refused = made.run(capsys, *change, reply, "--words", quote)
        assert refused["refusal"]["code"] == "owner-word-reply"
    given = (*change, proof, "--words", note or "No")
    saved = made.run(capsys, *given)
    assert saved["result"]["recorded"] is True
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["note"] == pending["context"] == (note or "No")
    assert pending.get("other_notes") == {"before": [withdrawal]}
    made.inbox.owner_reply(thread, "Keep 14 px.")
    retry = made.run(capsys, *given)
    assert retry["result"]["recorded"] is False
    assert retry["result"]["answer"]["other_notes"] == pending["other_notes"]
    assert made.record().task.criteria.approvals == ()

    written = made.record().task.questions[-1].answer
    assert written is not None
    old = as_json(written)
    del old["other_notes"]
    before = before_form(Answer, "other_notes")
    assert (
        as_json(msgspec.json.decode(msgspec.json.encode(written), type=before)) == old
    )
    assert as_json(msgspec.json.decode(msgspec.json.encode(old), type=Answer)) == old


def test_a_moved_question_keeps_each_reply_apart_from_the_other_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=False, text=RESULTS)
    earlier = made.inbox.send(
        Message(thread=SLUG, body=MERGE_QUESTION, idempotency_key="earlier")
    )
    made.inbox.owner_reply(earlier.thread_id, "Use inline labels.")
    test_moved_session.asked(made.checkout, made.inbox, tmp_path, world.LINE_ASK)
    put_at(
        monkeypatch,
        ASKED,
        lambda: world.put_criteria(made.checkout, SLUG, world.SESSION, made.inbox),
    )
    ask = test_moved_session.moved_now(made.checkout, made.inbox)
    receipt = ask.receipt
    assert receipt is not None and ask.criteria is not None
    made.inbox.clock = receipt.at
    thread = receipt.thread_id
    sibling, criteria = ask.questions
    assert criteria.prompt.startswith("Approve")
    made.inbox.owner_reply(thread, "Use 20 px.", reply_to=earlier.message_id)
    first = made.inbox.owner_reply(thread, PADDING, reply_to=receipt.message_id)
    made.inbox.owner_reply(thread, "Show counts.", reply_to=first)
    proof = made.inbox.owner_answers(
        thread,
        {
            f"{receipt.message_id}/{criteria.key}": ThreadAnswer(
                selected=("No",), note=GROUP
            )
        },
        "Use headings.",
    )
    other = made.inbox.owner_answers(
        thread,
        {
            f"{receipt.message_id}/{sibling.key}": ThreadAnswer(
                selected=("No",), note="Keep the cell."
            )
        },
        "## Answers to your questions\n\n### Cell\nAnswer: No\nNote: Keep the cell.",
    )
    made.inbox.owner_reply(thread, WITHDRAW)
    made.inbox.owner_reply(thread, "Where is the build log?")
    took = made.run(capsys, "ask", "took", SLUG, "--inbox", proof)
    assert took["result"]["criteria"]["reading"] == "note"
    change = ("criteria", "change", SLUG, "--typed", "--source", "inbox", "--question")
    refused = made.run(
        capsys,
        *change,
        ask.criteria.question,
        "--reply",
        other,
        "--words",
        "Keep the cell.",
    )
    assert refused["refusal"]["code"] == "owner-word-reply"
    given = ("--reply", proof, "--words", GROUP)
    stale = made.run(capsys, *change, "older", *given)
    assert stale["refusal"]["code"] == "older-text"
    said = made.run(capsys, *change, ask.criteria.question, *given)
    assert said["ok"], said
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["context"] == f"{GROUP}\n\nUse headings."
    assert pending.get("other_notes") == {
        "before": [PADDING, "Show counts."],
        "after": [WITHDRAW, "Where is the build log?"],
    }


@pytest.mark.parametrize("proof", [GROUP, WITHDRAW])
def test_a_typed_proof_alone_cannot_settle_separate_messages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    proof: str,
) -> None:
    for split in (True, False):
        made = criteria_wait(
            tmp_path / str(split), monkeypatch, asked=True, text=RESULTS
        )
        made.talk.typed(BEFORE, "Keep 14 px.")
        if split:
            made.talk.typed(AFTER, GROUP)
            made.talk.typed(AFTER, "Where is the build log?")
            made.talk.typed(NOW, WITHDRAW)
        else:
            made.talk.typed(AFTER, proof)
        change = ("criteria", "change", SLUG, "--typed", "--words", proof)
        assert made.run(capsys, *change)["result"]["recorded"] is True
        pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
        assert pending["context"] == proof
        assert "Where is the build log?" not in made.raw()
        assert pending.get("other_notes") == (None if split else {})


@pytest.mark.parametrize("moved", [False, True])
@pytest.mark.parametrize("proof", ["typed", "inbox", None])
def test_a_no_needs_both_sources_after_a_restart(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    proof: str | None,
    *,
    moved: bool,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=moved, text=RESULTS)
    if moved:
        ask = put_at(
            monkeypatch,
            AFTER,
            lambda: test_moved_session.moved_now(made.checkout, made.inbox),
        )
    else:
        ask = put_at(
            monkeypatch,
            ASKED,
            lambda: world.past_criteria_ask(
                made.checkout, made.inbox, world.criteria_named(made.checkout)
            ),
        )
    receipt = ask.receipt
    assert receipt is not None and ask.criteria is not None
    made.inbox.clock = AFTER
    change = ("criteria", "change", SLUG, "--typed", "--words", GROUP)
    if proof:
        change += ("--question", ask.criteria.question, "--source", proof)
    if proof != "inbox":
        made.inbox.owner_reply(receipt.thread_id, WITHDRAW)
        made.talk.typed(NOW, GROUP)
    else:
        # A move must not cut off his first correction in the session.
        made.talk.typed(ASKED + timedelta(minutes=1), PADDING)
        made.talk.typed(AFTER, "Where is the build log?")
        reply = made.inbox.owner_answers(
            receipt.thread_id,
            {f"{receipt.message_id}/q-1": ThreadAnswer(selected=("No",), note=GROUP)},
            "Use 18 px.",
        )
        change += ("--reply", reply)
    saved = made.run(capsys, *change)
    assert saved["result"]["recorded"] is True
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["note"] == GROUP
    assert pending["context"] == (
        f"{GROUP}\n\nUse 18 px." if proof == "inbox" else GROUP
    )
    assert "Where is the build log?" not in made.raw()
    expected = {"typed_since": msgspec.to_builtins(ASKED), "inbox": [ask.id]}
    assert pending.get("recover") == expected
    assert saved["result"]["answer"]["recover"] == expected
    made.inbox.owner_reply(receipt.thread_id, "Use 20 px.")
    retry = made.run(capsys, *change)["result"]
    assert retry["recorded"] is False
    assert retry["answer"] == pending
    assert not made.record().task.criteria.approvals

    old = msgspec.json.decode(made.raw())
    answer = old["task"]["questions"][-1]["answer"]
    for key in ("came", "context", "other_notes"):
        answer.pop(key, None)
    restored = shown_answer.pending(msgspec.convert(old, Record))
    assert restored is not None
    assert as_json(restored.recover) == expected


def noted_pages(made: Shaped, monkeypatch: pytest.MonkeyPatch) -> str:
    """Two page reviews of the same question, the second with his withdrawal."""
    ask = world.ask_of(made.checkout)
    for number, words in enumerate((PADDING, WITHDRAW), start=1):
        world.opened(made.checkout, ask, number=number)
        page = PageEnd(ask=ask.id, page=number, end=Annotated(feedback=words))
        end = partial(
            page_took.criteria_ended,
            (made.state, SLUG),
            page,
            PageAnswer(notes=(words,)),
        )
        put_at(monkeypatch, ASKED + timedelta(minutes=number), end)
    return ask.id


@pytest.mark.parametrize("proof", ["typed", "page"])
def test_a_page_and_the_session_both_count_for_the_same_no(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    proof: str,
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    ask = world.ask_of(made.checkout)
    assert ask.criteria is not None
    made.inbox.inbox_runs = False
    made.talk.typed(AFTER, GROUP)
    noted_pages(made, monkeypatch)
    quote = GROUP if proof == "typed" else WITHDRAW
    change = (
        *("criteria", "change", SLUG, "--typed", "--words", quote),
        *("--question", ask.criteria.question, "--source", proof),
    )
    saved = made.run(capsys, *change)
    assert saved["ok"], saved
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["note"] == quote
    assert pending.get("recover") == {
        "typed_since": msgspec.to_builtins(ASKED),
        "pages": [ask.id],
    }
    assert saved["result"]["answer"]["recover"] == pending["recover"]


def test_a_bare_inbox_no_still_needs_the_page_and_typed_corrections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    original = noted_pages(made, monkeypatch)
    made.talk.typed(AFTER, GROUP)
    ask = test_moved_session.moved_now(made.checkout, made.inbox)
    receipt = ask.receipt
    assert receipt is not None
    reply = made.inbox.owner_answers(
        receipt.thread_id,
        {f"{receipt.message_id}/q-1": ThreadAnswer(selected=("No",))},
        "",
    )
    took = made.run(capsys, "ask", "took", SLUG, "--inbox", reply)
    assert took["result"]["criteria"]["reading"] == "no"
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert "context" not in pending
    assert pending.get("recover") == {
        "typed_since": msgspec.to_builtins(ASKED),
        "inbox": [ask.id],
        "pages": [original],
    }


def test_an_old_draft_cannot_resume_over_a_new_no(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = criteria_wait(tmp_path, monkeypatch, asked=True, text=RESULTS)
    made.talk.typed(AFTER, GROUP)
    change = ("criteria", "change", SLUG)
    assert made.run(capsys, *change, "--typed", "--words", GROUP)["ok"]
    draft = tmp_path / "criteria-change.md"
    draft.write_text(RESULTS.rstrip() + f" {GROUP}\n")
    submit = (*change, "--file", str(draft), "--words")
    assert made.run(capsys, *submit, GROUP)["ok"]
    assert made.run(capsys, *submit, GROUP)["result"]["resumed"]
    world.put_criteria(made.checkout, SLUG, made.talk.claude, made.inbox)
    ask = world.ask_of(made.checkout)
    made.talk.typed(ask.asked + timedelta(minutes=1), WITHDRAW)
    saved = put_at(
        monkeypatch,
        ask.asked + timedelta(minutes=2),
        partial(made.run, capsys, *change, "--typed", "--words", WITHDRAW),
    )
    assert saved["ok"], saved
    stale = made.run(capsys, *submit, WITHDRAW)
    assert stale.get("refusal", {}).get("code") == "unchanged", stale
    pending = made.run(capsys, "task", "show", SLUG)["result"]["board_answer"]
    assert pending["note"] == WITHDRAW
    assert pending["recover"] == {"typed_since": msgspec.to_builtins(ask.asked)}
    draft.write_text(
        RESULTS.replace("A result has 14 px of padding above and below it.", GROUP)
    )
    changed = made.run(capsys, *submit, WITHDRAW)["result"]
    assert changed["words"] == WITHDRAW
    assert "board_answer" not in made.run(capsys, "task", "show", SLUG)["result"]


HIS_WORDS = "only when the note is empty"


def test_criterion_9_lems_line_for_his_own_words_on_a_page_takes_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = shaped(tmp_path, monkeypatch)
    world.task(made.checkout)
    launched(made)
    fake = pages.pages()
    mac = pages.mac_of(fake, pages.tree(), tmp_path)
    world.session_page(
        made.checkout, world.ask_file(tmp_path / "drafts", world.TWO_ASK)
    )
    ask = world.ask_of(made.checkout)
    fake.annotate_ends["page"] = Annotated(
        feedback=world.feedback(
            world.answer(1, FORM, "Answer: A (your recommendation)"),
            world.answer(2, CELL, f"Answer: Other: {HIS_WORDS}"),
        )
    )
    paged = pages.shown(made.checkout, ask.id, mac)
    assert paged.took is not None
    (told,) = paged.took.unread
    line = told[told.index("lem ask took") :]
    words = shlex.split(line)[1:]
    # His words from the page with no proof of his word: they are in no turn he typed in the
    # session, so Lem refuses them and records no answer.
    bare = words[: words.index("--question") + 2]
    said = made.run(capsys, *bare)
    assert (said["code"], said["ok"]) == (1, False), (bare, said)
    assert world.ask_of(made.checkout).questions[1].answer is None
    said = made.run(capsys, *words)
    assert said["ok"] is True, (line, said)
    answer = world.ask_of(made.checkout).questions[1].answer
    assert answer is not None
    assert answer.words == HIS_WORDS


CAREFUL = "Careful."


def ran(
    capsys: pytest.CaptureFixture[str], checkout: Path, *argv: str
) -> tuple[int, str | None]:
    """The exit code of `lem --repo CHECKOUT ARGV` in this process, and the code of its
    refusal; None when it refused nothing."""
    code = lazy.main(["--repo", str(checkout), *argv])
    out = capsys.readouterr().out
    refusal = json.loads(out).get("refusal") if out else None
    return code, refusal["code"] if isinstance(refusal, dict) else None


def test_an_interview_decision_logged_with_task_session_needs_the_session_of_its_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """`docs/plans/2026-12-17-codex-here-interview.md`, task 2: `lem decisions log --by owner
    --task-session` logs a decision of the interview, which only the session that holds the
    task proves. His "Careful." typed in a session of no task proves no such decision, and none
    is logged; the same words prove a decision of the open logged with no switch, as today; and
    in the session that holds the task they prove the decision of the interview."""
    from lem.records.decisions import Taken

    made = shaped(tmp_path, monkeypatch)
    world.task(made.checkout)
    monkeypatch.delenv("LEM_TASK")
    made.talk.marked(BEFORE - timedelta(minutes=30), "startup", None)
    made.talk.typed(AFTER, CAREFUL)
    interview = (
        *("decisions", "log", SLUG, "--by", "owner", "--typed", CAREFUL),
        *("--what", "whether the task is careful", "--chose", "careful"),
        *("--why", "his answer to the interview", "--task-session"),
    )
    opening = (
        *("decisions", "log", SLUG, "--by", "owner", "--typed", CAREFUL),
        *("--what", "where the shape runs", "--chose", "here", "--why", "his answer"),
    )
    found = {
        "the interview's, from a session of no task": ran(
            capsys, made.checkout, *interview
        ),
        "the open's, from a session of no task": ran(capsys, made.checkout, *opening),
    }
    monkeypatch.setenv("LEM_TASK", SLUG)
    found["the interview's, from the task's session"] = ran(
        capsys, made.checkout, *interview
    )
    assert found == {
        "the interview's, from a session of no task": (1, "owner-word-no-task"),
        "the open's, from a session of no task": (0, None),
        "the interview's, from the task's session": (0, None),
    }
    taken = [one for one in made.record().task.decisions if isinstance(one, Taken)]
    assert [one.what for one in taken] == [
        "where the shape runs",
        "whether the task is careful",
    ]
