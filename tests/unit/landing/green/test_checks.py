"""The checks that hold, and the order of the steps: rows C009, C011, C012, C018 and C023 (its
rule; its read of the plan at the tip is a contract case) of the merged list of the new suite.
Each case reads the keys of what the code gives (a refusal's code, a step's name, a flag),
never its words."""

from typing import TYPE_CHECKING, NamedTuple

import pytest
from msgspec.structs import replace

from lem.app.landing import (
    checks_criteria,
    checks_judge,
    checks_output,
    checks_plan,
    checks_run,
    checks_verdict,
    frame,
    propose,
    step,
)
from lem.kernel.errors import Refusal
from lem.model.criteria import contract, plan
from lem.model.criteria.read import Sheet
from lem.model.decisions.changes import changes_of
from lem.model.landing import checks, filing, phases, review
from lem.model.landing.world import Due, Held
from lem.records.landing.checks import ChangeSize
from lem.records.landing.start import Started
from lem.records.red import Inputs, Red
from lem.records.work import Plan
from lem.store import tasks
from unit.landing.proposals import (
    TESTED,
    UNTESTED,
    approval,
    changed,
    full,
    small,
    with_landing,
)
from unit.landing.worlds import BASE, MOMENT, OTHER, RULES, TIP, world
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.approvals import Size
    from lem.records.criterion import Criterion
    from lem.records.record import Record


def checked(record: Record, **fields: object) -> Record:
    """The record with `fields` over its run of the checks."""
    landing = record.landing
    assert landing is not None
    assert landing.checked is not None
    return with_landing(record, checked=replace(landing.checked, **fields))


def with_criteria(record: Record, **fields: object) -> Record:
    """The record with `fields` over its criteria."""
    criteria = replace(record.task.criteria, **fields)
    return replace(record, task=replace(record.task, criteria=criteria))


# C009 and C018: whether a passed run of the checks covers the tip now (`checks.holds`).


class HoldCase(NamedTuple):
    """A record and the world now, and whether the checks are due again."""

    record: Record
    facing: World
    due: bool


CONFLICTING = with_landing(
    full(),
    started=Started(round=1, branch="b", base_ref="main", conflicting=True, at=MOMENT),
)
HOLDS = [
    pytest.param(HoldCase(full(), world(), due=False), id="c009-same-tip-and-inputs"),
    pytest.param(HoldCase(full(), world(tip=OTHER), due=True), id="c009-new-tip"),
    pytest.param(
        HoldCase(
            full(), world(rules=replace(RULES, commands=("make test",))), due=True
        ),
        id="c009-other-commands",
    ),
    pytest.param(
        HoldCase(full(), world(rules=replace(RULES, setup=("make deps",))), due=True),
        id="c009-other-setup",
    ),
    pytest.param(
        HoldCase(full(plan=Plan(path="docs/plans/p.md")), world(), due=True),
        id="c009-other-plan-path",
    ),
    pytest.param(
        HoldCase(checked(full(), outcome="stopped"), world(), due=True),
        id="c009-stopped-run",
    ),
    pytest.param(
        HoldCase(full(), world(base=OTHER), due=False),
        id="c009-moved-base-no-strict-rule",
    ),
    pytest.param(
        HoldCase(CONFLICTING, world(base=OTHER), due=True),
        id="c009-moved-base-conflicting-start",
    ),
    pytest.param(
        HoldCase(with_criteria(full(), digest="d2"), world(), due=True),
        id="c018-criteria-changed-since-the-run",
    ),
]


@pytest.mark.parametrize("case", HOLDS)
def test_checks_hold(case: HoldCase) -> None:
    held = checks.holds(case.record, case.facing)
    assert isinstance(held, Due) is case.due, held
    assert isinstance(held, Held) or held.step == checks.STEP


# C018 where it acts: the write of a run, and the take of a kept one.

PROOF = Red(ok=True, at=MOMENT, digest="d1", inputs=Inputs(tip=TIP, base=BASE))


