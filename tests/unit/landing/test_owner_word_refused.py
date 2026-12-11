"""A merge in the owner's name, and his answer to the review's stop, with no proof of his word
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2; criteria 1, 6 and
10), each run with today's words: `lem land merge SLUG --by owner --tip TIP --message M` merges
nothing, keeps no approval of his and leaves the pull request open, and so does `--via server`
with no `--standing`; `lem land answer SLUG --round 3 merge` keeps no answer and leaves the stop
on the task; each refusal names both proofs, `--typed` and `--reply`. A merge by Lem's own rule,
the merge agent's, needs no proof, and the merged pull request and its one commit name that
rule."""

from typing import TYPE_CHECKING

from lem.app import wiring
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing import test_stop_merge as stop
from unit.landing.merges import SUBJECT
from unit.landing.owner_word import BODY, SLUG, lem, owner_merge, proofs_named, shop

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_criterion_1_his_merge_with_no_proof_of_his_word_merges_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = shop(tmp_path, monkeypatch)
    for words in (owner_merge(), owner_merge("--via", "server")):
        proofs_named(lem(capsys, made.checkout, *words))
        assert made.forge.merge_calls == []
        assert made.pull().state == "open"
        landing = made.record().landing or Landing()
        assert (landing.intent, landing.merged, landing.standing) == (None, None, None)


def test_criterion_6_his_merge_anyway_with_no_proof_keeps_no_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    git, made = stop.landed(tmp_path)
    stop.facing(monkeypatch, git)
    ports = stop.ports_of(git)
    monkeypatch.setattr(wiring, "bound", lambda place: ports)
    monkeypatch.chdir(tmp_path)
    words = ("land", "answer", stop.SLUG, "--round", "3", "merge")
    proofs_named(lem(capsys, made.space.checkout, *words))
    record = tasks.read(made.space.state, stop.SLUG)
    assert (record.landing or Landing()).answers == ()
    assert isinstance(record.task.hold, Blocked)
    assert git.branches[stop.BRANCH] == made.tip
    assert stop.BRANCH not in git.remote


def test_criterion_10_a_merge_by_lems_own_rule_needs_no_proof_and_names_its_rule(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    made = shop(tmp_path, monkeypatch)
    words = ("land", "merge", SLUG, "--by", "merger", "--message", SUBJECT)
    said = lem(capsys, made.checkout, *words)
    assert said["ok"] is True, said
    assert made.pull().state == "merged"
    assert len(made.calls) == 1
    added = [line for line in made.pull().body.splitlines() if line not in BODY]
    named = [line for line in added if "merge agent" in line]
    assert named, made.pull().body
    assert any(line in made.calls[0].body for line in named), made.calls[0].body
