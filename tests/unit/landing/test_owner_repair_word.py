"""`lem land repair`, the owner's repair at the merge call in his name (criteria 1, 2 and 5 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, tasks 2 and 3), run in this
process through the command's own tree, as the task's session runs it.

The task is the plain landing's open one (`unit.landing.owner_word`): proposed at 10:00, and the
merge agent's read of the proposed tip calls the owner at 10:10. His word after that call starts
one builder of his repair, whose job is his own words; a word from before it, and a Repair pick
with no note, start none (the pick asks him what to repair). When that builder commits nothing,
`--none` ends the repair with its reason, and the merge question of the tip goes to him again
with that reason. On the code before the change the command does not exist: each case fails on
its exit code, but the case of criterion 5, which fails on his merge question with no reason in
it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.addons.inbox import body
from lem.addons.inbox.source import RowFacts
from lem.app.landing.pull_identity import seen
from lem.app.owner.said import where_of
from lem.board.views import where
from lem.board.views.world import Seen
from lem.cli import lazy
from lem.model.owner import merges
from lem.model.owner.looks import Look, MergeBasis
from lem.records.landing.record import Landing
from unit.landing.merges import facing, opened
from unit.landing.owner_word import (
    SLUG,
    Shop,
    lem,
    minutes,
    owner_merge,
    seen_as,
    shop,
)
from unit.landing.test_owner_word_proof import in_session, inbox_of, picked
from unit.landing.worlds import BASE, PULL, READ, TIP, TREE

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.model.landing.world import World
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


def called(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Shop:
    """The open task whose merge agent's read calls the owner on the proposed tip."""
    return shop(tmp_path, monkeypatch, opened(reads=(CALL,)))


def repair(
    capsys: pytest.CaptureFixture[str], made: Shop, *words: str
) -> tuple[int, dict[str, object]]:
    """`lem land repair SLUG WORDS` in this process: its exit code and its envelope (none
    when the command printed nothing)."""
    import json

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
    code, said = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    assert code == 1, said
    assert len(repairs_of(made)) == 1
    assert builders(made.record()) == [(JOB, True)]


def test_criterion_2_a_word_from_before_the_merge_call_starts_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """His sentence typed after the proposal but before the merge agent's read called him is
    refused, and no repair and no builder is on record."""
    made = called(tmp_path, monkeypatch)
    talk = in_session(made, monkeypatch, SLUG)
    talk.typed(minutes(5), MESSAGE)
    code, said = repair(capsys, made, "--tip", TIP, "--typed", SENTENCE)
    assert code == 1, said
    refusal = said.get("refusal")
    assert isinstance(refusal, dict), said
    assert refusal.get("code") == "owner-word-typed", said
    assert repairs_of(made) == ()
    assert builders(made.record()) == []


def test_criterion_2_a_repair_pick_with_no_note_starts_no_builder_and_asks_what(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """His Repair pick on the merge question with no note writes his repair with no words and
    starts no builder; the one wait of the task for him is then the question of what to
    repair, which the line of a bare `/lem` and the board place in the task's thread of his
    Inbox, and no merge of the tip waits for him."""
    made = called(tmp_path, monkeypatch)
    fake = inbox_of(made, monkeypatch)
    reply = picked(fake, SLUG, "Repair")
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