class WriteCase(NamedTuple):
    """The record when the run began and the record now, and the refusal's code, or None for
    a run that is written."""

    ran: Record
    now: Record
    code: str | None


REFIGURED = replace(UNTESTED, text="The file has two lines.")
WRITES = [
    pytest.param(WriteCase(full(), full(), None), id="c018-criteria-the-same"),
    pytest.param(
        WriteCase(full(), with_criteria(full(), digest="d2"), "contract-moved"),
        id="c018-digest-changed",
    ),
    pytest.param(
        WriteCase(
            full(),
            with_criteria(full(), criteria=(TESTED, REFIGURED)),
            "contract-moved",
        ),
        id="c018-criterion-changed",
    ),
    pytest.param(
        WriteCase(
            full(),
            with_criteria(full(), approvals=(approval(), approval(number=2))),
            "contract-moved",
        ),
        id="c018-approved-again",
    ),
]


@pytest.mark.parametrize("case", WRITES)
def test_a_run_whose_criteria_changed_while_it_ran_is_not_written(
    case: WriteCase,
) -> None:
    try:
        written = checks_criteria.with_red(case.now, made=PROOF, ran=case.ran)
    except Refusal as refusal:
        code, red = refusal.code, None
    else:
        code, red = None, written.task.criteria.red
    assert code == case.code
    assert (red == PROOF) is (case.code is None)


class TakeCase(NamedTuple):
    """The kept run on record, the live inputs, and whether the checks take the run."""

    kept: Red
    live: Inputs
    taken: bool


TAKES = [
    pytest.param(
        TakeCase(PROOF, PROOF.inputs, taken=True), id="c018-same-inputs-and-digest"
    ),
    pytest.param(
        TakeCase(PROOF, replace(PROOF.inputs, tip=OTHER), taken=False),
        id="c018-other-tip",
    ),
    pytest.param(
        TakeCase(PROOF, replace(PROOF.inputs, setup=("make deps",)), taken=False),
        id="c018-other-setup",
    ),
    pytest.param(
        TakeCase(replace(PROOF, digest="d0"), PROOF.inputs, taken=False),
        id="c018-other-digest",
    ),
]


@pytest.mark.parametrize("case", TAKES)
def test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria(
    tmp_path: Path, case: TakeCase
) -> None:
    record = with_criteria(full(), red=case.kept)
    assert record.task.plan is None
    assert checks_plan.can_take(tmp_path, record, case.live) is case.taken


def test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    place = here_of(tmp_path)
    saved = tasks.create(place.where.state, with_criteria(full(), red=PROOF))
    context = frame.Context(
        ports=place.ports, workspace=place.where, world=world(), record=saved
    )
    early = (PROOF, TIP)
    judging = checks_verdict.Judgment(
        context=context, began=MOMENT, contract=contract.mark(saved.task), early=early
    )
    tasks.update(
        place.where.state,
        saved.task.slug,
        lambda before: with_criteria(before, digest="d2"),
        saved.revision,
    )
    proofs: list[object] = []

    def proof_run(*given: object) -> checks_judge.Found:
        proofs.append(given)
        return early

    monkeypatch.setattr(checks_judge, "tree_refusal", lambda *_: None)
    monkeypatch.setattr(checks_judge, "criteria_run", proof_run)
    monkeypatch.setattr(
        checks_judge, "size_of", lambda *_: ChangeSize(files=1, lines=1)
    )
    monkeypatch.setattr(checks_verdict, "merge_base", lambda *_: BASE)
    verdict = judging.judged(TIP)
    assert verdict.refusal is not None
    assert verdict.refusal.code == "contract-moved"
    assert verdict.run.outcome == "refused"
    assert verdict.run.criteria == ()
    assert proofs == []


# C011: a killed check or a nonzero exit does not pass.


