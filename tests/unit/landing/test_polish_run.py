"""The polish pass's run of the criteria at `lem land polish SLUG --done` (`polish_run.run_of`),
criterion 4 of `docs/plans/2026-12-12-build-checks-only-what-changed.md`: a pass with commits
whose criteria name a test waits at the gate, runs the check in its place and frees the place; a
pass whose criteria name none still runs the check, and passes no gate. The gate, the check and
its judgement by kind are faked: the case reads the order of their calls."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

from fakes.records import MOMENT, record
from lem.app.landing import (
    checks_again,
    checks_criteria,
    checks_gate,
    frame,
    polish_run,
)
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion, CriterionTest
from lem.records.red import Inputs, Red
from unit.landing.worlds import BASE, TIP

if TYPE_CHECKING:
    import pytest

    from lem.records.landing.start import PassRun

TESTED = Criterion(
    number=1,
    text="The notes export.",
    tests=(CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",)),),
)
UNTESTED = Criterion(number=1, text="The notes export.", no_test="a layout, no topic")
RAN = Red(ok=True, at=MOMENT, digest="d", inputs=Inputs(tip=TIP, base=BASE))


def calls_of(
    monkeypatch: pytest.MonkeyPatch, criterion: Criterion
) -> tuple[list[str], PassRun | None]:
    """The calls of the gate and of the check, in order, at the end of a pass with one commit
    whose one criterion is `criterion`, and the run the pass keeps."""
    calls: list[str] = []

    def passed(gate: checks_gate.Gate) -> bool:
        calls.append("passed")
        return False

    def ran(*given: object) -> Red:
        calls.append("red")
        return RAN

    monkeypatch.setattr(checks_gate.Gate, "passed", passed)
    monkeypatch.setattr(checks_gate.Gate, "freed", lambda gate: calls.append("freed"))
    monkeypatch.setattr(checks_criteria, "red", ran)
    monkeypatch.setattr(checks_again, "at_done", lambda *given: None)
    made = record("export-notes", criteria=Criteria(criteria=(criterion,)))
    context = frame.Context(ports=Mock(), workspace=Mock(), record=made, world=Mock())
    return calls, polish_run.run_of(context, 1, BASE)


def test_the_pass_waits_for_a_place_only_when_a_criterion_names_a_test(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    untested, kept = calls_of(monkeypatch, UNTESTED)
    tested, _ = calls_of(monkeypatch, TESTED)
    assert {"no test": untested, "a test": tested} == {
        "no test": ["red"],
        "a test": ["passed", "red", "freed"],
    }
    assert kept is not None
    assert (kept.outcome, kept.tip) == ("passed", TIP)
