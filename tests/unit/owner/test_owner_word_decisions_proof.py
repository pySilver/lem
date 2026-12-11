"""The proof of the owner's word on his decisions (`docs/plans/2026-12-11-owner-word-and-builder-
reach-held-in-code.md`, task 3; criteria 7 and 8): his decision on breaker 1 ends the stop only
with his words typed after it, and the decision keeps his whole message, which the pull
request's list of decisions shows; his yes to the criteria counts only when Lem asked him and
he typed it after the ask, and with no ask put it is refused whatever proof it gives. Red until
task 3 is built: `--typed` on these two commands is a flag the change adds."""

from typing import TYPE_CHECKING

from lem.model.landing import merge_decided
from lem.records.decisions import Taken
from lem.records.holds import BreakerHold
from unit.asks import world
from unit.owner.word_world import AFTER, BEFORE, SLUG, WHAT, criteria_wait, stopped

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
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
    assert message in made.raw()
    listed = merge_decided.block(task.decisions) or ""
    assert message in listed, listed


def test_criterion_8_his_yes_counts_only_after_lem_asked_him(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    unasked = criteria_wait(tmp_path / "unasked", monkeypatch, asked=False)
    unasked.talk.typed(AFTER, "yes")
    sheet = world.folder_of(unasked.checkout) / "criteria.md"
    approve = ("criteria", "approve", SLUG, "--file", str(sheet), "--typed", "yes")
    said = unasked.run(capsys, *approve)
    assert (said["code"], said["ok"]) == (1, False), said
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