@pytest.mark.parametrize(
    "command", ["exit 2", "kill -9 $$"], ids=["c011-exit-2", "c011-killed"]
)
def test_a_killed_check_or_a_nonzero_exit_does_not_pass(
    tmp_path: Path, command: str
) -> None:
    place = here_of(tmp_path)
    record = tasks.create(place.where.state, full())
    context = frame.Context(
        ports=place.ports, workspace=place.where, world=world(), record=record
    )
    ran = checks_output.ended([checks_run.SHELL, "-c", command], tmp_path, 1)
    outcome = checks_run.outcome_of(context, 1, command, ran)
    assert ran[0] != 0
    assert (outcome.exit, outcome.passed) == (ran[0], False)


# C012: `propose` makes no act while the checks are due.


def test_a_proposal_while_the_checks_are_due_is_refused_and_makes_no_act(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    place = here_of(tmp_path)
    record = tasks.create(place.where.state, with_landing(small(), checked=None))
    facing = world()
    assert phases.due(record, facing).step == checks.STEP
    assert isinstance(review.holds(record, facing), Held)
    assert isinstance(filing.holds(record, facing), Held)
    context = frame.Context(
        ports=place.ports, workspace=place.where, world=facing, record=record
    )
    monkeypatch.setattr(step, "opened", lambda *_, **__: context)
    acts: list[object] = []

    def act(given: frame.Context, **words: str) -> object:
        acts.append((given, words))
        raise Refusal("acted", "the act ran", "none")

    monkeypatch.setattr(propose, "act", act)
    with pytest.raises(Refusal) as refused:
        propose.run(tmp_path, record.task.slug, title="Fix", notes="notes.md")
    assert refused.value.code == "not-due"
    assert acts == []


# C023, the rule: a plan whose criteria are not the approved ones is refused.

RECORDED = full()
CHANGE = changed(1, "changed", 2, "two lines", was=UNTESTED.text, now=REFIGURED.text)
CHANGED = replace(RECORDED, task=replace(RECORDED.task, decisions=(CHANGE,)))


class PlanCase(NamedTuple):
    """The record, the plan's size and criteria, and the refusal's code, or None."""

    record: Record
    size: Size
    criteria: tuple[Criterion, ...]
    code: str | None


PLANS = [
    pytest.param(
        PlanCase(RECORDED, "full", (TESTED, UNTESTED), None), id="c023-the-approved"
    ),
    pytest.param(
        PlanCase(
            RECORDED,
            "full",
            (TESTED, replace(UNTESTED, text="The  file has one\nline.")),
            None,
        ),
        id="c023-other-spaces-only",
    ),
    pytest.param(
        PlanCase(RECORDED, "full", (TESTED, REFIGURED), plan.CODE), id="c023-reworded"
    ),
    pytest.param(PlanCase(RECORDED, "full", (TESTED,), plan.CODE), id="c023-dropped"),
    pytest.param(
        PlanCase(
            RECORDED, "full", (TESTED, UNTESTED, replace(UNTESTED, number=3)), plan.CODE
        ),
        id="c023-added",
    ),
    pytest.param(
        PlanCase(RECORDED, "full", (UNTESTED, TESTED), plan.CODE), id="c023-other-order"
    ),
    pytest.param(
        PlanCase(RECORDED, "small", (TESTED, UNTESTED), "track"), id="c023-other-size"
    ),
    pytest.param(
        PlanCase(CHANGED, "full", (TESTED, REFIGURED), None),
        id="c023-the-recorded-change",
    ),
    pytest.param(
        PlanCase(CHANGED, "full", (TESTED, UNTESTED), plan.CODE),
        id="c023-the-text-before-the-recorded-change",
    ),
]


@pytest.mark.parametrize("case", PLANS)
def test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused(
    case: PlanCase,
) -> None:
    sheet = Sheet(size=case.size, why="a word", criteria=case.criteria, digest="d1")
    changes = changes_of(case.record.task)
    refusal = plan.standing(sheet, changes, "p.md", case.record.task.slug, small=False)
    assert (refusal.code if refusal else None) == case.code
