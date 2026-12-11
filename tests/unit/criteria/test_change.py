"""A change of the criteria after their approval, one case for each input of its rules (C101 and
C105 of the merged list of 2026-12-08, part 2, key `criteria-change`).

Each case gives what the record holds after the change: the refusal's code, or `taken`, and the
criteria as they stand, compared with the texts the record itself holds."""

from functools import partial
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.app.asks import took_typed
from lem.app.asks.change_put import Asking
from lem.app.asks.took_out import Typed
from lem.app.criteria import approve, change
from lem.app.decisions import criterion, listing
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, waits
from lem.model.decisions.criterion import Asked
from lem.records.decisions import CriterionChanged
from lem.store import places
from unit.criteria import world

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record

TAKEN = "taken"
# The Claude Code id of the session that runs the command.
SESSION = "11111111-2222-4333-8444-555555555555"
WHY = "the export changed"

type Case = Callable[[Path], tuple[object, ...]]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


def outcome(call: Callable[[], object]) -> str:
    """The code of the refusal of `call`, or `taken` when it was not refused."""
    try:
        call()
    except Refusal as refusal:
        return refusal.code
    return TAKEN


def approved(checkout: Path, *, task: bool = True) -> None:
    """The owner's approval of the criteria of a building task; with `task`, the task first."""
    if task:
        world.task(checkout, status="building")
    path = world.sheet(checkout, world.FULL)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=path))


def standing(checkout: Path) -> tuple[str, ...]:
    """The criteria as they stand: the newest approval's with each change after it."""
    return listing.changes_of(checkout, world.SLUG).expected or ()


def approved_texts(checkout: Path) -> tuple[str, ...]:
    """The criteria of the newest approval, without the changes after it."""
    newest = world.read(checkout).task.criteria.approvals[-1]
    return tuple(digest.whole(one) for one in newest.criteria)


def changes(checkout: Path) -> tuple[CriterionChanged, ...]:
    """The changes of the criteria on record, in their order."""
    decisions = world.read(checkout).task.decisions
    return tuple(one for one in decisions if isinstance(one, CriterionChanged))


def recorded(
    checkout: Path, asked: Asked, *, typed: bool = False
) -> criterion.Criteria:
    """`lem decisions criterion SLUG ...`, his help typed in the session with `typed`."""
    asking = (Asking(typed=typed, claude=SESSION), FakePlannotator())
    return criterion.recorded(checkout, world.SLUG, asked, asking)


def leads(number: int, was: str, now: str) -> Asked:
    """The lead's own change of criterion `number` from `was` to `now`."""
    return Asked(how="changed", number=number, was=was, now=now, why=WHY, by="lead")


def before_any_approval(checkout: Path) -> tuple[object, ...]:
    """C101: a change of a criterion of a task with no approval."""
    world.task(checkout, status="building")
    world.sheet(checkout, world.FULL)
    asked = leads(1, "An order of May.", "An order of June.")
    return outcome(partial(recorded, checkout, asked)), changes(checkout)


def old_words_that_are_not_the_criterion(checkout: Path) -> tuple[object, ...]:
    """C101: a change whose old words are not criterion 2's words now."""
    approved(checkout)
    asked = leads(2, "An order of May.", "An order of June.")
    return outcome(partial(recorded, checkout, asked)), changes(checkout)


def added_by_no_decision_on_record(checkout: Path) -> tuple[object, ...]:
    """C101: an added criterion that names decision 9, which the record does not hold."""
    approved(checkout)
    asked = Asked(
        how="added", number=3, now="The export is sorted.", why=WHY, decision=9
    )
    return outcome(partial(recorded, checkout, asked)), changes(checkout)


def after_a_second_approval(checkout: Path) -> tuple[object, ...]:
    """C101: a change of criterion 2 on approval 1, his approval 2 of the same text, then a
    change of criterion 1."""
    approved(checkout)
    recorded(checkout, leads(2, standing(checkout)[1], "An empty cell, never None."))
    approved(checkout, task=False)
    recorded(checkout, leads(1, standing(checkout)[0], "The note is in its row."))
    last = changes(checkout)[-1]
    stands = standing(checkout) == (last.now, approved_texts(checkout)[1])
    return last.approval, stands


def asked_again(record: Record) -> Record:
    """The record whose criteria wait for his yes again, on the file as it is."""
    shown = digest.shown(world.FULL.encode())
    task = waits.asked(record.task, clock.now(), waits.UNCHANGED, shown)
    return replace(record, task=task)


def his_change_after_the_approval(checkout: Path) -> tuple[object, ...]:
    """C101: his change from his note, after his full approval, while a wait of the criteria
    stands."""
    approved(checkout)
    updated(checkout / places.STATE, world.SLUG, asked_again)
    before = world.read(checkout).task
    edited = checkout.parent / "changed.md"
    edited.write_text(world.FULL.replace("1042", "1043"), encoding="utf-8")
    code = outcome(partial(change.changed, checkout, world.SLUG, edited, "order 1043"))
    after = world.read(checkout).task
    kept = (after.criteria, after.questions) == (before.criteria, before.questions)
    return code, kept


def his_answer(checkout: Path, number: int, now: str, words: str) -> None:
    """His help's change of criterion `number` to `now`, and his answer `words` to its ask."""
    was = standing(checkout)[number - 1]
    asked = Asked(
        how="changed", number=number, was=was, now=now, why=WHY, decision=world.HELP
    )
    ask = recorded(checkout, asked, typed=True).ask
    typed = Typed(question=f"{ask}/1", words=words)
    took_typed.took(checkout, world.SLUG, typed, FakePlannotator())


def his_no_after_his_yes(checkout: Path) -> tuple[object, ...]:
    """C105: his Yes to his help's change of criterion 1, then his No to its change of
    criterion 2."""
    approved(checkout)
    updated(checkout / places.STATE, world.SLUG, world.helped)
    his_answer(checkout, 1, "The note is in its row.", "Yes")
    his_answer(checkout, 2, "An empty cell, never None.", "No")
    first = changes(checkout)[0]
    return standing(checkout) == (first.now, approved_texts(checkout)[1]), len(
        changes(checkout)
    )


CASES = [
    pytest.param(
        before_any_approval, ("not-approved", ()), id="C101-before-any-approval"
    ),
    pytest.param(
        old_words_that_are_not_the_criterion,
        ("criterion-change", ()),
        id="C101-old-words-that-are-not-the-criterion",
    ),
    pytest.param(
        added_by_no_decision_on_record,
        ("no-decision", ()),
        id="C101-added-by-no-decision-on-record",
    ),
    pytest.param(after_a_second_approval, (2, True), id="C101-after-a-second-approval"),
    pytest.param(
        his_change_after_the_approval,
        ("approved", True),
        id="C101-his-change-after-the-approval",
    ),
    pytest.param(his_no_after_his_yes, (True, 3), id="C105-his-no-after-his-yes"),
]


@pytest.mark.parametrize(("case", "expected"), CASES)
def test_criteria_change(
    checkout: Path, case: Case, expected: tuple[object, ...]
) -> None:
    assert case(checkout) == expected
